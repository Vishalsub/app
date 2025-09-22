"""
dispatcher.py

Defines the `Command` and `Event` dataclasses and the shared queues
used for communication between the UI and service workers.  The UI
posts commands into `command_q` and polls `event_q` for status
updates.  Services consume commands and publish events.
"""

from dataclasses import dataclass
from queue import Queue
from typing import Any, Dict


@dataclass
class Command:
    """Instruction sent from the UI to a service."""

    name: str
    payload: Dict[str, Any]


@dataclass
class Event:
    """Message sent from a service back to the UI."""

    topic: str
    payload: Dict[str, Any]


# Global queues for inter‑thread communication.  A bounded size
# prevents runaway memory usage.
command_q: Queue[Command] = Queue(maxsize=64)
event_q: Queue[Event] = Queue(maxsize=128)


class Dispatcher:
    """Central dispatcher for managing commands and events between services."""
    
    def __init__(self):
        self.command_q = command_q
        self.event_q = event_q
        self.running = False
    
    def start(self):
        """Start the dispatcher."""
        self.running = True
    
    def stop(self):
        """Stop the dispatcher."""
        self.running = False
    
    def send_command(self, name: str, payload: Dict[str, Any] = None):
        """Send a command to the command queue."""
        if payload is None:
            payload = {}
        command = Command(name=name, payload=payload)
        try:
            self.command_q.put_nowait(command)
            return True
        except:
            return False
    
    def get_event(self, timeout: float = 0.1):
        """Get an event from the event queue."""
        try:
            return self.event_q.get(timeout=timeout)
        except:
            return None
    
    def send_event(self, topic: str, payload: Dict[str, Any] = None):
        """Send an event to the event queue."""
        if payload is None:
            payload = {}
        event = Event(topic=topic, payload=payload)
        try:
            self.event_q.put_nowait(event)
            return True
        except:
            return False