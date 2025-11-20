from dataclasses import dataclass


@dataclass
class MessageCreate:
    ticket_id: str
    text: str

    def __post_init__(self):
        if not self.ticket_id or not self.ticket_id.strip():
            raise ValueError("Ticket ID is required")
        if not (1 <= len(self.text) <= 2000):
            raise ValueError("Message text must be between 1-2000 characters")