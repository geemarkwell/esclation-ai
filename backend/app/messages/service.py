from prisma.models import Message
from app.messages.schemas import MessageCreate
from app.messages.repository import MessageRepository
from app.tickets.repository import TicketRepository


class MessageService:
    def __init__(self, message_repo: MessageRepository, ticket_repo: TicketRepository):
        self.message_repo = message_repo
        self.ticket_repo = ticket_repo

    async def send_message(self, message_data: MessageCreate) -> Message:
        """Send a message to a ticket."""
        # Verify ticket exists
        ticket = await self.ticket_repo.get_ticket_by_id(message_data.ticket_id)
        if not ticket:
            raise ValueError(f"Ticket with ID {message_data.ticket_id} not found")

        # Create message
        return await self.message_repo.create_message(message_data)