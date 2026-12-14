"""Configuration: project paths + .env loading."""

from pathlib import Path

from dotenv import load_dotenv

# src/tui/config.py -> parents[2] = tui/ folder, parents[3] = repo root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = PROJECT_ROOT.parent

# tui/.env takes precedence, then the .env at the repo root.
# Variables already set in the environment are never overridden.
load_dotenv(PROJECT_ROOT / ".env")
load_dotenv(REPO_ROOT / ".env")
