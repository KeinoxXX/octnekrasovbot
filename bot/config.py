import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    bot_token: str
    webapp_url: str
    deck_url: str
    db_path: Path

    @property
    def has_https_webapp(self) -> bool:
        return self.webapp_url.startswith("https://") and "username.github.io" not in self.webapp_url

    @property
    def has_https_deck(self) -> bool:
        return self.deck_url.startswith("https://") and "username.github.io" not in self.deck_url


def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    webapp_url = os.getenv("WEBAPP_URL", "").strip()
    deck_url = os.getenv("DECK_URL", "").strip()
    db_path = ROOT_DIR / "polytrack.db"
    return Settings(
        bot_token=token,
        webapp_url=webapp_url,
        deck_url=deck_url,
        db_path=db_path,
    )
