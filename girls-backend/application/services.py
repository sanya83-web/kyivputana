from datetime import date, timedelta
from enum import Enum
from typing import Optional

from sqlalchemy.orm import Session

from application import models, schemas
from application.models import Girl
from application.schemas import calculate_age


class SortBy(str, Enum):
    DEFAULT = "default"
    PRICE_UP = "price_up"
    PRICE_DOWN = "price_down"
    AGE_UP = "age_up"
    AGE_DOWN = "age_down"
    WEIGHT_UP = "weight_up"
    WEIGHT_DOWN = "weight_down"
    BUST_UP = "bust_up"
    BUST_DOWN = "bust_down"


class GirlService:
    def __init__(self, db: Session):
        self.db = db

    def get_girls(
        self,
        skip: int = 0,
        limit: int = 100,
        age_min: Optional[int] = None,
        age_max: Optional[int] = None,
        height_min: Optional[int] = None,
        height_max: Optional[int] = None,
        weight_min: Optional[int] = None,
        weight_max: Optional[int] = None,
        breast_min: Optional[float] = None,
        breast_max: Optional[float] = None,
        price_min: Optional[int] = None,
        price_max: Optional[int] = None,
        service_ids: Optional[list[int]] = None,
        metro_ids: Optional[list[int]] = None,
        district_ids: Optional[list[int]] = None,
        categories: Optional[list[str]] = None,
        sort_by: SortBy = SortBy.DEFAULT,
    ) -> list[type[Girl]]:

        query = self.db.query(models.Girl)

        if age_min is not None:
            max_birth_date = date.today() - timedelta(days=age_min * 365)
            query = query.filter(models.Girl.birth_date <= max_birth_date)
        if age_max is not None:
            min_birth_date = date.today() - timedelta(days=age_max * 365)
            query = query.filter(models.Girl.birth_date >= min_birth_date)

        if height_min is not None:
            query = query.filter(models.Girl.height >= height_min)
        if height_max is not None:
            query = query.filter(models.Girl.height <= height_max)

        if weight_min is not None:
            query = query.filter(models.Girl.weight >= weight_min)
        if weight_max is not None:
            query = query.filter(models.Girl.weight <= weight_max)

        if breast_min is not None:
            query = query.filter(models.Girl.breast_size >= breast_min)
        if breast_max is not None:
            query = query.filter(models.Girl.breast_size <= breast_max)

        if service_ids:
            query = query.join(models.GirlService).filter(models.GirlService.service_id.in_(service_ids))

        if metro_ids:
            query = query.join(models.GirlMetro).filter(models.GirlMetro.metro_id.in_(metro_ids))

        if district_ids:
            query = query.join(models.GirlDistrict).filter(models.GirlDistrict.district_id.in_(district_ids))

        if service_ids or metro_ids or district_ids:
            query = query.distinct()

        if sort_by == SortBy.AGE_UP:
            query = query.order_by(models.Girl.birth_date.desc())
        elif sort_by == SortBy.AGE_DOWN:
            query = query.order_by(models.Girl.birth_date.asc())
        elif sort_by == SortBy.WEIGHT_UP:
            query = query.order_by(models.Girl.weight.asc())
        elif sort_by == SortBy.WEIGHT_DOWN:
            query = query.order_by(models.Girl.weight.desc())
        elif sort_by == SortBy.BUST_UP:
            query = query.order_by(models.Girl.breast_size.asc())
        elif sort_by == SortBy.BUST_DOWN:
            query = query.order_by(models.Girl.breast_size.desc())
        else:
            query = query.order_by(models.Girl.id.asc())

        girls = query.offset(skip).limit(limit).all()

        if price_min is not None:
            girls_price_min = []
            for girl in girls:
                if girl.min_price >= price_min:
                    girls_price_min.append(girl)
            girls = girls_price_min

        if price_max is not None:
            girls_price_max = []
            for girl in girls:
                if girl.min_price <= price_max:
                    girls_price_max.append(girl)
            girls = girls_price_max

        if sort_by == SortBy.PRICE_UP:
            girls.sort(key=lambda x: x.min_price)

        elif sort_by == SortBy.PRICE_DOWN:
            girls.sort(key=lambda x: x.min_price, reverse=True)

        if categories:
            filtered_girls = []
            for girl in girls:
                age = calculate_age(girl.birth_date)
                price = girl.min_price
                
                # Check each category condition
                for category in categories:
                    if category == "cheap" and price <= 2500:
                        filtered_girls.append(girl)
                        break
                    elif category == "young" and 18 <= age <= 28:
                        filtered_girls.append(girl)
                        break
                    elif category == "mature" and 29 <= age <= 42:
                        filtered_girls.append(girl)
                        break
                    elif category == "old" and age >= 43:
                        filtered_girls.append(girl)
                        break
                    elif category == "elite" and price >= 5000:
                        filtered_girls.append(girl)
                        break
                    elif category == "fit" and girl.weight < 60:
                        filtered_girls.append(girl)
                        break
                    elif category == "fat" and girl.weight >= 70:
                        filtered_girls.append(girl)
                        break
                    elif category == "tall" and girl.height >= 173:
                        filtered_girls.append(girl)
                        break
                    elif category == "short" and girl.height <= 160:
                        filtered_girls.append(girl)
                        break
                    elif category == "large-breasts" and girl.breast_size >= 3:
                        filtered_girls.append(girl)
                        break
                    elif category == "big-butt" and girl.weight >= 70:
                        filtered_girls.append(girl)
                        break
                    elif category == "blonde" and girl.hair_color == models.HairColor.BLONDE:
                        filtered_girls.append(girl)
                        break
                    elif category == "brunette" and girl.hair_color == models.HairColor.BRUNETTE:
                        filtered_girls.append(girl)
                        break
            girls = filtered_girls

        return girls


    def get_girl(self, girl_id: int) -> models.Girl | None:
        return self.db.query(models.Girl).filter(models.Girl.id == girl_id).first()

    def create_girl(self, girl: schemas.GirlCreate) -> models.Girl:
        db_girl = models.Girl(**girl.model_dump())
        self.db.add(db_girl)
        self.db.commit()
        self.db.refresh(db_girl)
        return db_girl

    def update_girl(self, girl_id: int, girl: schemas.GirlCreate) -> models.Girl:
        db_girl = self.get_girl(girl_id)
        if db_girl:
            for key, value in girl.model_dump().items():
                setattr(db_girl, key, value)
            self.db.commit()
            self.db.refresh(db_girl)
        return db_girl

    def delete_girl(self, girl_id: int) -> models.Girl:
        db_girl = self.get_girl(girl_id)
        if db_girl:
            self.db.delete(db_girl)
            self.db.commit()
        return db_girl


