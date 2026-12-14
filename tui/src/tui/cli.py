from dotenv import load_dotenv
load_dotenv()

import os
import webbrowser
from collections.abc import Iterator
from contextlib import contextmanager

import questionary
import typer

from tui.core.accounts import list_accounts
from tui.core.agents import start_agent
from tui.core.context import (
    NoAccountSelected,
    UnknownAccount,
    clear_current_account,
    get_current_account,
    resolve_account,
    set_current_account,
)

app = typer.Typer(help="Social Elite : TUI + CLI.", no_args_is_help=False)
agent_app = typer.Typer(help="Manage agents.")
app.add_typer(agent_app, name="agents")
accounts_app = typer.Typer(help="Manage Social Elite accounts.")
app.add_typer(accounts_app, name="accounts")
connections_app = typer.Typer(help="Manage the platforms connected to an account.")
app.add_typer(connections_app, name="connections")

ACCOUNT_OPTION_HELP = "Account to use (default: current account)."

@app.callback(invoke_without_command=True)
def default(ctx: typer.Context) -> None:
    """Without a subcommand: launch the TUI."""
    if ctx.invoked_subcommand is None:
        from tui.main import run

        run()


@app.command()
def tui() -> None:
    """Launch the TUI."""
    from tui.main import run

    run()


@app.command()
def api(
    host: str = typer.Option("127.0.0.1", help="Bind address."),
    port: int = typer.Option(8000, help="Port."),
    reload: bool = typer.Option(False, "--reload", help="Auto-reload on code changes (dev)."),
) -> None:
    """Launch the FastAPI server."""
    import uvicorn

    uvicorn.run("tui.api.app:app", host=host, port=port, reload=reload)


