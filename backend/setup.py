#!/usr/bin/env python3
"""
Setup script for Urgency Board System

This script handles:
1. Installing dependencies
2. Generating Prisma client
3. Creating database
4. Running migrations
5. Adding sample data
"""

import asyncio
import subprocess
import sys
import os
from pathlib import Path


def run_command(command: str, description: str) -> bool:
    """Run a shell command and return success status."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"   Command: {command}")
        print(f"   Error: {e.stderr}")
        return False


async def setup_database():
    """Setup database and initialize with sample data."""
    try:
        # Import required modules
        from app.shared.database import init_database, db_manager
        from app.shared.sample_data import initialize_sample_data

        print("🔄 Initializing database connection...")
        await init_database()

        print("🌱 Adding sample data...")
        await initialize_sample_data(db_manager.client)

        print("✅ Database setup completed!")
        return True

    except Exception as e:
        print(f"❌ Database setup failed: {str(e)}")
        return False


def main():
    """Main setup function."""
    print("🚀 Setting up Urgency Board System")
    print("=" * 50)

    # Check if we're in the right directory
    if not os.path.exists("schema.prisma"):
        print("❌ schema.prisma not found. Please run this script from the backend directory.")
        sys.exit(1)

    # Step 1: Install Python dependencies
    if not run_command(
        "pip install -r requirements.txt",
        "Installing Python dependencies"
    ):
        print("❌ Failed to install dependencies. Please check your Python environment.")
        sys.exit(1)

    # Step 2: Generate Prisma client
    if not run_command(
        "prisma generate",
        "Generating Prisma client"
    ):
        print("❌ Failed to generate Prisma client. Make sure prisma is installed.")
        sys.exit(1)

    # Step 3: Create database and run migrations
    if not run_command(
        "prisma db push",
        "Creating database and applying schema"
    ):
        print("❌ Failed to create database. Please check your schema.")
        sys.exit(1)

    # Step 4: Initialize database with sample data
    print("🔄 Setting up database with sample data...")
    try:
        asyncio.run(setup_database())
    except Exception as e:
        print(f"❌ Failed to initialize sample data: {str(e)}")
        sys.exit(1)

    print("=" * 50)
    print("🎉 Setup completed successfully!")
    print()
    print("Next steps:")
    print("1. Start the server: uvicorn main:app --reload")
    print("2. Visit http://localhost:8000/docs for API documentation")
    print("3. Check the board view: http://localhost:8000/tickets/board/view")
    print()
    print("Sample endpoints:")
    print("- GET  /tickets/ - List all tickets")
    print("- POST /tickets/ - Create a new ticket")
    print("- GET  /tickets/board/view - View the urgency board")
    print("- GET  /tickets/analytics/summary - System analytics")
    print("- POST /tickets/escalation/run - Manually trigger escalation")


if __name__ == "__main__":
    main()