"""
automation_service.py

Orchestrates the one‑button automation workflow.  When the UI issues
a `start_automation` command, this service runs a simple state
machine: it triggers device scanning (implicitly handled by
DeviceService), optionally calibration (not implemented), dataset
recording, model training and then robot control.  Errors are
propagated as events.  For demonstration purposes this workflow
simply waits between stages and posts progress messages.

Extend this class to integrate real hardware calibration and dataset
configuration.
"""

import time
from typing import Dict

from .base_worker import BaseWorker
from .dispatcher import Command


class AutomationService(BaseWorker):
    def __init__(self):
        super().__init__(name="AutomationService")

    def handle(self, cmd: Command):
        if cmd.name == "start_automation":
            # Kick off automation in a separate thread so as not to
            # block the command loop
            import threading
            threading.Thread(target=self._run_flow, args=(cmd.payload,), daemon=True).start()

    def _run_flow(self, payload: Dict[str, any]):
        try:
            # 1. Ensure devices connected
            self.publish("automation.progress", stage="automation", message="Checking devices")
            time.sleep(1)
            # 2. (Optional) Calibrate – not implemented
            # 3. Start dataset recording
            self.publish("automation.progress", stage="automation", message="Starting dataset recording")
            from .dispatcher import command_q
            command_q.put(Command(name="start_record", payload={"duration": 5}))
            # wait for dataset to finish (simulate)
            time.sleep(6)
            # 4. Start training
            self.publish("automation.progress", stage="automation", message="Starting training")
            command_q.put(Command(name="train_model", payload={"epochs": 3}))
            # wait for training (simulate)
            time.sleep(5)
            # 5. Start control (AI follower mode)
            self.publish("automation.progress", stage="automation", message="Starting control")
            command_q.put(Command(name="start_control", payload={"mode": "follower"}))
            # let control run for a short period
            time.sleep(5)
            command_q.put(Command(name="stop_control", payload={}))
            self.publish("automation.complete", stage="automation")
        except Exception as e:
            self.publish("worker.error", worker=self.name, error=str(e))