from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Static


class SocialEliteApp(App):
    """Minimal base TUI."""

    TITLE = "Social Elite"
    CSS = """
    Screen {
        align: center middle;
    }
    #hello {
        width: auto;
        padding: 1 4;
        border: round $accent;
    }
    """
    BINDINGS = [("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("Hello 👋", id="hello")
        yield Footer()


def run() -> None:
    SocialEliteApp().run()


if __name__ == "__main__":
    run()
