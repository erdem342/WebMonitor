import asyncio

from app.database import SessionLocal
from app import models
from app.monitor import check_website


async def check_all_sites():
    """Проверяет все активные сайты и сохраняет результаты."""

    db = SessionLocal()

    try:
        sites = db.query(models.Site).filter(
            models.Site.is_active == True
        ).all()

        for site in sites:
            result = await check_website(site.url)

            history = models.CheckHistory(
                site_id=site.id,
                status_code=result["status_code"],
                response_time=result["response_time"],
                is_available=result["is_available"],
                error_message=result["error_message"]
            )

            db.add(history)
            db.commit()

    finally:
        db.close()


async def check_single_site(site_id: int):
    """Проверяет один сайт по его ID."""

    db = SessionLocal()

    try:
        site = db.query(models.Site).filter(
            models.Site.id == site_id
        ).first()

        if not site:
            return None

        result = await check_website(site.url)

        history = models.CheckHistory(
            site_id=site.id,
            status_code=result["status_code"],
            response_time=result["response_time"],
            is_available=result["is_available"],
            error_message=result["error_message"]
        )

        db.add(history)
        db.commit()
        db.refresh(history)

        return history

    finally:
        db.close()