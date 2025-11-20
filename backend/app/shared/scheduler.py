import asyncio
from typing import Callable, Any, Dict
from datetime import datetime, timezone
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger

from app.shared.database import db_manager
from app.bot.service import BotService


class UrgencyBoardScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    async def init_services(self):
        """Initialize services with database connection."""
        await db_manager.connect()
        self.bot_service = BotService(db_manager.client)

    def start(self) -> None:
        """Start the scheduler with all jobs."""
        if not self.scheduler.running:
            # Schedule bot assignment check every 5 seconds
            self.scheduler.add_job(
                func=self._check_ticket_assignments,
                trigger=IntervalTrigger(seconds=2),
                id="ticket_assignment_check",
                name="Assign Chelsea/Man City tickets and descale",
                replace_existing=True
            )

            # Schedule daily analytics and cleanup at 2 AM
            self.scheduler.add_job(
                func=self._daily_maintenance,
                trigger=CronTrigger(hour=2, minute=0),
                id="daily_maintenance",
                name="Daily maintenance and cleanup",
                replace_existing=True
            )

            self.scheduler.start()
            print("🤖 Scheduler started")

    def shutdown(self) -> None:
        """Shutdown the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown(wait=True)
            print("🤖 Scheduler stopped")

    async def _daily_maintenance(self) -> None:
        """Scheduled job for daily maintenance and cleanup."""
        try:
            print(f"🧹 Running daily maintenance at {datetime.now(timezone.utc)}")

            print("📊 Daily Statistics:")
            print(f"   📋 System running normally")

            # TODO: In production, you might want to:
            # - Clean up old resolved tickets
            # - Send daily reports to administrators
            # - Check system health metrics

            print("✅ Daily maintenance completed")

        except Exception as e:
            print(f"❌ Error in daily maintenance: {str(e)}")

    async def _check_ticket_assignments(self) -> None:
        """Scheduled job to assign and descale tickets for Chelsea and Manchester City."""
        try:
            print(f"🤖 Checking ticket assignments at {datetime.now(timezone.utc)}")

            # Run the bot assignment check for Chelsea and Manchester City
            # NOTE: This is now handled by escalate_tickets_by_time() but kept for compatibility
            results = await self.bot_service.check_and_escalate_chelsea_and_manchester_city()

            total_assigned = results.get("total_assigned", 0)
            chelsea_count = len(results.get("chelsea_assignments", []))
            man_city_count = len(results.get("manchester_city_assignments", []))

            # Run time-based escalation for all tickets (5+ second rule)
            time_results = await self.bot_service.escalate_tickets_by_time()
            time_escalated = time_results.get("total_escalated", 0)

            # Count different types of time escalations
            assignment_descalations = sum(1 for t in time_results.get("time_escalated_tickets", [])
                                        if t.get("escalation_type") == "assignment_descalation")
            urgent_escalations = sum(1 for t in time_results.get("time_escalated_tickets", [])
                                   if t.get("escalation_type") == "urgent_escalation")
            normal_escalations = sum(1 for t in time_results.get("time_escalated_tickets", [])
                                   if t.get("escalation_type") == "normal_escalation")

            # Update priorities for all escalated tickets (other teams)
            priority_results = await self.bot_service.update_escalated_tickets_priority()
            priority_updates = priority_results.get("total_updated", 0)

            if time_escalated > 0 or priority_updates > 0:
                print(f"📈 Ticket updates completed:")
                if time_escalated > 0:
                    print(f"   ⏱️ Time-based escalation: {time_escalated} tickets (5+ seconds)")
                    if assignment_descalations > 0:
                        print(f"      🏆 {assignment_descalations} Chelsea/Man City tickets assigned and descalated to LOW+DESCALATED")
                    if urgent_escalations > 0:
                        print(f"      🚨 {urgent_escalations} other teams moved from HIGH to URGENT")
                    if normal_escalations > 0:
                        print(f"      📈 {normal_escalations} tickets escalated normally (LOW→MEDIUM, MEDIUM→HIGH)")
                if priority_updates > 0:
                    print(f"   ⬆️ Escalated priority for {priority_updates} other tickets")
            else:
                print("✅ No tickets needed escalation")

        except Exception as e:
            print(f"❌ Error in ticket assignment check: {str(e)}")

    def add_custom_job(
        self,
        func: Callable,
        trigger: Any,
        job_id: str,
        name: str = None,
        **kwargs
    ) -> None:
        """Add a custom job to the scheduler."""
        self.scheduler.add_job(
            func=func,
            trigger=trigger,
            id=job_id,
            name=name or job_id,
            replace_existing=True,
            **kwargs
        )

    def remove_job(self, job_id: str) -> None:
        """Remove a job from the scheduler."""
        try:
            self.scheduler.remove_job(job_id)
        except Exception:
            pass  # Job might not exist

    def get_job_status(self) -> Dict[str, Any]:
        """Get the status of all scheduled jobs."""
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
                "trigger": str(job.trigger)
            })

        return {
            "scheduler_running": self.scheduler.running,
            "job_count": len(jobs),
            "jobs": jobs
        }


# Global scheduler instance
urgency_scheduler = UrgencyBoardScheduler()

# Initialize scheduler with services
async def init_scheduler():
    """Initialize the scheduler with all required services."""
    await urgency_scheduler.init_services()
    urgency_scheduler.start()