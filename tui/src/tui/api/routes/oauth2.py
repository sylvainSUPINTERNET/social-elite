"""OAuth2 endpoints (thin layer over tui.core.oauth)."""

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse

from tui.core.oauth import OAuthError, UnknownStateError, complete_flow, start_flow
from tui.core.providers import ProviderInfo, get_provider

log = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["oauth2"])


def _provider(name: str) -> ProviderInfo:
    try:
        return get_provider(name)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None


def _page(title: str, message: str, status_code: int = 200) -> HTMLResponse:
    html = f"<!doctype html><title>{title}</title><h1>{title}</h1><p>{message}</p>"
    return HTMLResponse(html, status_code=status_code)


@router.get("/{provider}/login")
def login(provider: str) -> RedirectResponse:
    """Start the consent flow from a browser (without the CLI)."""
    url, _ = start_flow(_provider(provider))
    return RedirectResponse(url)


@router.get("/{provider}/callback")
def callback(
    provider: str, state: str, code: str | None = None, error: str | None = None
) -> HTMLResponse:
    """The provider redirects here after consent: exchange the code for tokens."""
    info = _provider(provider)
    try:
        tokens = complete_flow(info, state, code, error)
    except UnknownStateError as e:
        return _page("Invalid request", str(e), status_code=400)
    except OAuthError as e:
        return _page("Authorization failed", str(e), status_code=400)

    log.info("%s OAuth completed for %s", info.label, tokens.email)
    return _page("Authorization complete", "You can close this tab and go back to the terminal.")
