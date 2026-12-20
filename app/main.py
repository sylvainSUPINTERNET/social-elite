import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from business.router import router as business_router  # also loads .env (see db/session.py)

# Frontend URLs allowed to call the API from a browser, separated by commas.
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")

app = FastAPI(title="Social Elite API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in CORS_ORIGINS.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(business_router)
