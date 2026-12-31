from fastapi import APIRouter, Depends

from app.core.plans import list_plans
from app.db.session import get_db

router = APIRouter(tags=["plans"])


@router.get("/plans")
def plans(conn=Depends(get_db)):
    """Public: the web app shows prices and limits to signed-out visitors too."""
    return list_plans(conn)
