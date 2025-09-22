"""
control_service.py

Handles robot control operations.  Responds to `start_control` and
`stop_control` commands.  In a real implementation, this service
would use the LeRobot teleoperation or follower APIs to control the
robot.  Here we simulate a control session using a simple thread.
"""

import threading
import time

from .base_worker import BaseWorker
from .dispatcher import Command


class ControlService(BaseWorker):
    def __init__(self):
        super().__init__(name="ControlService")
        self._control_thread = None
        self._stop_ctrl = threading.Event()

    def handle(self, cmd: Command):
        if cmd.name == "start_control":
            if self._control_thread and self._control_thread.is_alive():
                self.publish("automation.progress", stage="control", message="Control already running")
                return
            self._stop_ctrl.clear()
            self._control_thread = threading.Thread(target=self._run_control, args=(cmd.payload,), daemon=True)
            self._control_thread.start()
        elif cmd.name == "stop_control":
            self._stop_ctrl.set()
            self.publish("automation.progress", stage="control", message="Control stopping")

    def _run_control(self, payload: dict):
        mode = payload.get("mode", "teleop")
        try:
            self.publish("automation.progress", stage="control", message=f"{mode.title()} control started")
            # simulate continuous control loop
            while not self._stop_ctrl.is_set():
                time.sleep(1.0)
                self.publish("automation.progress", stage="control", message=f"{mode.title()} controlling…")
            self.publish("automation.progress", stage="control", message=f"{mode.title()} control finished")
        except Exception as e:
            self.publish("worker.error", worker=self.name, error=str(e))