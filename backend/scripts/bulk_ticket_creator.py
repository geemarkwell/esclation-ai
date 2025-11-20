#!/usr/bin/env python3
"""
Bulk Ticket Creation Script

This script allows creating multiple tickets at once based on various input formats:
- JSON file with ticket list
- YAML file with ticket configuration
- Template-based generation with variations

Usage:
    python scripts/bulk_ticket_creator.py --file tickets.json
    python scripts/bulk_ticket_creator.py --template template.yaml
    python scripts/bulk_ticket_creator.py --file tickets.json --dry-run
"""

import asyncio
import argparse
import json
import sys
import logging
from pathlib import Path
from typing import Dict, Any, List
import yaml

# Add the parent directory to Python path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from prisma import Prisma
from app.tickets.service import TicketService
from app.tickets.schemas import (
    TicketCreate,
    BulkTicketRequest,
    TicketTemplate,
    Priority,
    Team
)


class BulkTicketCreator:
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

    def parse_config_file(self, file_path: str) -> Dict[str, Any]:
        """Parse JSON or YAML configuration file."""
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {file_path}")

        with open(path, 'r', encoding='utf-8') as f:
            if path.suffix.lower() == '.json':
                return json.load(f)
            elif path.suffix.lower() in ['.yaml', '.yml']:
                return yaml.safe_load(f)
            else:
                raise ValueError(f"Unsupported file format: {path.suffix}")

    def create_tickets_from_config(self, config: Dict[str, Any]) -> List[TicketCreate]:
        """Convert configuration dict to TicketCreate objects."""
        tickets = []

        for ticket_data in config.get('tickets', []):
            try:
                # Convert string enums to enum objects
                priority = Priority(ticket_data.get('priority', 'LOW'))
                team = Team(ticket_data['team'])

                ticket = TicketCreate(
                    title=ticket_data['title'],
                    description=ticket_data['description'],
                    category=ticket_data['category'],
                    team=team,
                    priority=priority
                )
                tickets.append(ticket)
                logging.debug(f"Successfully created ticket: {ticket.title}")
            except Exception as e:
                logging.error(f"Error creating ticket {ticket_data.get('title', 'Unknown')}: {str(e)}")
                raise

        return tickets

    def create_template_from_config(self, config: Dict[str, Any]) -> TicketTemplate:
        """Convert configuration dict to TicketTemplate object."""
        template_data = config['template']

        # Convert string enums to enum objects
        priority = Priority(template_data.get('priority', 'LOW'))
        team = Team(template_data['team'])

        return TicketTemplate(
            base_title=template_data['base_title'],
            base_description=template_data['base_description'],
            category=template_data['category'],
            team=team,
            priority=priority,
            variations=template_data.get('variations', [])
        )

    async def create_tickets(self, config_file: str, dry_run: bool = False, batch_size: int = 10) -> None:
        """Create tickets from configuration file."""
        try:
            config = self.parse_config_file(config_file)
            logging.debug(f"Parsed config: {config}")

            # Process tickets first
            tickets = []
            if 'tickets' in config:
                logging.debug("Processing tickets from config...")
                tickets = self.create_tickets_from_config(config)
                logging.debug(f"Created {len(tickets)} tickets")

            # Create bulk request
            logging.debug("Creating BulkTicketRequest...")
            bulk_request = BulkTicketRequest(tickets=tickets, batch_size=batch_size)
            logging.debug("BulkTicketRequest created successfully")

            if tickets:
                logging.info(f"Loaded {len(tickets)} tickets from configuration")

            if 'template' in config:
                template = self.create_template_from_config(config)
                bulk_request.template = template
                logging.info(f"Loaded template with {len(template.variations)} variations")

            if dry_run:
                self._print_dry_run_summary(bulk_request)
                return

            # Create tickets
            result = await self.ticket_service.create_tickets_bulk(bulk_request)

            # Print results
            self._print_results(result)

        except Exception as e:
            logging.error(f"Error creating tickets: {str(e)}")
            raise

    def _print_dry_run_summary(self, bulk_request: BulkTicketRequest) -> None:
        """Print dry run summary without creating tickets."""
        print("\n=== DRY RUN SUMMARY ===")

        total_tickets = len(bulk_request.tickets)

        if bulk_request.template:
            template_tickets = len(bulk_request.template.variations) if bulk_request.template.variations else 1
            total_tickets += template_tickets
            print(f"Template tickets: {template_tickets}")

        if bulk_request.tickets:
            print(f"Direct tickets: {len(bulk_request.tickets)}")

        print(f"Total tickets to create: {total_tickets}")
        print(f"Batch size: {bulk_request.batch_size}")
        print(f"Number of batches: {(total_tickets + bulk_request.batch_size - 1) // bulk_request.batch_size}")
        print("\nUse --no-dry-run to actually create the tickets.")

    def _print_results(self, result) -> None:
        """Print creation results."""
        print("\n=== BULK TICKET CREATION RESULTS ===")
        print(f"Total requested: {result.total_requested}")
        print(f"Successfully created: {result.total_created}")
        print(f"Failed: {result.total_failed}")

        if result.created_tickets:
            print("\nCreated tickets:")
            for ticket in result.created_tickets:
                print(f"  - {ticket.id}: {ticket.title}")

        if result.failed_tickets:
            print("\nFailed tickets:")
            for failed in result.failed_tickets:
                print(f"  - {failed['ticket_data']['title']}: {failed['error']}")


async def main():
    parser = argparse.ArgumentParser(description="Bulk ticket creation script")
    parser.add_argument(
        '--file',
        required=True,
        help="Path to JSON/YAML configuration file"
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=True,
        help="Show what would be created without actually creating tickets"
    )
    parser.add_argument(
        '--no-dry-run',
        action='store_true',
        help="Actually create the tickets"
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=10,
        help="Number of tickets to process in each batch (default: 10)"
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

    # Determine if we should actually create tickets
    dry_run = args.dry_run and not args.no_dry_run

    creator = BulkTicketCreator()

    try:
        await creator.initialize()
        await creator.create_tickets(
            config_file=args.file,
            dry_run=dry_run,
            batch_size=args.batch_size
        )
    except Exception as e:
        logging.error(f"Script failed: {str(e)}")
        sys.exit(1)
    finally:
        await creator.cleanup()


if __name__ == "__main__":
    asyncio.run(main())