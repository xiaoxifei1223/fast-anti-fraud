import os
from pathlib import Path

from dotenv import load_dotenv

_ENV_LOADED = False


def load_env() -> None:
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    env_path = Path(__file__).parent.parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=True)
    _ENV_LOADED = True


def get(key: str, default: str | None = None) -> str | None:
    load_env()
    return os.environ.get(key, default)


def get_required(key: str) -> str:
    value = get(key)
    if value is None:
        raise ValueError(f"Missing required environment variable: {key}")
    return value
