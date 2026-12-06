"""Environment-driven configuration. Nothing sensitive is hardcoded."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env for local runs. In Docker/Coolify the vars come from the environment
# and load_dotenv simply finds nothing.
load_dotenv(BASE_DIR / ".env")


def _parse_bool(raw: str) -> bool:
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _parse_admin_ids(raw: str) -> tuple[int, ...]:
    ids: list[int] = []
    for chunk in raw.replace(";", ",").split(","):
        chunk = chunk.strip()
        if chunk.isdigit():
            ids.append(int(chunk))
    return tuple(ids)


def _resolve_path(raw: str, default: Path) -> Path:
    path = Path(raw).expanduser() if raw else default
    if not path.is_absolute():
        path = BASE_DIR / path
    return path


def _resolve_banner(assets_dir: Path) -> Path:
    for name in ("banner.jpg", "banner.jpeg", "banner.png", "banner.webp"):
        candidate = assets_dir / name
        if candidate.exists():
            return candidate
    return assets_dir / "banner.png"


@dataclass(frozen=True)
class Settings:
    bot_token: str
    stake_url: str
    admin_ids: tuple[int, ...]
    admin_reset_only: bool
    db_path: Path
    banner_path: Path
    gift_path: Path
    processing_delay: float

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("BOT_TOKEN", "").strip()
        if not token:
            raise SystemExit(
                "BOT_TOKEN is not set.\n"
                "Get one from @BotFather and put it in .env (see .env.example)."
            )
        if ":" not in token:
            raise SystemExit(
                "BOT_TOKEN does not look like a Telegram bot token "
                "(expected something like 123456789:AA...)."
            )

        stake_url = os.getenv("STAKE_URL", "https://stake.com").strip() or "https://stake.com"
        if not stake_url.startswith(("http://", "https://")):
            raise SystemExit("STAKE_URL must start with http:// or https://")

        raw_delay = os.getenv("PROCESSING_DELAY", "2.5").strip() or "2.5"
        try:
            processing_delay = float(raw_delay)
        except ValueError:
            raise SystemExit("PROCESSING_DELAY must be a number of seconds, e.g. 1.5")
        processing_delay = max(0.0, processing_delay)

        return cls(
            bot_token=token,
            stake_url=stake_url,
            admin_ids=_parse_admin_ids(os.getenv("ADMIN_IDS", "")),
            admin_reset_only=_parse_bool(
                os.getenv("ADMIN_RESET_ONLY") or os.getenv("admin_reset_only") or ""
            ),
            db_path=_resolve_path(os.getenv("DB_PATH", ""), BASE_DIR / "data" / "bot.db"),
            banner_path=_resolve_banner(BASE_DIR / "assets"),
            gift_path=BASE_DIR / "assets" / "gift.png",
            processing_delay=processing_delay,
        )
