
import argparse
import asyncio
from pathlib import Path

from asyncua import Server, ua


ENDPOINT = "opc.tcp://127.0.0.1:4840/smartblock/"
NAMESPACE = "urn:smartblock:vision"
THRESHOLD = 0.181844


async def publish_result(nodes, result):

    detected = result["part_detected"]
    valid = result["inspection_valid"]
    approved = result["approved"]
    score = result["score"]
    error = result.get("error", False)

    if error:
        status = "ERROR"
    elif not valid:
        status = "WAITING"
    else:
        status = "APPROVED" if approved else "REJECTED"

    await nodes["InspectionValid"].write_value(False)

    await nodes["PartDetected"].write_value(detected)

    await nodes["AnomalyScore"].write_value(
        float(score) if score is not None else 0.0
    )

    await nodes["Threshold"].write_value(
        float(result["threshold"])
    )

    await nodes["InspectionResult"].write_value(status)

    await nodes["DefectAlarm"].write_value(
        valid and not approved
    )

    system_status = (
        "ERROR" if error else
        "RUNNING" if valid else "READY"
    )

    await nodes["SystemStatus"].write_value(system_status)

    await nodes["InspectionValid"].write_value(valid)

    print(f"Score: {score} | Resultado: {status}")


async def run_camera(nodes, inspector, device_index):

    from industrial.camera_input import (
        open_camera,
        inspect_camera_frame
    )

    capture = None

    try:

        capture = await asyncio.to_thread(
            open_camera, device_index
        )

        print("Camera connected successfully")

        while True:

            _, result = await asyncio.to_thread(
                inspect_camera_frame,
                inspector,
                capture
            )

            await publish_result(nodes, result)

            await asyncio.sleep(0.2)

    except Exception as exc:

        print(f"Camera/inspection error: {exc}")

        await publish_result(nodes, {
            "part_detected": False,
            "inspection_valid": False,
            "score": None,
            "threshold": inspector.threshold,
            "approved": None,
            "error": True
        })

    finally:

        if capture is not None:
            await asyncio.to_thread(capture.release)

    # Keep the server available for diagnostics
    await asyncio.Event().wait()


async def main(
    real_mode=False,
    camera_mode=False,
    camera_index=0
):

    threshold = THRESHOLD

    if real_mode or camera_mode:

        from smartblockAE import (
            SmartBlockInspector,
            YOLO_WEIGHTS,
            AE_WEIGHTS,
            AE_META
        )

        print("Loading SmartBlock models...")

        inspector = await asyncio.to_thread(
            SmartBlockInspector,
            YOLO_WEIGHTS,
            AE_WEIGHTS,
            AE_META
        )

        threshold = inspector.threshold

        print("Models loaded successfully")

    if real_mode:

        from industrial.inspect_image import inspect_image

        images = sorted(
            path
            for path in Path(
                "dataset/yolo_seg/images/val"
            ).iterdir()
            if path.suffix.lower() in (
                ".jpg", ".png", ".jpeg"
            )
        )[:5]

        if not images:
            raise RuntimeError("No images found")

    server = Server()
    await server.init()

    server.set_endpoint(ENDPOINT)
    server.set_server_name("SmartBlock Vision OPC UA")

    server.set_security_policy([
        ua.SecurityPolicyType.NoSecurity
    ])

    idx = await server.register_namespace(NAMESPACE)

    smartblock = await server.nodes.objects.add_object(
        ua.NodeId("SmartBlockVision", idx),
        ua.QualifiedName("SmartBlockVision", idx)
    )

    variables = {
        "PartDetected": False,
        "InspectionValid": False,
        "AnomalyScore": 0.0,
        "Threshold": threshold,
        "InspectionResult": "WAITING",
        "DefectAlarm": False,
        "SystemStatus": "READY",
        "SimulationMode": not (real_mode or camera_mode)
    }

    nodes = {}

    for name, value in variables.items():

        nodes[name] = await smartblock.add_variable(
            ua.NodeId(f"SmartBlockVision.{name}", idx),
            ua.QualifiedName(name, idx),
            value
        )

    waiting = {
        "part_detected": False,
        "inspection_valid": False,
        "score": None,
        "threshold": threshold,
        "approved": None
    }

    async with server:

        mode = (
            "CAMERA" if camera_mode else
            "REAL" if real_mode else
            "SIMULACAO"
        )

        print("=" * 50)
        print("SmartBlock Vision - Servidor OPC UA")
        print(f"Endpoint: {ENDPOINT}")
        print(f"Modo: {mode}")
        print("Status: ONLINE")
        print("=" * 50)

        if camera_mode:

            await run_camera(
                nodes,
                inspector,
                camera_index
            )

            return

        while True:

            if real_mode:

                for image_path in images:

                    await publish_result(nodes, waiting)
                    await asyncio.sleep(3)

                    print(f"\nImage: {image_path.name}")

                    result = await asyncio.to_thread(
                        inspect_image,
                        inspector,
                        image_path
                    )

                    await publish_result(nodes, result)

                    await asyncio.sleep(5)

            else:

                for score in [
                    0.085, 0.120, 0.295, 0.075, 0.340
                ]:

                    await publish_result(nodes, waiting)
                    await asyncio.sleep(3)

                    result = {
                        "part_detected": True,
                        "inspection_valid": True,
                        "score": score,
                        "threshold": threshold,
                        "approved": score <= threshold
                    }

                    await publish_result(nodes, result)

                    await asyncio.sleep(5)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    modes = parser.add_mutually_exclusive_group()

    modes.add_argument(
        "--real",
        action="store_true",
        help="Inspect dataset images"
    )

    modes.add_argument(
        "--camera",
        action="store_true",
        help="Inspect live camera frames"
    )

    parser.add_argument(
        "--camera-index",
        type=int,
        default=0,
        help="Camera device index"
    )

    args = parser.parse_args()

    try:

        asyncio.run(
            main(
                args.real,
                args.camera,
                args.camera_index
            )
        )

    except KeyboardInterrupt:
        print("\nServidor encerrado.")
