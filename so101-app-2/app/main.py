"""
Entry point for the SO‑101 control suite.

This module instantiates all services, starts their threads, and then
launches the GUI.  A watchdog thread monitors the workers and
restarts them if they crash unexpectedly.  The GUI communicates with
services via the command and event queues defined in `dispatcher.py`.
"""

import threading
import time
from typing import List, Type

from .services.device_service import DeviceService
from .services.dataset_service import DatasetService
from .services.training_service import TrainingService
from .services.control_service import ControlService
from .services.automation_service import AutomationService
from .ui.navigation_window import run_navigation


def start_workers() -> List[threading.Thread]:
    """Instantiate and start all worker services."""
    worker_classes = (
        DeviceService,
        DatasetService,
        TrainingService,
        ControlService,
        AutomationService,
    )
    workers: List[threading.Thread] = []
    for WorkerCls in worker_classes:
        worker = WorkerCls()
        worker.start()
        workers.append(worker)
    return workers


class Watchdog(threading.Thread):
    """Monitor worker threads and restart them if they die."""

    def __init__(self, workers: List[threading.Thread]):
        super().__init__(daemon=True)
        self.workers = workers

    def run(self):
        while True:
            time.sleep(1.0)
            for i, worker in enumerate(self.workers):
                if not worker.is_alive():
                    # publish event via dispatcher
                    from .services.dispatcher import event_q, Event
                    event_q.put(Event("worker.restart", {"name": worker.name}))
                    # restart the worker
                    cls: Type[threading.Thread] = type(worker)
                    new_worker = cls()
                    new_worker.start()
                    self.workers[i] = new_worker


def main():
    workers = start_workers()
    watchdog = Watchdog(workers)
    watchdog.start()
    # Launch GUI.  The event loop runs until the window is closed.
    # Launch the new navigation window.  If you prefer the simple
    # dashboard (run_gui), you can import and call that instead.
    exit_code = run_navigation()
    # Stop workers gracefully on exit
    for worker in workers:
        if hasattr(worker, "stop"):
            worker.stop()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())