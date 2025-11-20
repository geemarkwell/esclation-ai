#!/usr/bin/env python3
"""
Bulk Ticket Escalation Script

This script allows escalating multiple tickets at once based on various filters:
- Escalate all tickets
- Escalate by current status (OPEN, HIGH, CRITICAL, RESOLVED, CLOSED)
- Escalate by priority (LOW, MEDIUM, HIGH, URGENT)
- Escalate by team
- Escalate by category
- Escalate specific ticket IDs
- Escalate tickets older than specified days

Usage:
    python scripts/bulk_ticket_escalator.py --all
    python scripts/bulk_ticket_escalator.py --status OPEN
    python scripts/bulk_ticket_escalator.py --priority HIGH
    python scripts/bulk_ticket_escalator.py --team "Manchester City"
    python scripts/bulk_ticket_escalator.py --category "Bug Fix"
    python scripts/bulk_ticket_escalator.py --ids ticket1,ticket2,ticket3
    python scripts/bulk_ticket_escalator.py --older-than 30
    python scripts/bulk_ticket_escalator.py --status OPEN --to-status CRITICAL
    python scripts/bulk_ticket_escalator.py --all --dry-run
"""

import asyncio
import argparse
import sys
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timedelta

# Add the parent directory to Python path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from prisma import Prisma
from app.tickets.service import TicketService
from app.tickets.schemas import TicketStatus, Priority, Team, TicketUpdate


