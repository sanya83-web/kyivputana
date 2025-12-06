import datetime
import logging
from pathlib import Path

from application import models
from application.database import SessionLocal
from application.models import BodyType, BreastType, HairColor, Photo, Price, Branch
from application.schemas import ServiceCreate, GirlCreate, MetroCreate, DistrictCreate
from sqlalchemy import text
import re
from application.services import ServiceService, GirlService, MetroService, DistrictService
from application.config import settings
import os
import shutil
from application.sitemap import generate_sitemaps, LANG_CODES

logger = logging.getLogger(__name__)


class Initializer:
    def __init__(self):
        self.db = SessionLocal()
        self.files = self.find_json_files()

    @staticmethod
    def _slugify(value: str) -> str:
        s = value.lower().replace('/', ' ')
        s = re.sub(r"[^a-z0-9]+", '-', s)
        return s.strip('-')

    def _ensure_services_slug_column(self):
        try:
            cols = self.db.execute(text("PRAGMA table_info(services)")).fetchall()
            col_names = [row[1] for row in cols]
            if 'slug' not in col_names:
                self.db.execute(text("ALTER TABLE services ADD COLUMN slug VARCHAR(64)"))
                self.db.commit()
        except Exception as e:
            logger.error(f"Failed to ensure slug column on services: {e}")

        try:
            rows = self.db.execute(text("SELECT id, name_en, slug FROM services")).fetchall()
            for row in rows:
                _id, name_en, slug = row
                if slug is None or slug == '':
                    new_slug = self._slugify(name_en or '')
                    if new_slug:
                        self.db.execute(text("UPDATE services SET slug=:slug WHERE id=:id"), {"slug": new_slug, "id": _id})
            self.db.commit()
        except Exception as e:
            logger.error(f"Failed to backfill slug values for services: {e}")

    @staticmethod
    def find_json_files() -> dict[str, Path]:
        directory = Path(__file__).parent.parent / "resources" / "init_data"
        json_files = list(directory.glob("*.json"))
        files = {}
        for file in json_files:
            files[file.name.split(".")[0]] = file
        return files

    @staticmethod
    def json_to_dict(file_path: Path) -> dict:
        import json
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def dict_to_service(data: dict) -> ServiceCreate:
        return ServiceCreate(
            slug=data.get("slug") or Initializer._slugify(data.get("name_en", "")),
            order=data.get("order"),
            name_ua=data.get("name_ua"),
            name_ru=data.get("name_ru"),
            name_en=data.get("name_en"),
            text_ua=data.get("text_ua"),
            text_ru=data.get("text_ru"),
            text_en=data.get("text_en"),
            meta_title_ua=data.get("meta_title_ua"),
            meta_title_ru=data.get("meta_title_ru"),
            meta_title_en=data.get("meta_title_en"),
            meta_description_ua=data.get("meta_description_ua"),
            meta_description_ru=data.get("meta_description_ru"),
            meta_description_en=data.get("meta_description_en"),
            h1_ua=data.get("h1_ua"),
            h1_ru=data.get("h1_ru"),
            h1_en=data.get("h1_en")
        )

    @staticmethod
    def dict_to_metro(data: dict) -> MetroCreate:
        return MetroCreate(
            slug=data.get("slug") or Initializer._slugify(data.get("name_en", "")),
            order=data.get("order", 0),
            name_ua=data.get("name_ua"),
            name_ru=data.get("name_ru"),
            name_en=data.get("name_en"),
            branch=Branch(data.get("branch")),
            text_ua=data.get("text_ua"),
            text_ru=data.get("text_ru"),
            text_en=data.get("text_en"),
            meta_title_ua=data.get("meta_title_ua"),
            meta_title_ru=data.get("meta_title_ru"),
            meta_title_en=data.get("meta_title_en"),
            meta_description_ua=data.get("meta_description_ua"),
            meta_description_ru=data.get("meta_description_ru"),
            meta_description_en=data.get("meta_description_en"),
            h1_ua=data.get("h1_ua"),
            h1_ru=data.get("h1_ru"),
            h1_en=data.get("h1_en")
        )

    @staticmethod
    def dict_to_district(data: dict) -> DistrictCreate:
        return DistrictCreate(
            slug=data.get("slug") or Initializer._slugify(data.get("name_en", "")),
            order=data.get("order", 0),
            name_ua=data.get("name_ua"),
            name_ru=data.get("name_ru"),
            name_en=data.get("name_en"),
            text_ua=data.get("text_ua"),
            text_ru=data.get("text_ru"),
            text_en=data.get("text_en"),
            meta_title_ua=data.get("meta_title_ua"),
            meta_title_ru=data.get("meta_title_ru"),
            meta_title_en=data.get("meta_title_en"),
            meta_description_ua=data.get("meta_description_ua"),
            meta_description_ru=data.get("meta_description_ru"),
            meta_description_en=data.get("meta_description_en"),
            h1_ua=data.get("h1_ua"),
            h1_ru=data.get("h1_ru"),
            h1_en=data.get("h1_en")
        )

    def init_service(self):
        service_service = ServiceService(self.db)

        if not service_service.get_services():
            if self.files.get("services"):
                services_data = self.json_to_dict(self.files["services"])
                for service in services_data:
                    new_service = self.dict_to_service(service)
                    service_service.create_service(new_service)
                    logger.info(f"Service '{new_service.name_en}' initialized.")
        else:
            logger.info("Services already initialized, skipping.")

    def init_metro(self):
        metro_service = MetroService(self.db)

        if not metro_service.get_metros():
            if self.files.get("metro"):
                metros_data = self.json_to_dict(self.files["metro"])
                for metro in metros_data:
                    new_metro = self.dict_to_metro(metro)
                    metro_service.create_metro(new_metro)
                    logger.info(f"Metro '{new_metro.name_en}' initialized.")
        else:
            logger.info("Metros already initialized, skipping.")

    def init_districts(self):
        district_service = DistrictService(self.db)

        if not district_service.get_districts():
            if self.files.get("districts"):
                districts_data = self.json_to_dict(self.files["districts"])
                for district in districts_data:
                    new_district = self.dict_to_district(district)
                    district_service.create_district(new_district)
                    logger.info(f"District '{new_district.name_en}' initialized.")
        else:
            logger.info("Districts already initialized, skipping.")

    @staticmethod
    def dict_to_girl_create(data: dict) -> GirlCreate:
        return GirlCreate(
            name=data.get("name"),
            birth_date=datetime.date.fromisoformat(data.get("birth_date")),
            phone=data.get("phone"),
            telegram=data.get("telegram"),
            whatsapp=data.get("whatsapp"),
            height=data.get("height"),
            weight=data.get("weight"),
            breast_size=data.get("breast_size"),
            hair_color=HairColor(data.get("hair_color")),
            ethnicity= data.get("ethnicity"),
            body_type=BodyType(data.get("body_type")),
            breast_type=BreastType(data.get("breast_type")),
            has_tattoo=data.get("has_tattoo"),
            has_piercing=data.get("has_piercing"),
            is_verified=data.get("is_verified"),
            description_ua=data.get("description_ua"),
            description_ru=data.get("description_ru"),
            description_en=data.get("description_en")
        )

    @staticmethod
    def dict_to_photos(data: dict, girl_id: int) -> list[Photo]:
        photos = []
        for photo in data.get("photos", []):
            photos.append(Photo(
                file_url=photo.get("file_url"),
                order=photo.get("order"),
                girl_id=girl_id
            ))
        return photos

    @staticmethod
    def dict_to_prices(data: dict, girl_id: int) -> list[Price]:
        prices = []
        for price in data.get("prices", []):
            prices.append(Price(
                hours=price.get("hours"),
                current_cost=price.get("current_cost"),
                old_cost=price.get("old_cost"),
                girl_id=girl_id
            ))
        return prices

    @staticmethod
    def dict_to_girl_services(data: dict) -> list[models.GirlService]:
        girl_services = []
        for girl_service_data in data.get("services", []):
            girl_services.append(models.GirlService(
                service_id=girl_service_data.get("service_id"),
                additional_cost=girl_service_data.get("additional_cost")
            ))

        return girl_services

    @staticmethod
    def dict_to_girl_metros(data: dict) -> list[models.GirlMetro]:
        girl_metros = []
        for item in data.get("metros", []):
            metro_id = item.get("metro_id") if isinstance(item, dict) else item
            if metro_id is not None:
                girl_metros.append(models.GirlMetro(metro_id=metro_id))
        return girl_metros

    @staticmethod
    def dict_to_girl_districts(data: dict) -> list[models.GirlDistrict]:
        girl_districts = []
        for item in data.get("districts", []):
            district_id = item.get("district_id") if isinstance(item, dict) else item
            if district_id is not None:
                girl_districts.append(models.GirlDistrict(district_id=district_id))
        return girl_districts


    def init_girls(self):
        girl_service = GirlService(self.db)

        if not girl_service.get_girls(limit=1):
            if self.files.get("girls"):
                girls_data = self.json_to_dict(self.files["girls"])
                for girl_data in girls_data:
                    new_girl = girl_service.create_girl(self.dict_to_girl_create(girl_data))
                    new_photos = self.dict_to_photos(girl_data, new_girl.id)
                    new_prices = self.dict_to_prices(girl_data, new_girl.id)
                    new_services = self.dict_to_girl_services(girl_data)
                    new_metros = self.dict_to_girl_metros(girl_data)
                    new_districts = self.dict_to_girl_districts(girl_data)
                    new_girl.photos.extend(new_photos)
                    new_girl.prices.extend(new_prices)
                    new_girl.services.extend(new_services)
                    new_girl.metros.extend(new_metros)
                    new_girl.districts.extend(new_districts)
                    self.db.add(new_girl)
                    self.db.commit()

    def init_all(self):
        # Ensure schema compatibility for existing databases (add slug and backfill)
        self._ensure_services_slug_column()
        if self.files.get("services"):
            self.init_service()
        if self.files.get("metro"):
            self.init_metro()
        if self.files.get("districts"):
            self.init_districts()
        if self.files.get("girls"):
            self.init_girls()
        # Generate sitemaps (index + per language) into resources/
        try:
            resources_dir = Path(__file__).parent.parent / "resources"
            generate_sitemaps(self.db, settings.SITE_BASE_URL, resources_dir)
            logger.info("Sitemaps generated successfully.")

            # Move generated sitemaps to frontend static directory
            project_root = Path(__file__).parent.parent
            frontend_static = project_root.parent / "girls-frontend" / "static"
            #frontend_static.mkdir(parents=True, exist_ok=True)

            filenames = ["sitemap.xml"] + [f"sitemap_{lang}.xml" for lang in LANG_CODES]
            for fname in filenames:
                src = resources_dir / fname
                dst = frontend_static / fname
                try:
                    if dst.exists():
                        dst.unlink()
                    shutil.copy2(src, dst)
                    os.remove(src)
                    logger.info(f"Moved {src} -> {dst}")
                except Exception as move_err:
                    logger.error(f"Failed to move {src} to {dst}: {move_err}")
        except Exception as e:
            logger.error(f"Sitemap generation failed: {e}")

    def __del__(self):
        self.db.close()
        logger.info("Database session closed.")
