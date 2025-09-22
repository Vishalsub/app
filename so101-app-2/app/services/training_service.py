"""
training_service.py

Manages training jobs.  Responds to `train_model` commands by
spawning a worker thread that simulates a training process.  When
integrated with LeRobot and PyTorch, you can call the appropriate
training functions here.  The service publishes progress messages
during training and signals completion via events.
"""

import threading
import time

from .base_worker import BaseWorker
from .dispatcher import Command


class TrainingService(BaseWorker):
    def __init__(self):
        super().__init__(name="TrainingService")
        self._train_thread = None

    def handle(self, cmd: Command):
        if cmd.name == "train_model":
            if self._train_thread and self._train_thread.is_alive():
                self.publish("automation.progress", stage="training", message="Training already in progress")
                return
            self._train_thread = threading.Thread(target=self._train, args=(cmd.payload,), daemon=True)
            self._train_thread.start()

    def _train(self, payload: dict):
        epochs = payload.get("epochs", 5)
        self.publish("automation.progress", stage="training", message="Training started")
        try:
            for epoch in range(1, epochs + 1):
                # simulate heavy training
                time.sleep(1.5)
                self.publish("automation.progress", stage="training", message=f"Epoch {epoch}/{epochs} complete")
            self.publish("automation.progress", stage="training", message="Training finished")
            self.publish("automation.complete", stage="training")
        except Exception as e:
            self.publish("worker.error", worker=self.name, error=str(e))