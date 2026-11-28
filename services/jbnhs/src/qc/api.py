from fastapi import APIRouter

from .pages.api import router as pages_router
from .revisions.api import router as revisions_router
from .entities.api import router as entities_router


router = APIRouter()
router.include_router(pages_router)
router.include_router(revisions_router)
router.include_router(entities_router)
