from __future__ import annotations

import datetime
from pathlib import Path
from typing import Iterable
from xml.etree.ElementTree import Element, SubElement, ElementTree

from sqlalchemy.orm import Session

from .services import ServiceService, MetroService, DistrictService, GirlService
from .schemas import GirlShort


LANG_CODES: list[str] = ["ua", "ru", "en"]


def _normalize_base_url(base_url: str) -> str:
    return base_url.rstrip("/")


def _join_url(base: str, *parts: str) -> str:
    base = _normalize_base_url(base)
    path = "/".join(p.strip("/") for p in parts if p is not None and p != "")
    return f"{base}/{path}"


def _now_iso() -> str:
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def _write_urlset(urls: Iterable[str], target: Path) -> None:
    urlset = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    lastmod_val = _now_iso()
    for u in urls:
        url_el = SubElement(urlset, "url")
        loc_el = SubElement(url_el, "loc")
        loc_el.text = u
        last_el = SubElement(url_el, "lastmod")
        last_el.text = lastmod_val

    tree = ElementTree(urlset)
    target.parent.mkdir(parents=True, exist_ok=True)
    tree.write(target, encoding="utf-8", xml_declaration=True)


def _write_sitemap_index(file_urls: Iterable[str], target: Path) -> None:
    idx = Element("sitemapindex", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    lastmod_val = _now_iso()
    for u in file_urls:
        sm_el = SubElement(idx, "sitemap")
        loc_el = SubElement(sm_el, "loc")
        loc_el.text = u
        last_el = SubElement(sm_el, "lastmod")
        last_el.text = lastmod_val

    tree = ElementTree(idx)
    target.parent.mkdir(parents=True, exist_ok=True)
    tree.write(target, encoding="utf-8", xml_declaration=True)


def generate_sitemaps(db: Session, base_url: str, out_dir: Path) -> None:
    """Generate per-language sitemaps and a root sitemap index.

    Outputs:
    - out_dir/sitemap_ua.xml
    - out_dir/sitemap_ru.xml
    - out_dir/sitemap_en.xml
    - out_dir/sitemap.xml (index)
    """
    base_url = _normalize_base_url(base_url)

    service_service = ServiceService(db)
    metro_service = MetroService(db)
    district_service = DistrictService(db)
    girl_service = GirlService(db)

    services = service_service.get_services()
    metros = metro_service.get_metros()
    districts = district_service.get_districts()
    girls = girl_service.get_girls(skip=0, limit=100000)

    lang_sitemaps: list[tuple[str, Path]] = []  # (lang_code, file_path)

    for lang in LANG_CODES:
        urls: list[str] = []
        # Services
        for s in services:
            urls.append(_join_url(base_url, lang, "services", s.slug))
        # Metros (singular path)
        for m in metros:
            urls.append(_join_url(base_url, lang, "metro", m.slug))
        # Districts
        for d in districts:
            urls.append(_join_url(base_url, lang, "districts", d.slug))
        # Girls (slug-id)
        for g in girls:
            gs = GirlShort.model_validate(g, from_attributes=True)
            urls.append(_join_url(base_url, lang, "girls", f"{gs.slug}-{g.id}"))

        filepath = out_dir / f"sitemap_{lang}.xml"
        _write_urlset(urls, filepath)
        lang_sitemaps.append((lang, filepath))

    # Index file refers to the root-level sitemap paths (not filesystem paths)
    index_urls = [
        _join_url(base_url, f"sitemap_{lang}.xml") for lang, _ in lang_sitemaps
    ]
    _write_sitemap_index(index_urls, out_dir / "sitemap.xml")
