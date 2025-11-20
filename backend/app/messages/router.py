from fastapi import APIRouter, Depends, HTTPException
from prisma import Prisma

from app.shared.database import get_database
from app.messages.schemas import MessageCreate
from app.messages.service import MessageService
from app.messages.repository import MessageRepository
from app.tickets.repository import TicketRepository

router = APIRouter()


def get_message_service(db: Prisma = Depends(get_database)) -> MessageService:
    message_repo = MessageRepository(db)
    ticket_repo = TicketRepository(db)
    return MessageService(message_repo, ticket_repo)


@router.post("/send")
async def send_message(
    message_data: MessageCreate,
    service: MessageService = Depends(get_message_service)
):
    """Send a text message to a ticket."""
    try:
        message = await service.send_message(message_data)
        return {"success": True, "message_id": message.id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to send message")