from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from application import schemas
from application.database import get_db
from application.models import Lang
from application.services import GirlService, ServiceService, SortBy, MetroService, DistrictService
from application.seo import get_lang_key, load_seo, resolve_seo, load_seo_list
from application.utils import translit

girl_router = APIRouter(prefix="/girls", tags=["girls"])

@girl_router.get("/", response_model=List[schemas.GirlShort])
def get_girls(
        min_age: int = Query(default=18, ge=18, le=80),
        max_age: int = Query(default=80, gt=18, le=80),
        min_height: int = Query(default=150, ge=150, le=200),
        max_height: int = Query(default=200, gt=150, le=200),
        min_weight: int = Query(default=40, ge=40, le=100),
        max_weight: int = Query(default=100, gt=40, le=100),
        min_breast: float = Query(default=0.0, ge=0.0, le=7.0),
        max_breast: float = Query(default=7.0, gt=0.0, le=7.0),
        min_price: int = Query(default=1000, ge=1000, le=15000),
        max_price: int = Query(default=15000, gt=1000, le=15000),
        service_ids: List[int] = Query(default=None),
        metro_ids: List[int] = Query(default=None),
        district_ids: List[int] = Query(default=None),
        categories: List[str] = Query(default=None),
        sort_by: SortBy = Query(default=SortBy.DEFAULT),
        skip: int = 0,
        limit: int = 1000,
        lang: Lang = Query(default=Lang.UK),
        db: Session = Depends(get_db)):
    service = GirlService(db)
    girls = service.get_girls(
        skip=skip,
        limit=limit,
        age_min=min_age,
        age_max=max_age,
        height_min=min_height,
        height_max=max_height,
        weight_min=min_weight,
        weight_max=max_weight,
        breast_min=min_breast,
        breast_max=max_breast,
        price_min=min_price,
        price_max=max_price,
        service_ids=service_ids,
        metro_ids=metro_ids,
        district_ids=district_ids,
        categories=categories,
        sort_by=sort_by
    )
    
    result = []
    for girl in girls:
        girl_schema = schemas.GirlShort.model_validate(girl, from_attributes=True)
        if lang == Lang.EN:
            girl_schema.name = translit(girl_schema.name)
        result.append(girl_schema)
        
    return result


@girl_router.get("/{girl_id}", response_model=schemas.Girl)
def get_girl(
    girl_id: int,
    lang: Lang = Query(default=Lang.UK),
    db: Session = Depends(get_db)
):
    service = GirlService(db)
    girl = service.get_girl(girl_id)
    if girl is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Girl not found")

    girl_schema = schemas.Girl.model_validate(girl, from_attributes=True)
    girl_schema.lang = lang

    if lang == Lang.EN:
        girl_schema.name = translit(girl_schema.name)

    for service in girl_schema.services:
        service.lang = lang
    for metro in getattr(girl_schema, 'metros', []):
        metro.lang = lang
    for district in getattr(girl_schema, 'districts', []):
        district.lang = lang

    return girl_schema


service_router = APIRouter(prefix="/services", tags=["services"])

@service_router.get("/", response_model=List[schemas.ServiceList])
def get_services(
    lang: Lang = Lang.UK,
    db: Session = Depends(get_db)
):
    service = ServiceService(db)
    services = service.get_services()

    service_schemas = []
    for service in services:
        service_schema = schemas.ServiceList.model_validate(service, from_attributes=True)
        service_schema.lang = lang
        service_schemas.append(service_schema)

    return service_schemas


