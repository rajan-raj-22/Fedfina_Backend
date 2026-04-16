from fastapi import APIRouter, Depends, Query
from app.auth.dependencies import get_current_user
from app.analytics.service import (
    get_summary, get_call_volume, get_outcomes_distribution,
    get_satisfaction_distribution, get_query_categories,
)

router = APIRouter()


@router.get("/summary")
async def summary(
    client_id: str = Query(None),
    _=Depends(get_current_user),
):
    return await get_summary(client_id=client_id)


@router.get("/volume")
async def volume(
    days: int = Query(30, ge=1, le=90),
    client_id: str = Query(None),
    _=Depends(get_current_user),
):
    return await get_call_volume(days=days, client_id=client_id)


@router.get("/outcomes")
async def outcomes(
    client_id: str = Query(None),
    _=Depends(get_current_user),
):
    return await get_outcomes_distribution(client_id=client_id)


@router.get("/satisfaction")
async def satisfaction(
    client_id: str = Query(None),
    _=Depends(get_current_user),
):
    return await get_satisfaction_distribution(client_id=client_id)


@router.get("/query-categories")
async def query_categories(
    client_id: str = Query(None),
    _=Depends(get_current_user),
):
    return await get_query_categories(client_id=client_id)
