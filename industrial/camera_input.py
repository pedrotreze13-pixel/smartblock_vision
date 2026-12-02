
import sys

import cv2


def open_camera(device_index=0):

    if sys.platform.startswith("linux"):
        backend = cv2.CAP_V4L2
    else:
        backend = cv2.CAP_DSHOW

    capture = cv2.VideoCapture(device_index, backend)

    if not capture.isOpened():
        capture.release()
        raise RuntimeError(
            f"Camera {device_index} not available."
        )

    return capture


def inspect_camera_frame(inspector, capture):

    success, frame = capture.read()

    if not success or frame is None:
        raise RuntimeError("Camera frame capture failed.")

    annotated = inspector.inspect_frame(frame)

    return annotated, inspector.last_inspection
