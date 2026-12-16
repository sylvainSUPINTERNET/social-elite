# Social Elite

## TUI / CLI

Python project in this folder (`tui/`), managed with [uv](https://docs.astral.sh/uv/).

- **TUI**: [Textual](https://textual.textualize.io/)
- **CLI**: [Typer](https://typer.tiangolo.com/) + [questionary](https://questionary.readthedocs.io/) for interactive prompts
- **API**: [FastAPI](https://fastapi.tiangolo.com/) served by [Uvicorn](https://www.uvicorn.org/)
- **Database**: [SQLAlchemy 2](https://docs.sqlalchemy.org/) (ORM) + [Alembic](https://alembic.sqlalchemy.org/) (migrations)

### Setup

```bash
cd tui
uv sync
uv run alembic upgrade head   # create / update the database
```

### Usage

```bash
uv run social-elite                                  # no argument → launch the TUI
uv run social-elite tui                              # same
uv run social-elite api                              # start the API on http://127.0.0.1:8000
uv run social-elite accounts new me@gmail.com        # create a Social Elite account (prompts if no email)
uv run social-elite accounts list                    # list accounts (* = current) + connected platforms
uv run social-elite accounts use me@gmail.com        # set the current account (prompts if no email)
uv run social-elite accounts current                 # show the account in use, and why
uv run social-elite accounts unuse                   # clear the current account
uv run social-elite connect                          # connect a platform to the current account (OAuth)
uv run social-elite connect youtube                  # same, platform as argument
uv run social-elite connections list                 # platforms connected to the current account
uv run social-elite disconnect youtube               # remove a connection (and its token)
uv run social-elite agents new                       # start an agent on the current account
uv run social-elite agents new -a me@gmail.com -y    # non-interactive (scripts)
uv run social-elite --help                           # list commands
```

In the TUI: `q` to quit.

#### Current account

Like `kubectl config use-context`: `accounts use <email>` saves the current account in a per-user config file, so the other commands don't need `--account` every time.

The account used by a command is resolved in this order:

1. `--account` / `-a` option
2. `SOCIAL_ELITE_ACCOUNT` environment variable (handy for scripts)
3. current account saved by `accounts use`

The first account created with `accounts new` becomes the current account automatically.

Config file (override the folder with `SOCIAL_ELITE_CONFIG_DIR`):

| OS | Path |
|---|---|
| Windows | `%LOCALAPPDATA%\social-elite\config.json` |
| Linux | `~/.config/social-elite/config.json` |
| macOS | `~/Library/Application Support/social-elite/config.json` |

### API

```bash
uv run social-elite api                    # http://127.0.0.1:8000
uv run social-elite api --reload           # auto-reload on code changes (dev)
uv run social-elite api --host 0.0.0.0 --port 9000
```

Interactive docs: http://127.0.0.1:8000/docs (Swagger) and http://127.0.0.1:8000/redoc.

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/accounts` | List accounts |
| GET | `/auth/{provider}/login` | Start the OAuth consent flow (e.g. `/auth/youtube/login`) |
| GET | `/auth/{provider}/callback` | OAuth redirect URI: exchanges the code for tokens |

Routes live in `src/tui/api/routes/` and stay thin: the logic belongs in `core/`, shared with the CLI and the TUI.

### Database

Default: SQLite at `tui/data/social_elite.db` (created automatically, ignored by git).
To use another database, set `DATABASE_URL` (e.g. `postgresql+psycopg://user:pass@localhost/social_elite`, adding the driver with `uv add`).

#### Environment variables

Loaded from `tui/.env`, then from `.env` at the repo root (both gitignored):

| Variable | Purpose |
|---|---|
| `ENCRYPTION_KEY` | **Required.** Fernet key used to encrypt sensitive columns (`connections.refresh_token`). |
| `DATABASE_URL` | Optional. Defaults to local SQLite. |
| `GOOGLE_CLIENT_SECRET_FILE` | Optional. Google OAuth client JSON. Defaults to `client_secret_*.json` at the repo root (`social-elite/`, not `tui/`). |
| `OAUTH_URL_YTB` | Optional. YouTube consent URL (see [Providers](#providers)). |
| `SOCIAL_ELITE_ACCOUNT` | Optional. Account to use, overrides the current account. |
| `SOCIAL_ELITE_CONFIG_DIR` | Optional. Folder of the per-user config file. |

Generate a key:

```bash
uv run python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

> ⚠️ Losing or changing `ENCRYPTION_KEY` makes already stored tokens unreadable: the OAuth consent will have to be redone for every account. Keep it somewhere safe (password manager).

`EncryptedString` columns (`src/tui/db/types.py`) are encrypted in the database and read as plaintext in the code, with nothing else to do.

Models live in `src/tui/db/models.py`. Run all commands from `tui/`:

```bash
uv run alembic upgrade head                            # apply all migrations
uv run alembic revision --autogenerate -m "message"    # generate a migration after changing models
uv run alembic downgrade -1                            # revert the last migration
uv run alembic current                                 # current database revision
uv run alembic history                                 # list migrations
uv run alembic check                                   # check models and database are in sync
```

Workflow to change the schema:

1. Edit / add a model in `src/tui/db/models.py`
2. `uv run alembic revision --autogenerate -m "add xxx"`
3. **Review** the generated file in `migrations/versions/` (autogenerate doesn't catch everything, e.g. renames)
4. `uv run alembic upgrade head`

Usage in code:

```python
from sqlalchemy import select
from tui.db import Account, get_session

with get_session() as session:          # commits at the end of the block, rolls back on error
    session.add(Account(email="me@gmail.com"))

with get_session() as session:
    accounts = session.scalars(select(Account)).all()
```

### Dev

```bash
uv run textual run --dev src/tui/main.py   # live CSS reload
uv run textual console                     # debug console (in another terminal)
```

### Structure

```
tui/
├── alembic.ini          # Alembic config
├── migrations/          # env.py + versions/ (migration files)
├── data/                # local SQLite database (gitignored)
└── src/tui/
    ├── __init__.py      # entry point (main → CLI)
    ├── api/             # FastAPI app (app.py) + routes/
    ├── cli.py           # Typer commands
    ├── config.py        # paths + .env loading
    ├── main.py          # Textual app (TUI)
    ├── core/            # business logic shared by TUI / CLI / API
    │   ├── accounts.py
    │   ├── connections.py   # platforms connected to an account
    │   ├── agents.py
    │   ├── context.py       # current account resolution
    │   ├── oauth.py         # OAuth2 flow (consent URL, code exchange)
    │   ├── providers.py     # supported platforms + their OAuth settings
    │   └── user_config.py   # per-user config file (platformdirs)
    └── db/
        ├── base.py      # declarative Base + TimestampMixin (created_at / updated_at)
        ├── models.py    # models (Account, Connection, Agent)
        ├── types.py     # custom types (EncryptedString)
        └── session.py   # engine, DATABASE_URL, get_session()
```

## Accounts, connections & OAuth2

Two levels:

- **Account**: a Social Elite account, identified by an email (`accounts new`). Local, no OAuth.
- **Connection**: a platform (YouTube, later Instagram / Facebook / TikTok...) connected to an account, with its OAuth refresh token (encrypted). An account can have several connections, including several of the same platform (e.g. two YouTube channels).

```
accounts (email)  1 ──── n  connections (provider, external_id, display_name, refresh_token, scopes, status)
```

Later, an agent creates a video for an account, and publishing targets all or some of its connections.

```bash
uv run social-elite accounts new me@gmail.com   # 1. create the account (becomes current if none)
uv run social-elite connect youtube             # 2. connect YouTube to it
uv run social-elite connections list            # 3. check
```

`social-elite connect` runs the whole authorization code flow:

1. asks for the platform (provider): only **YouTube** for now,
2. reads the provider's consent URL from `.env` (`OAUTH_URL_YTB` for YouTube),
3. starts the FastAPI app temporarily (callback route) on the port of that URL's `redirect_uri`,
4. opens the browser on the consent page,
5. the provider redirects to `/auth/<provider>/callback`, which exchanges the code for tokens,
6. the CLI stores the connection on the current account (`--account` to target another one).

A platform account is identified by its id on the platform (`external_id`, the Google `sub` for YouTube): connecting the same channel again only refreshes its token. `disconnect` deletes the connection and its token from the database (the app access can be revoked at https://myaccount.google.com/permissions). Deleting an account deletes its connections.

> `connect` can't run while `social-elite api` is running: both need the callback port (8000).

The flow can also be started from the browser while the API is running: http://localhost:8000/auth/youtube/login (the token is not saved in this case: no account is attached).

### Providers

| Provider | Consent URL (`.env`) | Callback |
|---|---|---|
| `youtube` | `OAUTH_URL_YTB` | `/auth/youtube/callback` |

The consent URL from `.env` is used as is (client id, `redirect_uri`, scopes, `access_type`...). The code only adds:

- `state`: random value per flow, against CSRF,
- the scopes the code needs (`openid email` for YouTube, to get the account email).

If the variable is missing, a default URL is built (YouTube scopes, `http://localhost:8000/auth/youtube/callback`).

Example for YouTube (one line in `.env`):

```
OAUTH_URL_YTB=https://accounts.google.com/o/oauth2/v2/auth?client_id=<CLIENT_ID>&redirect_uri=http://localhost:8000/auth/youtube/callback&response_type=code&scope=https://www.googleapis.com/auth/youtube.upload%20https://www.googleapis.com/auth/youtube&access_type=offline&prompt=consent
```

The client secret is read from `client_secret_*.json` at the repo root (downloaded from the Google Cloud Console), or from the file in `GOOGLE_CLIENT_SECRET_FILE`.

Adding a provider: declare it in `src/tui/core/providers.py` (id, label, `.env` variable, scopes, default redirect URI). Its token exchange still has to be written: the current one is Google-specific.

> ⚠️ While the Google app is in **Testing** mode, refresh tokens expire after 7 days. Switch it to **In production** to keep them.