@service_router.get("/{service_id}", response_model=schemas.Service)
def get_service(
    service_id: int,
    lang: Lang = Lang.UK,
    db: Session = Depends(get_db)
):
    service = ServiceService(db).get_service(service_id)
    if service is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")

    service_schema = schemas.Service.model_validate(service, from_attributes=True)
    service_schema.lang = lang

    # SEO: override only requested language backing fields if YAML exists
    default_name = service_schema.name_localized
    lang_key = get_lang_key(lang)
    seo = load_seo("service", service.slug)
    resolved = resolve_seo(lang_key, seo.get("translations", {}), default_name)

    if lang_key == "ua":
        service_schema.text_ua = resolved.get("text", service_schema.text_ua)
        service_schema.meta_title_ua = resolved.get("meta_title", service_schema.meta_title_ua)
        service_schema.meta_description_ua = resolved.get("meta_description", service_schema.meta_description_ua)
        service_schema.h1_ua = resolved.get("h1", service_schema.h1_ua)
        # Generate from templates if empty
        title = (service_schema.meta_title_ua or "").strip()
        desc = (service_schema.meta_description_ua or "").strip()
        h1_text = resolved.get("h1", service_schema.name_localized)
        if title == "":
            service_schema.meta_title_ua = f"{h1_text}. Проститутки з послугою {service_schema.name_localized}, Київ – kyivputana.com"
        if desc == "":
            service_schema.meta_description_ua = (
                f"Проститутки з послугою {service_schema.name_localized}, Київ. ❤️ Детальні анкети повій з фото та інформацією, {h1_text}!"
            )
    elif lang_key == "ru":
        service_schema.text_ru = resolved.get("text", service_schema.text_ru)
        service_schema.meta_title_ru = resolved.get("meta_title", service_schema.meta_title_ru)
        service_schema.meta_description_ru = resolved.get("meta_description", service_schema.meta_description_ru)
        service_schema.h1_ru = resolved.get("h1", service_schema.h1_ru)
        # Generate from templates if empty
        title = (service_schema.meta_title_ru or "").strip()
        desc = (service_schema.meta_description_ru or "").strip()
        h1_text = resolved.get("h1", service_schema.name_localized)
        if title == "":
            service_schema.meta_title_ru = f"{h1_text}. Проститутки с услугой {service_schema.name_localized}, Киев – kyivputana.com"
        if desc == "":
            service_schema.meta_description_ru = (
                f"Проститутки с услугой {service_schema.name_localized}, Киев. ❤️ Подробные анкеты шлюх с фото и описанием, {h1_text}!"
            )
    elif lang_key == "en":
        service_schema.text_en = resolved.get("text", service_schema.text_en)
        service_schema.meta_title_en = resolved.get("meta_title", service_schema.meta_title_en)
        service_schema.meta_description_en = resolved.get("meta_description", service_schema.meta_description_en)
        service_schema.h1_en = resolved.get("h1", service_schema.h1_en)
        # Generate from templates if empty
        title = (service_schema.meta_title_en or "").strip()
        desc = (service_schema.meta_description_en or "").strip()
        h1_text = resolved.get("h1", service_schema.name_localized)
        if title == "":
            service_schema.meta_title_en = f"{h1_text}. Prostitutes with service {service_schema.name_localized}, Kyiv – kyivputana.com"
        if desc == "":
            service_schema.meta_description_en = (
                f"Prostitutes with service {service_schema.name_localized}, Kyiv. ❤️ Detailed profiles of prostitutes with photos and information, {h1_text}!"
            )

    return service_schema


metro_router = APIRouter(prefix="/metros", tags=["metros"])

@metro_router.get("/", response_model=List[schemas.MetroList])
def get_metros(
    lang: Lang = Lang.UK,
    db: Session = Depends(get_db)
):
    service = MetroService(db)
    metros = service.get_metros()

    metro_schemas = []
    for metro in metros:
        metro_schema = schemas.MetroList.model_validate(metro, from_attributes=True)
        metro_schema.lang = lang
        metro_schemas.append(metro_schema)

    return metro_schemas


