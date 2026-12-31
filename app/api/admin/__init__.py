"""The internal panel's API: everything under /api/3eye, for admins only."""
from fastapi import APIRouter, Depends

from app.api.admin.overview import router as overview_router
from app.api.admin.users import router as users_router
from app.core.security import require_admin

router = APIRouter(prefix="/api/3eye", dependencies=[Depends(require_admin)])


@router.get("/me")
def whoami(admin_id: str = Depends(require_admin)):
    """The web app asks this before it loads the panel."""
    return {"id": admin_id}


router.include_router(overview_router)
router.include_router(users_router)
