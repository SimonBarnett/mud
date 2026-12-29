"""Warrior trainer routes from the selected trainer to the smithy, vault, and bank.

The Reset screen and reset.py read the same table. Changing the trainer
changes the routes.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRAINERS_PATH = ROOT / "reset-trainers.json"
CHOICE_PATH = ROOT / "reset-trainer.json"
DEFAULT_TRAINER = "palace-guard"


def load_trainers() -> list[dict]:
    try:
        data = json.loads(TRAINERS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    trainers = data.get("trainers") if isinstance(data, dict) else None
    if not isinstance(trainers, list):
        return []
    return [item for item in trainers if isinstance(item, dict)]


def selected_id() -> str:
    try:
        data = json.loads(CHOICE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return DEFAULT_TRAINER
    if isinstance(data, dict) and data.get("trainer"):
        return str(data["trainer"])
    return DEFAULT_TRAINER


def trainer_routes(trainer_id: str | None = None) -> dict:
    wanted = trainer_id or selected_id()
    trainers = load_trainers()
    for item in trainers:
        if item.get("id") == wanted:
            return item
    for item in trainers:
        if item.get("id") == DEFAULT_TRAINER:
            return item
    return trainers[0] if trainers else {}


def city_key() -> str:
    return str(trainer_routes().get("city") or "Ankh-Morpork")


def city_routes(city: str | None = None) -> dict:
    """Selected trainer routes. The city argument is ignored."""
    return trainer_routes()


def leg(service: str, direction: str, city: str | None = None) -> list[str]:
    block = trainer_routes().get(service) or {}
    steps = block.get(direction) or []
    return [str(step) for step in steps]


def route_text(trainer_id: str | None = None) -> str:
    info = trainer_routes(trainer_id)
    if not info:
        return "No reset routes recorded."
    lines = [
        str(info.get("city") or ""),
        "Trainer: " + str(info.get("label") or info.get("trainer") or "Trainer"),
        "",
    ]
    for service, title in (("smithy", "Forge"), ("bank", "Bank"), ("vault", "Vault")):
        block = info.get(service) or {}
        name = str(block.get("name") or title)
        steps = block.get("to") or []
        lines.append(f"{name} [{len(steps)}]")
    return "\n".join(lines).rstrip() + "\n"


if __name__ == "__main__":
    print(route_text(), end="")
