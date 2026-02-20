"""Local JSON store for short name -> URL mappings."""

import json
from pathlib import Path


def _config_path() -> Path:
    return Path.home() / ".config" / "golinks" / "links.json"


def _ensure_config_dir() -> Path:
    p = _config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def load() -> dict[str, str]:
    path = _config_path()
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def save(links: dict[str, str]) -> None:
    path = _ensure_config_dir()
    path.write_text(json.dumps(links, indent=2))


def get(name: str) -> str | None:
    return load().get(name)


def set_link(name: str, url: str) -> None:
    links = load()
    links[name] = url
    save(links)


def list_links() -> dict[str, str]:
    return load()


def delete_link(name: str) -> bool:
    links = load()
    if name not in links:
        return False
    del links[name]
    save(links)
    return True
