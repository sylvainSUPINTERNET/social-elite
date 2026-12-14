"""Account endpoints (thin layer over tui.core.accounts)."""

from fastapi import APIRouter

from tui.core.accounts import list_accounts

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("")
def get_accounts() -> list[str]:
    return list_accounts()
