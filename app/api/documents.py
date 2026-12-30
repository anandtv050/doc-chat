from fastapi import APIRouter, Depends

from app.core.security import current_user
from app.db.session import get_db

router = APIRouter(tags=["documents"])
