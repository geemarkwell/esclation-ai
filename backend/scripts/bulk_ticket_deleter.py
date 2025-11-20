#!/usr/bin/env python3
"""
Bulk Ticket Deletion Script

This script allows deleting multiple tickets at once based on various filters:
- Delete all tickets
- Delete by status (OPEN, HIGH, CRITICAL, RESOLVED, ESCALATED, CLOSED)
- Delete by priority (LOW, MEDIUM, HIGH, URGENT)
- Delete by team
- Delete by category
- Delete specific ticket IDs

Usage:
    python scripts/bulk_ticket_deleter.py --all
    python scripts/bulk_ticket_deleter.py --status OPEN
    python scripts/bulk_ticket_deleter.py --priority HIGH
    python scripts/bulk_ticket_deleter.py --team "Manchester City"
    python scripts/bulk_ticket_deleter.py --category "Bug Fix"
    python scripts/bulk_ticket_deleter.py --ids ticket1,ticket2,ticket3
    python scripts/bulk_ticket_deleter.py --all --dry-run
"""

import asyncio
import argparse
import sys
import logging
from pathlib import Path
from typing import List, Optional

# Add the parent directory to Python path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from prisma import Prisma
from app.tickets.service import TicketService
from app.tickets.schemas import TicketStatus, Priority, Team


class BulkTicketDeleter:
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

    async def delete_all_tickets(self, dry_run: bool = False) -> None:
        """Delete all tickets."""
        tickets = await self.ticket_service.get_tickets(limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, "ALL TICKETS")
            return

        await self._delete_tickets_batch([ticket.id for ticket in tickets])
        self._print_deletion_results(len(tickets), "all tickets")

    async def delete_by_status(self, status: TicketStatus, dry_run: bool = False) -> None:
        """Delete tickets by status."""
        tickets = await self.ticket_service.get_tickets(status=status, limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, f"STATUS={status}")
            return

        await self._delete_tickets_batch([ticket.id for ticket in tickets])
        self._print_deletion_results(len(tickets), f"tickets with status {status}")

    async def delete_by_priority(self, priority: Priority, dry_run: bool = False) -> None:
        """Delete tickets by priority."""
        tickets = await self.ticket_service.get_tickets(priority=priority, limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, f"PRIORITY={priority}")
            return

        await self._delete_tickets_batch([ticket.id for ticket in tickets])
        self._print_deletion_results(len(tickets), f"tickets with priority {priority}")

    async def delete_by_team(self, team: str, dry_run: bool = False) -> None:
        """Delete tickets by team."""
        tickets = await self.ticket_service.get_tickets(team=team, limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, f"TEAM={team}")
            return

        await self._delete_tickets_batch([ticket.id for ticket in tickets])
        self._print_deletion_results(len(tickets), f"tickets for team {team}")

    async def delete_by_category(self, category: str, dry_run: bool = False) -> None:
        """Delete tickets by category."""
        tickets = await self.ticket_service.get_tickets(category=category, limit=10000)

        if dry_run:
            self._print_dry_run_summary(tickets, f"CATEGORY={category}")
            return

        await self._delete_tickets_batch([ticket.id for ticket in tickets])
        self._print_deletion_results(len(tickets), f"tickets in category {category}")

    async def delete_by_ids(self, ticket_ids: List[str], dry_run: bool = False) -> None:
        """Delete tickets by specific IDs."""
        tickets = []
        for ticket_id in ticket_ids:
            ticket = await self.ticket_service.get_ticket(ticket_id)
            if ticket:
                tickets.append(ticket)
            else:
                logging.warning(f"Ticket ID {ticket_id} not found")

        if dry_run:
            self._print_dry_run_summary(tickets, f"SPECIFIC IDs: {', '.join(ticket_ids)}")
            return

        await self._delete_tickets_batch([ticket.id for ticket in tickets])
        self._print_deletion_results(len(tickets), f"specified tickets")

    async def _delete_tickets_batch(self, ticket_ids: List[str], batch_size: int = 50) -> None:
        """Delete tickets in batches."""
        successful_deletions = 0
        failed_deletions = 0

        for i in range(0, len(ticket_ids), batch_size):
            batch = ticket_ids[i:i + batch_size]

            for ticket_id in batch:
                try:
                    success = await self.ticket_service.delete_ticket(ticket_id)
                    if success:
                        successful_deletions += 1
                        logging.debug(f"Successfully deleted ticket: {ticket_id}")
                    else:
                        failed_deletions += 1
                        logging.error(f"Failed to delete ticket: {ticket_id}")
                except Exception as e:
                    failed_deletions += 1
                    logging.error(f"Error deleting ticket {ticket_id}: {str(e)}")

        logging.info(f"Deletion completed. Successful: {successful_deletions}, Failed: {failed_deletions}")

    def _print_dry_run_summary(self, tickets, filter_description: str) -> None:
        """Print dry run summary without actually deleting tickets."""
        print("\\n=== DRY RUN SUMMARY ===")
        print(f"Filter: {filter_description}")
        print(f"Tickets found: {len(tickets)}")

        if tickets:
            print("\\nTickets to be deleted:")
            for ticket in tickets[:10]:  # Show first 10
                print(f"  - {ticket.id}: {ticket.title} (Status: {ticket.status}, Priority: {ticket.priority})")

            if len(tickets) > 10:
                print(f"  ... and {len(tickets) - 10} more tickets")

        print("\\nUse --no-dry-run to actually delete the tickets.")

    def _print_deletion_results(self, count: int, description: str) -> None:
        """Print deletion results."""
        print("\\n=== BULK TICKET DELETION RESULTS ===")
        print(f"Successfully processed {count} {description}")


