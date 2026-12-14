"""Supported account providers (platforms) and their OAuth settings."""

from dataclasses import dataclass
from enum import StrEnum


class Provider(StrEnum):
    YOUTUBE = "youtube"


@dataclass(frozen=True)
class ProviderInfo:
    id: Provider
    label: str
    # .env variable holding the consent URL (client_id, redirect_uri, scopes...)
    auth_url_env: str
    # Scopes the code relies on: always added to the consent URL
    required_scopes: tuple[str, ...]
    # Used when the .env variable is not set
    default_scopes: tuple[str, ...]
    default_redirect_uri: str


PROVIDERS: dict[Provider, ProviderInfo] = {
    Provider.YOUTUBE: ProviderInfo(
        id=Provider.YOUTUBE,
        label="YouTube",
        auth_url_env="OAUTH_URL_YTB",
        required_scopes=("openid", "email"),  # account email from the ID token
        default_scopes=(
            "https://www.googleapis.com/auth/youtube.upload",
            "https://www.googleapis.com/auth/youtube",
        ),
        default_redirect_uri="http://localhost:8000/auth/youtube/callback",
    ),
}


def get_provider(value: str) -> ProviderInfo:
    try:
        return PROVIDERS[Provider(value.lower())]
    except ValueError:
        supported = ", ".join(p.value for p in PROVIDERS)
        raise ValueError(f"Unknown provider: {value} (supported: {supported})") from None
