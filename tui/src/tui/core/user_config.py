"""Per-user CLI state (current account...), persisted in the OS user config dir.

Windows: %LOCALAPPDATA%\\social-elite\\config.json
Linux:   ~/.config/social-elite/config.json
macOS:   ~/Library/Application Support/social-elite/config.json

Override the folder with SOCIAL_ELITE_CONFIG_DIR (handy for tests).
"""

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

from platformdirs import user_config_dir

APP_NAME = "social-elite"


def config_path() -> Path:
    folder = os.environ.get("SOCIAL_ELITE_CONFIG_DIR") or user_config_dir(APP_NAME, appauthor=False)
    return Path(folder) / "config.json"


@dataclass
class UserConfig:
    current_account: str | None = None

    @classmethod
    def load(cls) -> "UserConfig":
        path = config_path()
        if not path.exists():
            return cls()
        data = json.loads(path.read_text(encoding="utf-8"))
        known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**known)

    def save(self) -> None:
        path = config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        # Write to a temp file then rename: never leaves a half-written config.
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        tmp.replace(path)