@metro_router.get("/{metro_id}", response_model=schemas.Metro)
def get_metro(
    metro_id: int,
    lang: Lang = Lang.UK,
    db: Session = Depends(get_db)
):
    metro = MetroService(db).get_metro(metro_id)
    if metro is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Metro not found")

    metro_schema = schemas.Metro.model_validate(metro, from_attributes=True)
    metro_schema.lang = lang

    # SEO: override only requested language backing fields if YAML exists
    default_name = metro_schema.name_localized
    lang_key = get_lang_key(lang)
    seo = load_seo("metro", metro.slug)
    resolved = resolve_seo(lang_key, seo.get("translations", {}), default_name)

    if lang_key == "ua":
        metro_schema.text_ua = resolved.get("text", metro_schema.text_ua)
        metro_schema.meta_title_ua = resolved.get("meta_title", metro_schema.meta_title_ua)
        metro_schema.meta_description_ua = resolved.get("meta_description", metro_schema.meta_description_ua)
        metro_schema.h1_ua = resolved.get("h1", metro_schema.h1_ua)
        # Auto-generate meta if empty
        title = (metro_schema.meta_title_ua or "").strip()
        desc = (metro_schema.meta_description_ua or "").strip()
        if title == "" or title == default_name.strip():
            metro_schema.meta_title_ua = f"Проститутки метро {default_name}, Київ – kyivputana.com"
        if desc == "":
            metro_schema.meta_description_ua = (
                f"Повії та індивідуалки на метро {default_name}, Київ. ❤️ Детальні анкети проституток біля метро {default_name} з фото та описом!"
            )
        if metro_schema.h1_ua == "" or metro_schema.h1_ua == default_name.strip():
            metro_schema.h1_ua = f"Проститутки метро {default_name}"
    elif lang_key == "ru":
        metro_schema.text_ru = resolved.get("text", metro_schema.text_ru)
        metro_schema.meta_title_ru = resolved.get("meta_title", metro_schema.meta_title_ru)
        metro_schema.meta_description_ru = resolved.get("meta_description", metro_schema.meta_description_ru)
        metro_schema.h1_ru = resolved.get("h1", metro_schema.h1_ru)
        # Auto-generate meta if empty
        title = (metro_schema.meta_title_ru or "").strip()
        desc = (metro_schema.meta_description_ru or "").strip()
        if title == "" or title == default_name.strip():
            metro_schema.meta_title_ru = f"Проститутки метро {default_name}, Киев – kyivputana.com"
        if desc == "":
            metro_schema.meta_description_ru = (
                f"Проститутки и индивидуалки на метро {default_name}, Киев. ❤️ Подробные анкеты шлюх возле метро {default_name} с фото и описанием!"
            )
        if metro_schema.h1_ru == "" or metro_schema.h1_ru == default_name.strip():
            metro_schema.h1_ru = f"Проститутки метро {default_name}"
    elif lang_key == "en":
        metro_schema.text_en = resolved.get("text", metro_schema.text_en)
        metro_schema.meta_title_en = resolved.get("meta_title", metro_schema.meta_title_en)
        metro_schema.meta_description_en = resolved.get("meta_description", metro_schema.meta_description_en)
        metro_schema.h1_en = resolved.get("h1", metro_schema.h1_en)
        # Auto-generate meta if empty
        title = (metro_schema.meta_title_en or "").strip()
        desc = (metro_schema.meta_description_en or "").strip()
        if title == "" or title == default_name.strip():
            metro_schema.meta_title_en = f"Prostitutes metro {default_name}, Kyiv – kyivputana.com"
        if desc == "":
            metro_schema.meta_description_en = (
                f"Prostitutes and individuals at the metro {default_name}, Kyiv. ❤️ Detailed profiles of whores near the metro {default_name} with photos and descriptions!"
            )
        if metro_schema.h1_en == "" or metro_schema.h1_en == default_name.strip():
            metro_schema.h1_en = f"Prostitutes {default_name} metro station"

    return metro_schema


district_router = APIRouter(prefix="/districts", tags=["districts"])

@district_router.get("/", response_model=List[schemas.DistrictList])
def get_districts(
    lang: Lang = Lang.UK,
    db: Session = Depends(get_db)
):
    service = DistrictService(db)
    districts = service.get_districts()

    district_schemas = []
    for district in districts:
        district_schema = schemas.DistrictList.model_validate(district, from_attributes=True)
        district_schema.lang = lang
        district_schemas.append(district_schema)

    return district_schemas


