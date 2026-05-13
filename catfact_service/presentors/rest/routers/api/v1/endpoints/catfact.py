from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, HTTPException, status

from catfact_service.application.exceptions import CatFactUnavailable
from catfact_service.domains.use_cases.queries.get_daily_fact import (
    GetDailyFactUseCase,
)
from catfact_service.presentors.rest.routers.api.v1.schemas.catfact import (
    DailyFactResponse,
)

router = APIRouter(prefix="/catfact", tags=["catfact"], route_class=DishkaRoute)


@router.get("/daily-fact", response_model=DailyFactResponse)
async def get_daily_fact(
    use_case: FromDishka[GetDailyFactUseCase],
) -> DailyFactResponse:
    try:
        result = await use_case.execute()
    except CatFactUnavailable:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="cat fact provider unavailable",
        )
    return DailyFactResponse(
        fact=result.fact.fact,
        length=result.fact.length,
        stale=result.stale,
    )