async def main():
    parser = argparse.ArgumentParser(description="Bulk ticket deletion script")

    # Deletion filters (mutually exclusive)
    filter_group = parser.add_mutually_exclusive_group(required=True)
    filter_group.add_argument('--all', action='store_true', help='Delete all tickets')
    filter_group.add_argument('--status', choices=['OPEN', 'HIGH', 'CRITICAL', 'RESOLVED', 'ESCALATED', 'CLOSED'], help='Delete tickets by status')
    filter_group.add_argument('--priority', choices=['LOW', 'MEDIUM', 'HIGH', 'URGENT'], help='Delete tickets by priority')
    filter_group.add_argument('--team', type=str, help='Delete tickets by team')
    filter_group.add_argument('--category', type=str, help='Delete tickets by category')
    filter_group.add_argument('--ids', type=str, help='Delete specific tickets by comma-separated IDs')

    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=True,
        help="Show what would be deleted without actually deleting tickets"
    )
    parser.add_argument(
        '--no-dry-run',
        action='store_true',
        help="Actually delete the tickets"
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

    # Determine if we should actually delete tickets
    dry_run = args.dry_run and not args.no_dry_run

    deleter = BulkTicketDeleter()

    try:
        await deleter.initialize()

        if args.all:
            await deleter.delete_all_tickets(dry_run=dry_run)
        elif args.status:
            await deleter.delete_by_status(TicketStatus(args.status), dry_run=dry_run)
        elif args.priority:
            await deleter.delete_by_priority(Priority(args.priority), dry_run=dry_run)
        elif args.team:
            await deleter.delete_by_team(args.team, dry_run=dry_run)
        elif args.category:
            await deleter.delete_by_category(args.category, dry_run=dry_run)
        elif args.ids:
            ticket_ids = [id.strip() for id in args.ids.split(',')]
            await deleter.delete_by_ids(ticket_ids, dry_run=dry_run)

    except Exception as e:
        logging.error(f"Script failed: {str(e)}")
        sys.exit(1)
    finally:
        await deleter.cleanup()


if __name__ == "__main__":
    asyncio.run(main())