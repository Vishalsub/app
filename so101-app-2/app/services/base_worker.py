"""
base_worker.py

Provides a base class for long‑running service threads.  Subclasses
override `handle` and `loop_tick` to implement command handling and
periodic background tasks, respectively.  A worker publishes events
back to the UI by putting `Event` objects onto the global `event_q`.

The loop sleeps briefly when there are no commands to avoid busy
waiting.  The `_stop` flag allows for graceful termination.  Each
worker publishes a `worker.started` event when it begins and a
`worker.error` event if an exception occurs during handling.
"""

import threading
import time
from queue import Empty
from typing import Any

from .dispatcher import command_q, event_q, Command, Event


class BaseWorker(threading.Thread):
    daemon = True

    def __init__(self, name: str):
        super().__init__(name=name)
        self._stop = False

    def stop(self):
        self._stop = True

    def publish(self, topic: str, **payload: Any):
        """Publish an event to the UI."""
        try:
            event_q.put(Event(topic, payload), timeout=0.1)
        except Exception:
            pass

    def run(self):
        """Main thread loop."""
        self.publish("worker.started", worker=self.name)
        while not self._stop:
            try:
                cmd: Command = command_q.get(timeout=0.2)
                self.handle(cmd)
            except Empty:
                self.loop_tick()
            except Exception as e:
                self.publish("worker.error", worker=self.name, error=str(e))
        # On exit
        self.publish("worker.stopped", worker=self.name)

    def handle(self, cmd: Command):
        """Override in subclasses to process commands."""
        pass

    def loop_tick(self):
        """Override to implement periodic tasks."""
        time.sleep(0.01)