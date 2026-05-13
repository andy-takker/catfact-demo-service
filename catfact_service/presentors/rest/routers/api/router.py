from fastapi import APIRouter

from catfact_service.presentors.rest.routers.api.v1.router import router as v1_router

router = APIRouter(prefix="/api")
router.include_router(v1_router)
