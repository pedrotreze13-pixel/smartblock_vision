
import asyncio
from asyncua import Client, ua


ENDPOINT = "opc.tcp://127.0.0.1:4840/smartblock/"
NAMESPACE = "urn:smartblock:vision"


async def main():

    async with Client(url=ENDPOINT) as client:

        print("=" * 50)
        print("SmartBlock Vision - Monitor OPC UA")
        print("Conexao estabelecida")
        print("=" * 50)

        idx = await client.get_namespace_index(NAMESPACE)

        variables = [
            "PartDetected",
            "InspectionValid",
            "AnomalyScore",
            "Threshold",
            "InspectionResult",
            "DefectAlarm",
            "SystemStatus",
            "SimulationMode"
        ]

        nodes = {
            name: client.get_node(
                ua.NodeId(f"SmartBlockVision.{name}", idx)
            )
            for name in variables
        }

        previous = None

        while True:

            values = {
                name: await node.read_value()
                for name, node in nodes.items()
            }

            if values != previous:

                print("\n" + "=" * 50)

                for name, value in values.items():
                    print(f"{name:20s}: {value}")

                previous = values

            await asyncio.sleep(0.5)


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nMonitor encerrado.")
