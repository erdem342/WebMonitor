
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.monitor_service import check_all_sites

scheduler = AsyncIOScheduler()

def start_scheduler():
    """Запускает автоматический мониторинг."""

    scheduler.add_job(
        check_all_sites,
        trigger="interval",
        seconds=60,
        id="website_monitoring",
        replace_existing=True,
        max_instances=1
    )

    scheduler.start()


def stop_scheduler():
    """Останавливает планировщик."""

    if scheduler.running:
        scheduler.shutdown(wait=False)