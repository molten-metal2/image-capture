"""Camera initialization for Jetson (GStreamer + CSI ribbon cable)."""

import cv2


GST_PIPELINE = (
    "nvarguscamerasrc ! "
    "video/x-raw(memory:NVMM), width=1280, height=720, format=NV12, framerate=30/1 ! "
    "nvvidconv flip-method=2 ! "
    "video/x-raw, format=BGRx ! "
    "videoconvert ! "
    "video/x-raw, format=BGR ! "
    "appsink"
)


def initialize_camera():
    """
    Open the Jetson CSI camera via GStreamer.
    Returns a cv2.VideoCapture. Raises RuntimeError on failure.
    """
    cap = cv2.VideoCapture(GST_PIPELINE, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        raise RuntimeError("Camera failed to open.")
    return cap
