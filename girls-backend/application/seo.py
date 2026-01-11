from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Dict

import yaml

from .models import Lang


BASE_SEO_DIR = Path(__file__).parent.parent / "resources" / "init_data" / "seo"


def get_lang_key(lang: Lang) -> str:
    if lang == Lang.UK:
        return "ua"
    if lang == Lang.RU:
        return "ru"
    if lang == Lang.EN:
        return "en"
    return "ua"


@lru_cache(maxsize=512)
def load_seo(kind: str, slug: str) -> Dict[str, Any]:
    """Load SEO YAML for given kind and slug. Returns empty dict if missing/invalid."""
    try:
        path = BASE_SEO_DIR / kind / f"{slug}.yaml"
        if not path.exists():
            return {}
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
            if not isinstance(data, dict):
                return {}
            return data
    except Exception:
        return {}


def load_seo_list(kind: str) -> list[str]:
    """Return all YAML file names (without extension) in BASE_SEO_DIR / kind folder."""
    try:
        kind_dir = BASE_SEO_DIR / kind
        if not kind_dir.exists():
            return []
        return [f.stem for f in kind_dir.glob("*.yaml")]
    except Exception:
        return []


def _empty_or_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def resolve_seo(lang_key: str, translations: Dict[str, Any], default_name: str) -> Dict[str, str]:
    """Resolve SEO fields for a given language with defaults.

    Defaults:
    - h1 = default_name
    - meta_title = default_name
    - text = ""
    - meta_description = ""
    """
    lang_block = translations.get(lang_key, {}) or {}

    def pick(key: str, fallback_default_name: bool = False) -> str:
        v = lang_block.get(key)
        if _empty_or_missing(v):
            return default_name if fallback_default_name else ""
        return str(v)

    return {
        "h1": pick("h1", fallback_default_name=True),
        "meta_title": pick("meta_title", fallback_default_name=False),
        "meta_description": pick("meta_description", fallback_default_name=False),
        "text": pick("text", fallback_default_name=False),
        "name": pick("name", fallback_default_name=True),
        "name_one": pick("name_one", fallback_default_name=False),
    }

