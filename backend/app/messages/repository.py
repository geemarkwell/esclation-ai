from prisma import Prisma
from prisma.models import Message

from app.messages.schemas import MessageCreate


class MessageRepository:
    def __init__(self, db: Prisma):
        self.db = db

    async def create_message(self, message_data: MessageCreate) -> Message:
        """Create a new message for a ticket."""
        return await self.db.message.create(
            data={
                "ticketId": message_data.ticket_id,
                "text": message_data.text,
            }
        )