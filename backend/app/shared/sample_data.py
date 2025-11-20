from datetime import datetime, timedelta
from prisma import Prisma

from app.tickets.schemas import (
    TicketCreate,
    TicketStatus,
    Priority,
    EscalationRuleCreate,
    BotAction
)
from app.tickets.repository import (
    TicketRepository,
    EscalationRuleRepository,
    BotDecisionRepository
)


async def create_sample_escalation_rules(db: Prisma) -> None:
    """Create sample escalation rules for the system."""
    rule_repo = EscalationRuleRepository(db)

    sample_rules = [
        EscalationRuleCreate(
            name="Standard Escalation - 1 Hour",
            time_threshold=60,  # 1 hour
            target_status=TicketStatus.HIGH,
            conditions={
                "priority": ["LOW", "MEDIUM"],
                "category": ["general", "technical", "billing"]
            },
            is_active=True
        ),
        EscalationRuleCreate(
            name="High Priority - 30 Minutes",
            time_threshold=30,  # 30 minutes
            target_status=TicketStatus.CRITICAL,
            conditions={
                "priority": ["HIGH"],
                "keywords": ["urgent", "critical", "production", "down"]
            },
            is_active=True
        ),
        EscalationRuleCreate(
            name="Security Issues - Immediate",
            time_threshold=5,  # 5 minutes
            target_status=TicketStatus.ESCALATED,
            conditions={
                "category": ["security"],
                "keywords": ["security", "breach", "hack", "unauthorized", "vulnerability"]
            },
            is_active=True
        ),
        EscalationRuleCreate(
            name="Business Hours Only - 2 Hours",
            time_threshold=120,  # 2 hours
            target_status=TicketStatus.HIGH,
            conditions={
                "business_hours_only": True,
                "category": ["support", "general"]
            },
            is_active=True
        ),
        EscalationRuleCreate(
            name="Critical System Issues",
            time_threshold=15,  # 15 minutes
            target_status=TicketStatus.ESCALATED,
            conditions={
                "keywords": ["system down", "outage", "database error", "server crash"],
                "priority": ["HIGH", "URGENT"]
            },
            is_active=True
        )
    ]

    print("🔧 Creating sample escalation rules...")

    for rule_data in sample_rules:
        try:
            existing = await db.escalationrule.find_first(where={"name": rule_data.name})
            if not existing:
                await rule_repo.create_rule(rule_data)
                print(f"   ✅ Created rule: {rule_data.name}")
            else:
                print(f"   ⚠️ Rule already exists: {rule_data.name}")
        except Exception as e:
            print(f"   ❌ Error creating rule {rule_data.name}: {str(e)}")


async def create_sample_tickets(db: Prisma) -> None:
    """Create sample tickets for testing."""
    ticket_repo = TicketRepository(db)

    # Sample tickets with different complexity levels
    sample_tickets = [
        # Simple tickets (bot should auto-resolve)
        TicketCreate(
            title="Password reset request",
            description="I forgot my password and need to reset it. My email is john@example.com",
            priority=Priority.LOW,
            category="account"
        ),
        TicketCreate(
            title="Account locked",
            description="My account got locked after too many failed login attempts. Please unlock it.",
            priority=Priority.MEDIUM,
            category="account"
        ),
        TicketCreate(
            title="Can't log in",
            description="I'm having trouble logging into my account. The password seems correct but it's not working.",
            priority=Priority.MEDIUM,
            category="technical"
        ),

        # Medium complexity tickets
        TicketCreate(
            title="Profile update issues",
            description="When I try to update my profile information, the changes don't save properly. Sometimes it shows an error message.",
            priority=Priority.MEDIUM,
            category="technical"
        ),
        TicketCreate(
            title="Email notifications not working",
            description="I'm not receiving email notifications for my account activities. I've checked my spam folder.",
            priority=Priority.MEDIUM,
            category="notification"
        ),

        # Complex tickets (should escalate to human)
        TicketCreate(
            title="Database connection timeout",
            description="Getting frequent database timeout errors when trying to access customer data. This is affecting our daily operations.",
            priority=Priority.HIGH,
            category="technical"
        ),
        TicketCreate(
            title="Payment processing failure",
            description="Customer payments are failing to process through our billing system. Multiple payment methods affected.",
            priority=Priority.HIGH,
            category="billing"
        ),

        # Urgent tickets (immediate escalation)
        TicketCreate(
            title="System completely down",
            description="Our entire system is down and customers cannot access the platform. This is a complete outage affecting all users.",
            priority=Priority.URGENT,
            category="technical"
        ),
        TicketCreate(
            title="Security breach detected",
            description="We've detected unauthorized access to user accounts. Multiple users reporting suspicious activity.",
            priority=Priority.URGENT,
            category="security"
        ),

        # Older tickets for testing time-based escalation
        TicketCreate(
            title="Feature request: Dark mode",
            description="It would be great to have a dark mode option in the user interface for better usability at night.",
            priority=Priority.LOW,
            category="feature_request"
        )
    ]

    print("🎫 Creating sample tickets...")

    created_tickets = []
    for ticket_data in sample_tickets:
        try:
            ticket = await ticket_repo.create_ticket(ticket_data)
            created_tickets.append(ticket)
            print(f"   ✅ Created ticket: {ticket.title}")
        except Exception as e:
            print(f"   ❌ Error creating ticket {ticket_data.title}: {str(e)}")

    # Create some older tickets for testing time-based escalation
    if created_tickets:
        try:
            # Make some tickets appear older
            older_time = datetime.utcnow() - timedelta(hours=2)
            await db.ticket.update(
                where={"id": created_tickets[0].id},
                data={"createdAt": older_time}
            )

            even_older_time = datetime.utcnow() - timedelta(hours=4)
            if len(created_tickets) > 1:
                await db.ticket.update(
                    where={"id": created_tickets[1].id},
                    data={"createdAt": even_older_time}
                )

            print("   🕒 Backdated some tickets for escalation testing")
        except Exception as e:
            print(f"   ⚠️ Could not backdate tickets: {str(e)}")

    return created_tickets


async def initialize_sample_data(db: Prisma) -> None:
    """Initialize the database with sample data."""
    print("🌱 Initializing sample data...")

    try:
        # Create escalation rules first
        await create_sample_escalation_rules(db)

        # Create sample tickets
        await create_sample_tickets(db)

        print("✅ Sample data initialization completed!")

    except Exception as e:
        print(f"❌ Error initializing sample data: {str(e)}")


async def reset_sample_data(db: Prisma) -> None:
    """Reset all data and recreate sample data."""
    print("🗑️ Resetting sample data...")

    try:
        # Delete all existing data
        await db.botdecision.delete_many()
        await db.escalationevent.delete_many()
        await db.ticket.delete_many()
        await db.escalationrule.delete_many()

        print("   🧹 Cleared existing data")

        # Recreate sample data
        await initialize_sample_data(db)

    except Exception as e:
        print(f"❌ Error resetting sample data: {str(e)}")


if __name__ == "__main__":
    # This can be run standalone to initialize data
    import asyncio
    from app.shared.database import init_database, db_manager

    async def main():
        await init_database()
        await initialize_sample_data(db_manager.client)

    asyncio.run(main())