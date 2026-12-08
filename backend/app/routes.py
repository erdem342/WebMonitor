from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.monitor_service import check_single_site


router = APIRouter()


# Получение списка сайтов
@router.get("/sites", response_model=list[schemas.SiteResponse])
def get_sites(db: Session = Depends(get_db)):
    return db.query(models.Site).all()


# Добавление нового сайта
@router.post(
    "/sites",
    response_model=schemas.SiteResponse,
    status_code=201
)
def create_site(
    site: schemas.SiteCreate,
    db: Session = Depends(get_db)
):
    url = str(site.url).rstrip("/")

    existing_site = db.query(models.Site).filter(
        models.Site.url == url
    ).first()

    if existing_site:
        raise HTTPException(
            status_code=409,
            detail="Этот сайт уже добавлен"
        )

    new_site = models.Site(
        name=site.name,
        url=url
    )

    db.add(new_site)
    db.commit()
    db.refresh(new_site)

    return new_site


# Удаление сайта
@router.delete("/sites/{site_id}")
def delete_site(
    site_id: int,
    db: Session = Depends(get_db)
):
    site = db.query(models.Site).filter(
        models.Site.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Сайт не найден"
        )

    db.delete(site)
    db.commit()

    return {
        "message": "Сайт успешно удалён"
    }


# Ручная проверка сайта
@router.post("/sites/{site_id}/check")
async def check_site(site_id: int):
    result = await check_single_site(site_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Сайт не найден"
        )

    return {
        "id": result.id,
        "site_id": result.site_id,
        "status_code": result.status_code,
        "response_time": result.response_time,
        "is_available": result.is_available,
        "checked_at": result.checked_at,
        "error_message": result.error_message
    }


# Получение истории проверок сайта
@router.get(
    "/sites/{site_id}/history",
    response_model=list[schemas.CheckHistoryResponse]
)
def get_site_history(
    site_id: int,
    db: Session = Depends(get_db)
):
    site = db.query(models.Site).filter(
        models.Site.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Сайт не найден"
        )

    return db.query(models.CheckHistory).filter(
        models.CheckHistory.site_id == site_id
    ).order_by(
        models.CheckHistory.checked_at.desc(),
        models.CheckHistory.id.desc()
    ).all()


# Получение статистики отдельного сайта
@router.get("/sites/{site_id}/statistics")
def get_site_statistics(
    site_id: int,
    db: Session = Depends(get_db)
):
    site = db.query(models.Site).filter(
        models.Site.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=404,
            detail="Сайт не найден"
        )

    checks = db.query(models.CheckHistory).filter(
        models.CheckHistory.site_id == site_id
    ).all()

    total_checks = len(checks)

    successful_checks = sum(
        1 for check in checks
        if check.is_available
    )

    failed_checks = total_checks - successful_checks

    availability = (
        successful_checks / total_checks * 100
        if total_checks > 0 else 0
    )

    response_times = [
        check.response_time
        for check in checks
        if check.response_time is not None
    ]

    average_response_time = (
        sum(response_times) / len(response_times)
        if response_times else None
    )

    # Получение последней проверки
    last_check = db.query(models.CheckHistory).filter(
        models.CheckHistory.site_id == site_id
    ).order_by(
        models.CheckHistory.checked_at.desc(),
        models.CheckHistory.id.desc()
    ).first()

    return {
        "site_id": site.id,
        "site_name": site.name,
        "total_checks": total_checks,
        "successful_checks": successful_checks,
        "failed_checks": failed_checks,
        "availability_percent": round(
            availability, 2
        ),
        "average_response_time": (
            round(average_response_time, 2)
            if average_response_time is not None
            else None
        ),
        "last_status": (
            last_check.is_available
            if last_check else None
        ),
        "last_checked_at": (
            last_check.checked_at
            if last_check else None
        ),
        "last_status_code": (
            last_check.status_code
            if last_check else None
        )
    }


# Получение общей статистики всех сайтов
@router.get("/statistics")
def get_global_statistics(
    db: Session = Depends(get_db)
):
    sites = db.query(models.Site).all()

    checks = db.query(models.CheckHistory).all()

    total_checks = len(checks)

    successful_checks = sum(
        1 for check in checks
        if check.is_available
    )

    failed_checks = total_checks - successful_checks

    response_times = [
        check.response_time
        for check in checks
        if check.response_time is not None
    ]

    average_response_time = (
        sum(response_times) / len(response_times)
        if response_times else None
    )

    return {
        "total_sites": len(sites),
        "total_checks": total_checks,
        "successful_checks": successful_checks,
        "failed_checks": failed_checks,
        "average_response_time": (
            round(average_response_time, 2)
            if average_response_time is not None
            else None
        )
    }