@district_router.get("/{district_id}", response_model=schemas.District)
def get_district(
    district_id: int,
    lang: Lang = Lang.UK,
    db: Session = Depends(get_db)
):
    district = DistrictService(db).get_district(district_id)
    if district is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="District not found")

    district_schema = schemas.District.model_validate(district, from_attributes=True)
    district_schema.lang = lang

    # SEO: override only requested language backing fields if YAML exists
    default_name = district_schema.name_localized
    lang_key = get_lang_key(lang)
    seo = load_seo("district", district.slug)
    resolved = resolve_seo(lang_key, seo.get("translations", {}), default_name)

    if lang_key == "ua":
        district_schema.text_ua = resolved.get("text", district_schema.text_ua)
        district_schema.meta_title_ua = resolved.get("meta_title", district_schema.meta_title_ua)
        district_schema.meta_description_ua = resolved.get("meta_description", district_schema.meta_description_ua)
        district_schema.h1_ua = resolved.get("h1", district_schema.h1_ua)
        # Auto-generate meta if empty
        title = (district_schema.meta_title_ua or "").strip()
        desc = (district_schema.meta_description_ua or "").strip()
        if title == "" or title == default_name.strip():
            district_schema.meta_title_ua = f"Проститутки {default_name} район, Київ – kyivputana.com"
        if desc == "":
            district_schema.meta_description_ua = (
                f"Зняти проститутку {default_name} район, Київ. ❤️ Детальні анкети повій та індивідуалок у Києві, інтим, ціни та фото на сайті kyivputana.com."
            )
    elif lang_key == "ru":
        district_schema.text_ru = resolved.get("text", district_schema.text_ru)
        district_schema.meta_title_ru = resolved.get("meta_title", district_schema.meta_title_ru)
        district_schema.meta_description_ru = resolved.get("meta_description", district_schema.meta_description_ru)
        district_schema.h1_ru = resolved.get("h1", district_schema.h1_ru)
        # Auto-generate meta if empty
        title = (district_schema.meta_title_ru or "").strip()
        desc = (district_schema.meta_description_ru or "").strip()
        if title == "" or title == default_name.strip():
            district_schema.meta_title_ru = f"Проститутки {default_name} район, Киев – kyivputana.com"
        if desc == "":
            district_schema.meta_description_ru = (
                f"Снять проститутку {default_name} район, Киев. ❤️ Подробные анкеты шлюх и индивидуалок в Киеве, интим, цены и фото на сайте kyivputana.com."
            )
    elif lang_key == "en":
        district_schema.text_en = resolved.get("text", district_schema.text_en)
        district_schema.meta_title_en = resolved.get("meta_title", district_schema.meta_title_en)
        district_schema.meta_description_en = resolved.get("meta_description", district_schema.meta_description_en)
        district_schema.h1_en = resolved.get("h1", district_schema.h1_en)
        # Auto-generate meta if empty
        title = (district_schema.meta_title_en or "").strip()
        desc = (district_schema.meta_description_en or "").strip()
        if title == "" or title == default_name.strip():
            district_schema.meta_title_en = f"Prostitutes {default_name} district, Kyiv – kyivputana.com"
        if desc == "":
            district_schema.meta_description_en = (
                f"Hire a prostitute {default_name} district, Kyiv. ❤️ Detailed profiles of whores and individuals in Kyiv, prices and photos on the website kyivputana.com."
            )

    return district_schema


categories_router = APIRouter(prefix="/categories", tags=["categories"])

@categories_router.get("/", response_model=List[schemas.CategoryList])
def get_categories(lang: Lang = Lang.UK):
    slugs = load_seo_list("categories")
    
    categories = []
    for slug in slugs:
        category = schemas.CategoryList(slug=slug)
        category.lang = lang
        categories.append(category)
    
    return categories


@categories_router.get("/{slug}", response_model=schemas.Category)
def get_category(slug: str, lang: Lang = Lang.UK):
    # Check if category exists
    slugs = load_seo_list("categories")
    if slug not in slugs:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    
    # Create category with SEO data
    category = schemas.Category(slug=slug)
    category.lang = lang
    
    # Load SEO data and populate fields
    lang_key = get_lang_key(lang)
    seo = load_seo("categories", slug)
    resolved = resolve_seo(lang_key, seo.get("translations", {}), slug)
    
    # Set SEO fields based on language
    if lang_key == "ua":
        category.text_ua = resolved.get("text", category.text_ua)
        category.meta_title_ua = resolved.get("meta_title", category.meta_title_ua)
        category.meta_description_ua = resolved.get("meta_description", category.meta_description_ua)
        category.h1_ua = resolved.get("h1", category.h1_ua)
    elif lang_key == "ru":
        category.text_ru = resolved.get("text", category.text_ru)
        category.meta_title_ru = resolved.get("meta_title", category.meta_title_ru)
        category.meta_description_ru = resolved.get("meta_description", category.meta_description_ru)
        category.h1_ru = resolved.get("h1", category.h1_ru)
    elif lang_key == "en":
        category.text_en = resolved.get("text", category.text_en)
        category.meta_title_en = resolved.get("meta_title", category.meta_title_en)
        category.meta_description_en = resolved.get("meta_description", category.meta_description_en)
        category.h1_en = resolved.get("h1", category.h1_en)
    
    return category

