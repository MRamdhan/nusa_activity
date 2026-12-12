import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.session import get_db


router = APIRouter()

logger = logging.getLogger(__name__)


@router.get("/health")
def health_check():

    return {
        "status": "ok",
        "service": "NusaActivity Backend",
    }


@router.get("/health/database")
def database_health_check(
    db: Session = Depends(get_db),
):

    try:

        db.execute(text("SELECT 1"))

        return {
            "status": "ok",
            "database": "MySQL",
            "message": "Database connection successful",
        }

    except SQLAlchemyError:

        logger.exception("Database connection failed")

        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        )