@agent_app.command("new")
def new_agent(
    account: str | None = typer.Option(
        None, "--account", "-a", help="Account to use (default: current account)."
    ),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation."),
) -> None:
    """Start a new agent."""
    if not yes and not questionary.confirm("Start a new agent?", default=True).ask():
        raise typer.Exit()

    accounts = list_accounts()
    if not accounts:
        typer.secho(
            "No account yet. Create one with: social-elite accounts new", fg=typer.colors.YELLOW, err=True
        )
        raise typer.Exit(1)

    try:
        account, source = resolve_account(account)
        typer.echo(f"Using {account} ({source})")
    except UnknownAccount as e:
        typer.secho(f"Unknown account: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)
    except NoAccountSelected:
        account = questionary.select("Choose an account:", choices=accounts).ask()
        if account is None:  # Ctrl+C
            raise typer.Exit(1)

    agent = start_agent(account)
    typer.secho(f"✔ Agent started on {agent.account}", fg=typer.colors.GREEN)


@agent_app.command("list")
def list_agents() -> None:

    for i in range(0,10):
        typer.secho(f"Agent {i+1}", fg=typer.colors.GREEN)


@contextmanager
def _temporary_api_server(callback_url: str) -> Iterator[None]:
    """Run the FastAPI app in a background thread, on the OAuth callback URL's host/port."""
    import threading
    import time
    from urllib.parse import urlparse

    import uvicorn

    parsed = urlparse(callback_url)
    host = "127.0.0.1" if parsed.hostname == "localhost" else parsed.hostname
    port = parsed.port or 80

    server = uvicorn.Server(
        uvicorn.Config("tui.api.app:app", host=host, port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        if not thread.is_alive():
            typer.secho(
                f"Cannot start the callback server on {host}:{port} "
                "(port in use? stop `social-elite api` first).",
                fg=typer.colors.RED,
                err=True,
            )
            raise typer.Exit(1)
        time.sleep(0.05)
    try:
        yield
    finally:
        server.should_exit = True
        thread.join(timeout=5)


def _fail(message: str) -> typer.Exit:
    typer.secho(message, fg=typer.colors.RED, err=True)
    return typer.Exit(1)


def _require_account(account: str | None) -> str:
    """Account for a command (option > env > current), or exit with a helpful message."""
    try:
        email, _ = resolve_account(account)
    except NoAccountSelected:
        raise _fail("No account selected. Pick one with: social-elite accounts use <email>")
    except (UnknownAccount, ValueError) as e:
        raise _fail(f"Unknown account: {e}")
    return email


@accounts_app.command("new")
def new_account(
    email: str | None = typer.Argument(None, help="Account email (prompted if omitted)."),
) -> None:
    """Create a Social Elite account. Connect platforms to it afterwards with `connect`."""
    from tui.core.accounts import AccountAlreadyExists, create_account, is_valid_email

    if email is None:
        email = questionary.text(
            "Account email:",
            validate=lambda v: is_valid_email(v) or "Invalid email",
        ).ask()
        if email is None:  # Ctrl+C
            raise typer.Exit(1)

    try:
        account = create_account(email)
    except ValueError as e:
        raise _fail(str(e))
    except AccountAlreadyExists:
        raise _fail(f"Account {email.strip().lower()} already exists.")

    typer.secho(f"✔ Account created: {account.email}", fg=typer.colors.GREEN)
    if get_current_account() is None:
        set_current_account(account.email)
        typer.echo(f"Now using {account.email} (change with: social-elite accounts use <email>)")
    typer.echo("Next: connect a platform with: social-elite connect")


@app.command()
def connect(
    provider: str | None = typer.Argument(None, help="Platform to connect (prompted if omitted)."),
    account: str | None = typer.Option(None, "--account", "-a", help=ACCOUNT_OPTION_HELP),
    timeout: int = typer.Option(300, help="Seconds to wait for the consent."),
) -> None:
    """Connect a platform (YouTube...) to the account: OAuth consent in the browser."""
    from tui.core.connections import save_connection
    from tui.core.oauth import OAuthError, redirect_uri, start_flow
    from tui.core.providers import PROVIDERS, get_provider

    email = _require_account(account)

    if provider is None:
        provider = questionary.select(
            "Choose a platform:",
            choices=[questionary.Choice(p.label, value=p.id.value) for p in PROVIDERS.values()],
        ).ask()
        if provider is None:  # Ctrl+C
            raise typer.Exit(1)
    try:
        info = get_provider(provider)
    except ValueError as e:
        raise _fail(str(e))

    try:
        url, future = start_flow(info)
    except OAuthError as e:
        raise _fail(str(e))

    typer.echo(f"Connecting {info.label} to {email}")
    # The callback route lives in the FastAPI app: run it just for the duration of the flow.
    with _temporary_api_server(redirect_uri(info)):
        typer.echo(f"Opening the browser for {info.label} consent...")
        typer.echo(f"If it doesn't open, go to:\n{url}\n")
        webbrowser.open(url)
        try:
            tokens = future.result(timeout=timeout)
        except TimeoutError:
            raise _fail(f"No answer after {timeout}s, aborting.")
        except OAuthError as e:
            raise _fail(str(e))

    if tokens.refresh_token is None:
        raise _fail(
            f"{info.label} did not return a refresh token: nothing saved. "
            "Revoke the app access at https://myaccount.google.com/permissions and retry."
        )

    connection, created = save_connection(email, info.id.value, tokens)
    action = "connected" if created else "reconnected (token refreshed)"
    typer.secho(f"✔ {info.label} {action}: {connection.display_name}", fg=typer.colors.GREEN)
    typer.echo(f"refresh_token : {_mask(tokens.refresh_token)} (stored encrypted)")


@app.command()
def disconnect(
    provider: str | None = typer.Argument(None, help="Only show connections of this platform."),
    account: str | None = typer.Option(None, "--account", "-a", help=ACCOUNT_OPTION_HELP),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation."),
) -> None:
    """Disconnect a platform from the account (deletes its token)."""
    from tui.core.connections import list_connections, remove_connection
    from tui.core.providers import get_provider

    email = _require_account(account)
    if provider is not None:
        try:
            provider = get_provider(provider).id.value
        except ValueError as e:
            raise _fail(str(e))

    connections = list_connections(email, provider)
    if not connections:
        raise _fail(f"No {provider or 'platform'} connected to {email}.")

    if len(connections) == 1:
        target = connections[0]
    else:
        target = questionary.select(
            "Choose the connection to remove:",
            choices=[questionary.Choice(f"{c.provider} - {c.display_name}", value=c) for c in connections],
        ).ask()
        if target is None:  # Ctrl+C
            raise typer.Exit(1)

    label = f"{target.provider} ({target.display_name})"
    if not yes and not questionary.confirm(f"Disconnect {label} from {email}?", default=False).ask():
        raise typer.Exit()

    remove_connection(email, target.id)
    typer.secho(f"✔ Disconnected {label}", fg=typer.colors.GREEN)


@connections_app.command("list")
def list_connections_cmd(
    account: str | None = typer.Option(None, "--account", "-a", help=ACCOUNT_OPTION_HELP),
) -> None:
    """List the platforms connected to the account."""
    from tui.core.connections import list_connections

    email = _require_account(account)
    connections = list_connections(email)
    typer.echo(f"Connections of {email}:")
    if not connections:
        typer.echo("  (none) Connect one with: social-elite connect")
        return
    for c in connections:
        status = typer.style("✔", fg=typer.colors.GREEN) if c.status == "active" else typer.style("✖", fg=typer.colors.RED)
        typer.echo(f"  {status} {c.provider:<10} {c.display_name or ''}  (since {c.connected_at:%Y-%m-%d})")


def _mask(secret: str) -> str:
    return f"{secret[:6]}…{secret[-4:]}" if len(secret) > 12 else "***"


@accounts_app.command("list")
def list_accounts_cmd() -> None:
    """List accounts (* = current account) and their connected platforms."""
    from tui.core.connections import list_connections

    accounts = list_accounts()
    if not accounts:
        typer.echo("No accounts. Create one with: social-elite accounts new")
        return
    current = get_current_account()
    for name in accounts:
        providers = sorted({c.provider for c in list_connections(name)})
        suffix = f"  [{', '.join(providers)}]" if providers else "  [no platform connected]"
        if name == current:
            typer.secho(f"* {name}{suffix}", fg=typer.colors.GREEN, bold=True)
        else:
            typer.echo(f"  {name}{suffix}")


@accounts_app.command("use")
def use_account(
    email: str | None = typer.Argument(None, help="Account to use (prompted if omitted)."),
) -> None:
    """Set the current account, used by default by the other commands."""
    if email is None:
        accounts = list_accounts()
        if not accounts:
            typer.secho("No accounts. Create one with: social-elite accounts new", fg=typer.colors.YELLOW, err=True)
            raise typer.Exit(1)
        current = get_current_account()
        email = questionary.select(
            "Choose the account to use:",
            choices=accounts,
            default=current if current in accounts else None,
        ).ask()
        if email is None:  # Ctrl+C
            raise typer.Exit(1)

    try:
        email = set_current_account(email)
    except (ValueError, UnknownAccount) as e:
        typer.secho(f"Unknown account: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)
    typer.secho(f"✔ Now using {email}", fg=typer.colors.GREEN)


@accounts_app.command("current")
def current_account() -> None:
    """Show the account the commands will use, and why."""
    try:
        email, source = resolve_account()
    except NoAccountSelected:
        typer.echo("No account selected. Pick one with: social-elite accounts use <email>")
        raise typer.Exit(1)
    except UnknownAccount as e:
        typer.secho(
            f"Selected account {e} no longer exists. Pick another one with: social-elite accounts use",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(1)
    typer.echo(f"{email} ({source})")


@accounts_app.command("unuse")
def unuse_account() -> None:
    """Clear the current account."""
    clear_current_account()
    typer.echo("No current account anymore.")