class ServiceService:
    def __init__(self, db: Session):
        self.db = db

    def get_services(self) -> list[type[models.Service]]:
        return self.db.query(models.Service).all()

    def get_service(self, service_id: int) -> models.Service | None:
        return self.db.query(models.Service).filter(models.Service.id == service_id).first()

    def create_service(self, service: schemas.ServiceCreate) -> models.Service:
        db_service = models.Service(**service.model_dump())
        self.db.add(db_service)
        self.db.commit()
        self.db.refresh(db_service)
        return db_service

    def update_service(self, service_id: int, service: schemas.ServiceCreate) -> models.Service:
        db_service = self.get_service(service_id)
        if db_service:
            for key, value in service.model_dump().items():
                setattr(db_service, key, value)
            self.db.commit()
            self.db.refresh(db_service)
        return db_service

    def delete_service(self, service_id: int) -> models.Service:
        db_service = self.get_service(service_id)
        if db_service:
            self.db.delete(db_service)
            self.db.commit()
        return db_service


class MetroService:
    def __init__(self, db: Session):
        self.db = db

    def get_metros(self) -> list[type[models.Metro]]:
        return self.db.query(models.Metro).order_by(models.Metro.order.asc(), models.Metro.id.asc()).all()

    def get_metro(self, metro_id: int) -> models.Metro | None:
        return self.db.query(models.Metro).filter(models.Metro.id == metro_id).first()

    def create_metro(self, metro: schemas.MetroCreate) -> models.Metro:
        db_metro = models.Metro(**metro.model_dump())
        self.db.add(db_metro)
        self.db.commit()
        self.db.refresh(db_metro)
        return db_metro

    def update_metro(self, metro_id: int, metro: schemas.MetroCreate) -> models.Metro:
        db_metro = self.get_metro(metro_id)
        if db_metro:
            for key, value in metro.model_dump().items():
                setattr(db_metro, key, value)
            self.db.commit()
            self.db.refresh(db_metro)
        return db_metro

    def delete_metro(self, metro_id: int) -> models.Metro:
        db_metro = self.get_metro(metro_id)
        if db_metro:
            self.db.delete(db_metro)
            self.db.commit()
        return db_metro


class DistrictService:
    def __init__(self, db: Session):
        self.db = db

    def get_districts(self) -> list[type[models.District]]:
        return self.db.query(models.District).order_by(models.District.order.asc(), models.District.id.asc()).all()

    def get_district(self, district_id: int) -> models.District | None:
        return self.db.query(models.District).filter(models.District.id == district_id).first()

    def create_district(self, district: schemas.DistrictCreate) -> models.District:
        db_district = models.District(**district.model_dump())
        self.db.add(db_district)
        self.db.commit()
        self.db.refresh(db_district)
        return db_district

    def update_district(self, district_id: int, district: schemas.DistrictCreate) -> models.District:
        db_district = self.get_district(district_id)
        if db_district:
            for key, value in district.model_dump().items():
                setattr(db_district, key, value)
            self.db.commit()
            self.db.refresh(db_district)
        return db_district

    def delete_district(self, district_id: int) -> models.District:
        db_district = self.get_district(district_id)
        if db_district:
            self.db.delete(db_district)
            self.db.commit()
        return db_district
