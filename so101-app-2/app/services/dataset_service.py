"""
dataset_service.py

Manages dataset recording and replay.  It consumes `start_record`,
`stop_record` and `replay` commands and delegates to the LeRobot CLI
or Python APIs.  This implementation is a stub: it simulates a
recording session by sleeping and publishing progress events.  Replace
the `_record_dataset` and `_replay_dataset` methods with calls to
`lerobot` to integrate with the real hardware and storage.
"""

import threading
import time
from typing import Optional

from .base_worker import BaseWorker
from .dispatcher import Command


class DatasetService(BaseWorker):
    def __init__(self):
        super().__init__(name="DatasetService")
        self._record_thread: Optional[threading.Thread] = None
        self._stop_record = threading.Event()

    def handle(self, cmd: Command):
        if cmd.name == "start_record":
            if self._record_thread and self._record_thread.is_alive():
                self.publish("automation.progress", stage="dataset", message="Already recording")
            else:
                self.publish("automation.progress", stage="dataset", message="Recording started")
                self._stop_record.clear()
                self._record_thread = threading.Thread(target=self._record_dataset, args=(cmd.payload,), daemon=True)
                self._record_thread.start()
        elif cmd.name == "stop_record":
            self._stop_record.set()
            self.publish("automation.progress", stage="dataset", message="Recording stopping")
        elif cmd.name == "replay":
            threading.Thread(target=self._replay_dataset, args=(cmd.payload,), daemon=True).start()

    def _record_dataset(self, payload: dict):
        """Simulate dataset recording by sleeping."""
        try:
            duration = payload.get("duration", 5)
            start = time.time()
            while not self._stop_record.is_set() and time.time() - start < duration:
                time.sleep(0.5)
                remaining = int(duration - (time.time() - start))
                self.publish("automation.progress", stage="dataset", message=f"Recording... {remaining}s left")
            self.publish("automation.progress", stage="dataset", message="Recording finished")
        except Exception as e:
            self.publish("worker.error", worker=self.name, error=str(e))

    def _replay_dataset(self, payload: dict):
        """Simulate dataset replay."""
        try:
            self.publish("automation.progress", stage="dataset", message="Replaying dataset")
            time.sleep(3)
            self.publish("automation.progress", stage="dataset", message="Replay finished")
        except Exception as e:
            self.publish("worker.error", worker=self.name, error=str(e))