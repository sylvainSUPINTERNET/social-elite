from fastapi import APIRouter

from business.business import list_business
from business.schemas import BusinessRead

router = APIRouter(prefix="/businesses", tags=["businesses"])


# Plain `def`, not `async def`: the database calls are synchronous,
# so FastAPI runs this in a thread instead of blocking the server.
@router.get("", response_model=list[BusinessRead])
def get_businesses():
    return list_business()
