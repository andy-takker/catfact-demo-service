from fastapi import APIRouter

from catfact_service.presentors.rest.routers.api.v1.endpoints.catfact import (
    router as catfact_router,
)

router = APIRouter(prefix="/v1")
router.include_router(catfact_router)
