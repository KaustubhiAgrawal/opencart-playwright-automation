"""Central settings. Values come from config/config.json; environment variables override them."""
import json
import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    base_url: str
    password: str
    block_images: bool
    action_timeout_ms: int
    step_timeout_ms: int


def load_settings() -> Settings:
    with open(ROOT / "config" / "config.json", encoding="utf-8") as f:
        data = json.load(f)
    return Settings(
        base_url=os.getenv("BASE_URL", data["base_url"]).rstrip("/"),
        password=os.getenv("TEST_PASSWORD", data["password"]),
        block_images=str(os.getenv("BLOCK_IMAGES", data["block_images"])).lower() == "true",
        action_timeout_ms=int(data["action_timeout_ms"]),
        step_timeout_ms=int(data["step_timeout_ms"]),
    )


settings = load_settings()