class BulkTicketEscalator:
    def __init__(self):
        self.db = None
        self.ticket_service = None

    async def initialize(self):
        """Initialize database connection and services."""
        self.db = Prisma()
        await self.db.connect()
        self.ticket_service = TicketService(self.db)
        logging.info("Database connection initialized")

    async def cleanup(self):
        """Cleanup database connections."""
        if self.db:
            await self.db.disconnect()
            logging.info("Database connection closed")

    async def escalate_all_tickets(self, to_status: TicketStatus = TicketStatus.ESCALATED, dry_run: bool = False) -> None:
        """Escalate all tickets."""
        tickets = await self.ticket_service.get_tickets(limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, "ALL TICKETS", to_status)
            return

        await self._escalate_tickets_batch([ticket.id for ticket in tickets], to_status)
        self._print_escalation_results(len(tickets), "all tickets", to_status)

    async def escalate_by_status(self, status: TicketStatus, to_status: TicketStatus = TicketStatus.ESCALATED, dry_run: bool = False) -> None:
        """Escalate tickets by current status."""
        tickets = await self.ticket_service.get_tickets(status=status, limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, f"STATUS={status}", to_status)
            return

        await self._escalate_tickets_batch([ticket.id for ticket in tickets], to_status)
        self._print_escalation_results(len(tickets), f"tickets with status {status}", to_status)

    async def escalate_by_priority(self, priority: Priority, to_status: TicketStatus = TicketStatus.ESCALATED, dry_run: bool = False) -> None:
        """Escalate tickets by priority."""
        tickets = await self.ticket_service.get_tickets(priority=priority, limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, f"PRIORITY={priority}", to_status)
            return

        await self._escalate_tickets_batch([ticket.id for ticket in tickets], to_status)
        self._print_escalation_results(len(tickets), f"tickets with priority {priority}", to_status)

    async def escalate_by_team(self, team: str, to_status: TicketStatus = TicketStatus.ESCALATED, dry_run: bool = False) -> None:
        """Escalate tickets by team."""
        tickets = await self.ticket_service.get_tickets(team=team, limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, f"TEAM={team}", to_status)
            return

        await self._escalate_tickets_batch([ticket.id for ticket in tickets], to_status)
        self._print_escalation_results(len(tickets), f"tickets for team {team}", to_status)

    async def escalate_by_category(self, category: str, to_status: TicketStatus = TicketStatus.ESCALATED, dry_run: bool = False) -> None:
        """Escalate tickets by category."""
        tickets = await self.ticket_service.get_tickets(category=category, limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, f"CATEGORY={category}", to_status)
            return

        await self._escalate_tickets_batch([ticket.id for ticket in tickets], to_status)
        self._print_escalation_results(len(tickets), f"tickets in category {category}", to_status)

    async def escalate_by_ids(self, ticket_ids: List[str], to_status: TicketStatus = TicketStatus.ESCALATED, dry_run: bool = False) -> None:
        """Escalate tickets by specific IDs."""
        tickets = []
        for ticket_id in ticket_ids:
            ticket = await self.ticket_service.get_ticket(ticket_id)
            if ticket:
                tickets.append(ticket)
            else:
                logging.warning(f"Ticket ID {ticket_id} not found")

        if dry_run:
            self._print_dry_run_summary(tickets, f"SPECIFIC IDs: {', '.join(ticket_ids)}", to_status)
            return

        await self._escalate_tickets_batch([ticket.id for ticket in tickets], to_status)
        self._print_escalation_results(len(tickets), f"specified tickets", to_status)

    async def escalate_old_tickets(self, days_old: int, to_status: TicketStatus = TicketStatus.ESCALATED, dry_run: bool = False) -> None:
        """Escalate tickets older than specified days."""
        # Get all tickets and filter by date (since the repository doesn't have date filtering)
        all_tickets = await self.ticket_service.get_tickets(limit=10000)

        cutoff_date = datetime.now() - timedelta(days=days_old)
        old_tickets = [ticket for ticket in all_tickets if ticket.created_at <= cutoff_date]

        if dry_run:
            self._print_dry_run_summary(old_tickets, f"OLDER THAN {days_old} DAYS", to_status)
            return

        await self._escalate_tickets_batch([ticket.id for ticket in old_tickets], to_status)
        self._print_escalation_results(len(old_tickets), f"tickets older than {days_old} days", to_status)

    async def _escalate_tickets_batch(self, ticket_ids: List[str], to_status: TicketStatus, batch_size: int = 50) -> None:
        """Escalate tickets in batches."""
        successful_escalations = 0
        failed_escalations = 0

        # Create the update object
        update_data = TicketUpdate(status=to_status)

        for i in range(0, len(ticket_ids), batch_size):
            batch = ticket_ids[i:i + batch_size]

            for ticket_id in batch:
                try:
                    updated_ticket = await self.ticket_service.update_ticket(ticket_id, update_data)
                    if updated_ticket:
                        successful_escalations += 1
                        logging.debug(f"Successfully escalated ticket: {ticket_id} to {to_status}")
                    else:
                        failed_escalations += 1
                        logging.error(f"Failed to escalate ticket: {ticket_id}")
                except Exception as e:
                    failed_escalations += 1
                    logging.error(f"Error escalating ticket {ticket_id}: {str(e)}")

        logging.info(f"Escalation completed. Successful: {successful_escalations}, Failed: {failed_escalations}")

    def _print_dry_run_summary(self, tickets, filter_description: str, to_status: TicketStatus) -> None:
        """Print dry run summary without actually escalating tickets."""
        print("\\n=== DRY RUN SUMMARY ===")
        print(f"Filter: {filter_description}")
        print(f"Target status: {to_status}")
        print(f"Tickets found: {len(tickets)}")

        if tickets:
            print("\\nTickets to be escalated:")
            for ticket in tickets[:10]:  # Show first 10
                print(f"  - {ticket.id}: {ticket.title}")
                print(f"    Current: {ticket.status} -> Target: {to_status}")
                print(f"    Priority: {ticket.priority}, Team: {ticket.team}")
                print(f"    Created: {ticket.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
                print()

            if len(tickets) > 10:
                print(f"  ... and {len(tickets) - 10} more tickets")

        print("\\nUse --no-dry-run to actually escalate the tickets.")

    def _print_escalation_results(self, count: int, description: str, to_status: TicketStatus) -> None:
        """Print escalation results."""
        print("\\n=== BULK TICKET ESCALATION RESULTS ===")
        print(f"Successfully escalated {count} {description} to {to_status}")


async def main():
    parser = argparse.ArgumentParser(description="Bulk ticket escalation script")

    # Escalation filters (mutually exclusive)
    filter_group = parser.add_mutually_exclusive_group(required=True)
    filter_group.add_argument('--all', action='store_true', help='Escalate all tickets')
    filter_group.add_argument('--status', choices=['OPEN', 'HIGH', 'CRITICAL', 'RESOLVED', 'ESCALATED', 'CLOSED'], help='Escalate tickets by current status')
    filter_group.add_argument('--priority', choices=['LOW', 'MEDIUM', 'HIGH', 'URGENT'], help='Escalate tickets by priority')
    filter_group.add_argument('--team', type=str, help='Escalate tickets by team')
    filter_group.add_argument('--category', type=str, help='Escalate tickets by category')
    filter_group.add_argument('--ids', type=str, help='Escalate specific tickets by comma-separated IDs')
    filter_group.add_argument('--older-than', type=int, metavar='DAYS', help='Escalate tickets older than specified days')

    parser.add_argument(
        '--to-status',
        choices=['OPEN', 'HIGH', 'CRITICAL', 'RESOLVED', 'ESCALATED', 'CLOSED'],
        default='ESCALATED',
        help='Target status to escalate tickets to (default: ESCALATED)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=True,
        help="Show what would be escalated without actually escalating tickets"
    )
    parser.add_argument(
        '--no-dry-run',
        action='store_true',
        help="Actually escalate the tickets"
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help="Enable verbose logging"
    )

    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    # Determine if we should actually escalate tickets
    dry_run = args.dry_run and not args.no_dry_run
    to_status = TicketStatus(args.to_status)

    escalator = BulkTicketEscalator()

    try:
        await escalator.initialize()

        if args.all:
            await escalator.escalate_all_tickets(to_status=to_status, dry_run=dry_run)
        elif args.status:
            await escalator.escalate_by_status(TicketStatus(args.status), to_status=to_status, dry_run=dry_run)
        elif args.priority:
            await escalator.escalate_by_priority(Priority(args.priority), to_status=to_status, dry_run=dry_run)
        elif args.team:
            await escalator.escalate_by_team(args.team, to_status=to_status, dry_run=dry_run)
        elif args.category:
            await escalator.escalate_by_category(args.category, to_status=to_status, dry_run=dry_run)
        elif args.ids:
            ticket_ids = [id.strip() for id in args.ids.split(',')]
            await escalator.escalate_by_ids(ticket_ids, to_status=to_status, dry_run=dry_run)
        elif args.older_than:
            await escalator.escalate_old_tickets(args.older_than, to_status=to_status, dry_run=dry_run)

    except Exception as e:
        logging.error(f"Script failed: {str(e)}")
        sys.exit(1)
    finally:
        await escalator.cleanup()


if __name__ == "__main__":
    asyncio.run(main())