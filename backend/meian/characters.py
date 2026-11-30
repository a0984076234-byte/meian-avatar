import json
from pathlib import Path


CHARACTER_DIR = Path(__file__).resolve().parents[1] / "characters"


def load_characters():
    characters = {}
    for file in sorted(CHARACTER_DIR.glob("*/character.json")):
        profile = json.loads(file.read_text(encoding="utf-8"))
        profile["persona"] = file.with_name("persona.md").read_text(encoding="utf-8").strip()
        profile["sources"] = json.loads(file.with_name("sources.json").read_text(encoding="utf-8"))
        characters[file.parent.name] = profile
    return characters


CHARACTERS = load_characters()
DEFAULT_CHARACTER = "xie-yuanding"


def public_model(character):
    return {
        "name": character["name"],
        "model_url": character["model_url"],
        "preview_url": character.get("preview_url", ""),
        "status": "ready",
        "description": character["description"],
    }
