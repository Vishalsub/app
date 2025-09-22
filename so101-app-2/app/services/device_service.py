"""
device_service.py

Continuously monitors available COM ports and camera devices.  It
publishes updates to the UI using the event queue so that the user can
see connected devices without manual refresh.  The service uses
`psutil` to list serial ports and OpenCV to probe camera indices.
Retries are performed with a simple backoff to avoid spamming the UI.
"""

import time
from typing import List

import psutil
import cv2  # type: ignore

from .base_worker import BaseWorker


class DeviceService(BaseWorker):
    """Worker that detects COM ports and cameras."""

    def __init__(self):
        super().__init__(name="DeviceService")
        self._last_ports: List[str] = []
        self._last_cams: List[int] = []
        self._backoff = 0

    def loop_tick(self):
        # Only scan occasionally; increase backoff after consecutive
        # identical results to reduce overhead.
        if self._backoff > 0:
            time.sleep(self._backoff)
        ports = self.scan_ports()
        cams = self.scan_cameras(max_index=4)
        if ports != self._last_ports or cams != self._last_cams:
            self._last_ports = ports
            self._last_cams = cams
            self.publish("device.update", ports=ports, cameras=cams)
            self._backoff = 0.5
        else:
            # gradually increase idle time, capped at 2 seconds
            self._backoff = min(self._backoff + 0.1, 2.0)

    def scan_ports(self) -> List[str]:
        """
        Return a list of serial port identifiers.  On Windows this
        typically includes names like 'COM3', 'COM4', etc.  For now
        we return an empty list because `pyserial` is not a strict
        dependency.  You can implement this method using
        `serial.tools.list_ports` if `pyserial` is installed.
        """
        return []

    def scan_cameras(self, max_index: int) -> List[int]:
        cams = []
        for i in range(max_index):
            cap = cv2.VideoCapture(i)
            if cap is not None and cap.isOpened():
                cams.append(i)
                cap.release()
        return cams