
from pathlib import Path

import cv2

from smartblockAE import (
    SmartBlockInspector,
    YOLO_WEIGHTS,
    AE_WEIGHTS,
    AE_META
)


def inspect_image(inspector, image_path):

    frame = cv2.imread(str(image_path))

    if frame is None:
        raise RuntimeError(f"Cannot read image: {image_path}")

    # Independent images must not share inspection history
    inspector.ok_history.clear()

    inspector.inspect_frame(frame)

    return inspector.last_inspection


def main():

    print("Loading SmartBlock models...")

    inspector = SmartBlockInspector(
        yolo_weights=YOLO_WEIGHTS,
        ae_weights=AE_WEIGHTS,
        ae_meta=AE_META
    )

    print("Models loaded successfully")
    print(f"Threshold: {inspector.threshold:.6f}")

    image_dir = Path("dataset/yolo_seg/images/val")

    images = sorted(
        path for path in image_dir.iterdir()
        if path.suffix.lower() in (".jpg", ".png", ".jpeg")
    )

    if not images:
        raise RuntimeError("No validation images found")

    for image_path in images[:5]:

        result = inspect_image(inspector, image_path)

        print("\n" + "=" * 50)
        print(f"Image: {image_path.name}")

        for name, value in result.items():
            print(f"{name:20s}: {value}")

    print("\nInspection test completed.")


if __name__ == "__main__":
    main()
