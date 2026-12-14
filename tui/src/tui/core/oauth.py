"""OAuth2 authorization code flow, per provider (Google-based for now: YouTube)."""

import base64
import json
import os
import secrets
import threading
from concurrent.futures import Future
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx

from tui.config import REPO_ROOT
from tui.core.providers import ProviderInfo


class OAuthError(Exception):
    pass


class UnknownStateError(OAuthError):
    pass


@dataclass(frozen=True)
class OAuthClient:
    client_id: str
    client_secret: str
    auth_uri: str
    token_uri: str


@dataclass(frozen=True)
class Tokens:
    access_token: str
    refresh_token: str | None  # only sent on first consent (or with prompt=consent)
    expires_in: int
    scope: str
    token_type: str
    subject: str  # stable id of the platform account (Google `sub`)
    email: str  # platform account that gave consent


@cache
def load_client() -> OAuthClient:
    """Google OAuth client: GOOGLE_CLIENT_SECRET_FILE, or the client_secret_*.json at the repo root."""
    path = os.environ.get("GOOGLE_CLIENT_SECRET_FILE")
    if path:
        file = Path(path)
    else:
        matches = sorted(REPO_ROOT.glob("client_secret_*.json"))
        if not matches:
            raise OAuthError(
                f"No client_secret_*.json found in {REPO_ROOT}. Set GOOGLE_CLIENT_SECRET_FILE."
            )
        file = matches[0]

    data = json.loads(file.read_text(encoding="utf-8"))
    conf = data.get("installed") or data.get("web")
    if conf is None:
        raise OAuthError(f"{file.name}: expected an 'installed' or 'web' client.")
    return OAuthClient(
        client_id=conf["client_id"],
        client_secret=conf["client_secret"],
        auth_uri=conf.get("auth_uri", "https://accounts.google.com/o/oauth2/v2/auth"),
        token_uri=conf.get("token_uri", "https://oauth2.googleapis.com/token"),
    )


def _env_auth_url(provider: ProviderInfo) -> tuple[str, dict[str, str]] | None:
    """Consent URL from .env, split into (base URL, query params)."""
    url = os.environ.get(provider.auth_url_env, "").strip().strip('"')
    if not url:
        return None
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", "")), dict(parse_qsl(parts.query))


def redirect_uri(provider: ProviderInfo) -> str:
    env = _env_auth_url(provider)
    if env and env[1].get("redirect_uri"):
        return env[1]["redirect_uri"]
    return provider.default_redirect_uri


def build_authorization_url(provider: ProviderInfo, state: str) -> str:
    """Consent URL: the one from .env (or defaults), plus the state and the required scopes."""
    client = load_client()
    env = _env_auth_url(provider)
    if env:
        base, params = env
    else:
        base, params = client.auth_uri, {
            "scope": " ".join(provider.default_scopes),
            "access_type": "offline",  # ask for a refresh token
            "prompt": "consent",  # always return a refresh token, even if already granted
        }

    params.setdefault("client_id", client.client_id)
    params.setdefault("response_type", "code")
    params["redirect_uri"] = redirect_uri(provider)
    scopes = params.get("scope", "").split()
    params["scope"] = " ".join(dict.fromkeys([*provider.required_scopes, *scopes]))
    params["state"] = state
    return f"{base}?{urlencode(params)}"


def exchange_code(provider: ProviderInfo, code: str) -> Tokens:
    """Exchange an authorization code for an access token + refresh token."""
    client = load_client()
    resp = httpx.post(
        client.token_uri,
        data={
            "client_id": client.client_id,
            "client_secret": client.client_secret,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri(provider),
        },
        timeout=15,
    )
    body = resp.json()
    if resp.status_code != 200:
        raise OAuthError(f"{body.get('error')}: {body.get('error_description', '')}".strip(": "))
    subject, email = _identity_from_id_token(body.get("id_token"))
    return Tokens(
        subject=subject,
        email=email,
        access_token=body["access_token"],
        refresh_token=body.get("refresh_token"),
        expires_in=body["expires_in"],
        scope=body.get("scope", ""),
        token_type=body.get("token_type", "Bearer"),
    )


def _identity_from_id_token(id_token: str | None) -> tuple[str, str]:
    """Read (subject, email) from the ID token.

    No signature check: the token comes straight from Google's token endpoint over TLS
    (allowed by OpenID Connect Core, section 3.1.3.7).
    """
    if not id_token:
        raise OAuthError("No ID token returned: is the 'openid email' scope granted?")
    payload = id_token.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    if not claims.get("email") or not claims.get("email_verified", False):
        raise OAuthError("No verified email returned for this account.")
    return claims["sub"], claims["email"].lower()


# --- Pending flows -------------------------------------------------------------
# A flow is started (CLI or /auth/<provider>/login), then completed by the callback.
# The `state` links the two and protects against CSRF.
# In-memory: only works when the callback hits the same process that started the flow.


@dataclass
class _Flow:
    provider: ProviderInfo
    future: Future[Tokens]


_pending: dict[str, _Flow] = {}
_lock = threading.Lock()


def start_flow(provider: ProviderInfo) -> tuple[str, Future[Tokens]]:
    """Register a new flow. Returns (authorization URL, future resolved by the callback)."""
    state = secrets.token_urlsafe(24)
    url = build_authorization_url(provider, state)
    flow = _Flow(provider, Future())
    with _lock:
        _pending[state] = flow
    return url, flow.future


def complete_flow(provider: ProviderInfo, state: str, code: str | None, error: str | None) -> Tokens:
    """Called by the callback: exchange the code and resolve the matching flow."""
    with _lock:
        flow = _pending.get(state)
        if flow is None or flow.provider.id != provider.id:
            raise UnknownStateError("Unknown or expired OAuth state.")
        del _pending[state]

    try:
        if error:
            raise OAuthError(f"Authorization denied: {error}")
        if not code:
            raise OAuthError("Missing authorization code.")
        tokens = exchange_code(provider, code)
    except OAuthError as e:
        flow.future.set_exception(e)
        raise
    flow.future.set_result(tokens)
    return tokens
