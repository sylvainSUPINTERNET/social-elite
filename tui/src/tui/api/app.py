"""FastAPI application."""

from fastapi import FastAPI

from tui.api.routes import accounts, oauth2

app = FastAPI(title="Social Elite API")
app.include_router(accounts.router)
app.include_router(oauth2.router)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}
