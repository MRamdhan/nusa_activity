from fastapi import APIRouter
from app.api.v1.endpoints import activities
from app.api.v1.endpoints import activity_publication

from app.api.v1.endpoints import (
    health,
    auth,
    users,
    categories,
    organizations,
)


api_router = APIRouter()


api_router.include_router(
    health.router,
    tags=["Health Check"],
)

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"],
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"],
)

api_router.include_router(
    categories.router,
    prefix="/categories",
    tags=["Categories"],
)

api_router.include_router(
    organizations.router,
    prefix="/organizations",
    tags=["Organizations"],
)

api_router.include_router(
    activities.router,
    prefix="/activities",
    tags=["Activities"],
)

api_router.include_router(
    activity_publication.router,
    prefix="/activities",
    tags=["Activity Publication"],
)