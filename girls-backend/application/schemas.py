from datetime import date
from typing import Optional, List
import re

from pydantic import BaseModel, computed_field, Field

from .models import HairColor, Ethnicity, BodyType, BreastType, Lang, Branch


def calculate_age(birth_date: date) -> int:
    today = date.today()
    return today.year - birth_date.year - (
        (today.month, today.day) < (birth_date.month, birth_date.day)
    )


class GirlBase(BaseModel):
    name: str
    birth_date: date
    phone: str
    telegram: Optional[str] = None
    whatsapp: Optional[str] = None
    height: int
    weight: int
    breast_size: float
    hair_color: HairColor
    ethnicity: Ethnicity
    body_type: BodyType
    breast_type: BreastType
    has_tattoo: bool = False
    has_piercing: bool = False
    is_verified: bool = False
    description_ua: Optional[str] = None
    description_ru: Optional[str] = None
    description_en: Optional[str] = None


class GirlCreate(GirlBase):
    pass


class PhotoBase(BaseModel):
    file_url: str
    order: int


class PhotoCreate(PhotoBase):
    girl_id: int


class Photo(PhotoBase):
    id: int = Field(exclude=True)
    girl_id: int = Field(exclude=True)

    class Config:
        from_attributes = True


class PriceBase(BaseModel):
    hours: int
    current_cost: int
    old_cost: Optional[int] = None


class PriceCreate(PriceBase):
    girl_id: int


class Price(PriceBase):
    id: int = Field(exclude=True)
    girl_id: int = Field(exclude=True)

    class Config:
        from_attributes = True


class ServiceBase(BaseModel):
    slug: str
    name_ua: str
    name_ru: str
    name_en: str
    order: int
    text_ua: Optional[str] = None
    text_ru: Optional[str] = None
    text_en: Optional[str] = None
    meta_title_ua: Optional[str] = None
    meta_title_ru: Optional[str] = None
    meta_title_en: Optional[str] = None
    meta_description_ua: Optional[str] = None
    meta_description_ru: Optional[str] = None
    meta_description_en: Optional[str] = None
    h1_ua: Optional[str] = None
    h1_ru: Optional[str] = None
    h1_en: Optional[str] = None


class ServiceCreate(ServiceBase):
    pass


class Service(ServiceBase):
    id: int
    lang: Lang = Field(default=Lang.UK, exclude=True)

    name_ua: str = Field(exclude=True)
    name_ru: str = Field(exclude=True)
    name_en: str = Field(exclude=True)
    text_ua: Optional[str] = Field(default=None, exclude=True)
    text_ru: Optional[str] = Field(default=None, exclude=True)
    text_en: Optional[str] = Field(default=None, exclude=True)
    meta_title_ua: Optional[str] = Field(default=None, exclude=True)
    meta_title_ru: Optional[str] = Field(default=None, exclude=True)
    meta_title_en: Optional[str] = Field(default=None, exclude=True)
    meta_description_ua: Optional[str] = Field(default=None, exclude=True)
    meta_description_ru: Optional[str] = Field(default=None, exclude=True)
    meta_description_en: Optional[str] = Field(default=None, exclude=True)
    h1_ua: Optional[str] = Field(default=None, exclude=True)
    h1_ru: Optional[str] = Field(default=None, exclude=True)
    h1_en: Optional[str] = Field(default=None, exclude=True)

    @computed_field
    def name_localized(self) -> str:
        if self.lang == Lang.UK:
            return self.name_ua
        elif self.lang == Lang.RU:
            return self.name_ru
        elif self.lang == Lang.EN:
            return self.name_en
        return self.name_ua

    @computed_field
    def text_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.text_ua
        elif self.lang == Lang.RU:
            return self.text_ru
        elif self.lang == Lang.EN:
            return self.text_en
        return self.text_ua

    @computed_field
    def meta_title_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.meta_title_ua
        elif self.lang == Lang.RU:
            return self.meta_title_ru
        elif self.lang == Lang.EN:
            return self.meta_title_en
        return self.meta_title_ua

    @computed_field
    def meta_description_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.meta_description_ua
        elif self.lang == Lang.RU:
            return self.meta_description_ru
        elif self.lang == Lang.EN:
            return self.meta_description_en
        return self.meta_description_ua

    @computed_field
    def h1_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.h1_ua
        elif self.lang == Lang.RU:
            return self.h1_ru
        elif self.lang == Lang.EN:
            return self.h1_en
        return self.h1_ua

    class Config:
        from_attributes = True


class ServiceList(BaseModel):
    id: int
    slug: str
    order: int
    lang: Lang = Field(default=Lang.UK, exclude=True)

    # source fields excluded to compute localized name
    name_ua: str = Field(exclude=True)
    name_ru: str = Field(exclude=True)
    name_en: str = Field(exclude=True)

    @computed_field
    def name_localized(self) -> str:
        if self.lang == Lang.UK:
            return self.name_ua
        elif self.lang == Lang.RU:
            return self.name_ru
        elif self.lang == Lang.EN:
            return self.name_en
        return self.name_ua

    class Config:
        from_attributes = True


class MetroBase(BaseModel):
    slug: str
    name_ua: str
    name_ru: str
    name_en: str
    branch: Branch
    order: int = 0
    text_ua: Optional[str] = None
    text_ru: Optional[str] = None
    text_en: Optional[str] = None
    meta_title_ua: Optional[str] = None
    meta_title_ru: Optional[str] = None
    meta_title_en: Optional[str] = None
    meta_description_ua: Optional[str] = None
    meta_description_ru: Optional[str] = None
    meta_description_en: Optional[str] = None
    h1_ua: Optional[str] = None
    h1_ru: Optional[str] = None
    h1_en: Optional[str] = None


class MetroCreate(MetroBase):
    pass


class Metro(MetroBase):
    id: int
    lang: Lang = Field(default=Lang.UK, exclude=True)

    name_ua: str = Field(exclude=True)
    name_ru: str = Field(exclude=True)
    name_en: str = Field(exclude=True)
    text_ua: Optional[str] = Field(default=None, exclude=True)
    text_ru: Optional[str] = Field(default=None, exclude=True)
    text_en: Optional[str] = Field(default=None, exclude=True)
    meta_title_ua: Optional[str] = Field(default=None, exclude=True)
    meta_title_ru: Optional[str] = Field(default=None, exclude=True)
    meta_title_en: Optional[str] = Field(default=None, exclude=True)
    meta_description_ua: Optional[str] = Field(default=None, exclude=True)
    meta_description_ru: Optional[str] = Field(default=None, exclude=True)
    meta_description_en: Optional[str] = Field(default=None, exclude=True)
    h1_ua: Optional[str] = Field(default=None, exclude=True)
    h1_ru: Optional[str] = Field(default=None, exclude=True)
    h1_en: Optional[str] = Field(default=None, exclude=True)

    @computed_field
    def name_localized(self) -> str:
        if self.lang == Lang.UK:
            return self.name_ua
        elif self.lang == Lang.RU:
            return self.name_ru
        elif self.lang == Lang.EN:
            return self.name_en
        return self.name_ua

    @computed_field
    def text_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.text_ua
        elif self.lang == Lang.RU:
            return self.text_ru
        elif self.lang == Lang.EN:
            return self.text_en
        return self.text_ua

    @computed_field
    def meta_title_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.meta_title_ua
        elif self.lang == Lang.RU:
            return self.meta_title_ru
        elif self.lang == Lang.EN:
            return self.meta_title_en
        return self.meta_title_ua

    @computed_field
    def meta_description_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.meta_description_ua
        elif self.lang == Lang.RU:
            return self.meta_description_ru
        elif self.lang == Lang.EN:
            return self.meta_description_en
        return self.meta_description_ua

    @computed_field
    def h1_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.h1_ua
        elif self.lang == Lang.RU:
            return self.h1_ru
        elif self.lang == Lang.EN:
            return self.h1_en
        return self.h1_ua

    class Config:
        from_attributes = True


class MetroList(BaseModel):
    id: int
    slug: str
    branch: Branch
    order: int = 0
    lang: Lang = Field(default=Lang.UK, exclude=True)

    name_ua: str = Field(exclude=True)
    name_ru: str = Field(exclude=True)
    name_en: str = Field(exclude=True)

    @computed_field
    def name_localized(self) -> str:
        if self.lang == Lang.UK:
            return self.name_ua
        elif self.lang == Lang.RU:
            return self.name_ru
        elif self.lang == Lang.EN:
            return self.name_en
        return self.name_ua

    class Config:
        from_attributes = True


class GirlMetroBase(BaseModel):
    girl_id: int
    metro_id: int


class GirlMetro(GirlMetroBase):
    metro: Metro = Field(exclude=True)
    lang: Lang = Field(default=Lang.UK, exclude=True)
    girl_id: int = Field(exclude=True)
    metro_id: int = Field(exclude=True)

    @computed_field
    def name_localized(self) -> str:
        self.metro.lang = self.lang
        return self.metro.name_localized

    @computed_field
    def id(self) -> int:
        return self.metro.id

    @computed_field
    def slug(self) -> str:
        return self.metro.slug

    class Config:
        from_attributes = True


class GirlMetroCreate(GirlMetroBase):
    pass


class DistrictBase(BaseModel):
    slug: str
    name_ua: str
    name_ru: str
    name_en: str
    order: int = 0
    text_ua: Optional[str] = None
    text_ru: Optional[str] = None
    text_en: Optional[str] = None
    meta_title_ua: Optional[str] = None
    meta_title_ru: Optional[str] = None
    meta_title_en: Optional[str] = None
    meta_description_ua: Optional[str] = None
    meta_description_ru: Optional[str] = None
    meta_description_en: Optional[str] = None
    h1_ua: Optional[str] = None
    h1_ru: Optional[str] = None
    h1_en: Optional[str] = None


class DistrictCreate(DistrictBase):
    pass


class District(DistrictBase):
    id: int
    lang: Lang = Field(default=Lang.UK, exclude=True)

    name_ua: str = Field(exclude=True)
    name_ru: str = Field(exclude=True)
    name_en: str = Field(exclude=True)
    text_ua: Optional[str] = Field(default=None, exclude=True)
    text_ru: Optional[str] = Field(default=None, exclude=True)
    text_en: Optional[str] = Field(default=None, exclude=True)
    meta_title_ua: Optional[str] = Field(default=None, exclude=True)
    meta_title_ru: Optional[str] = Field(default=None, exclude=True)
    meta_title_en: Optional[str] = Field(default=None, exclude=True)
    meta_description_ua: Optional[str] = Field(default=None, exclude=True)
    meta_description_ru: Optional[str] = Field(default=None, exclude=True)
    meta_description_en: Optional[str] = Field(default=None, exclude=True)
    h1_ua: Optional[str] = Field(default=None, exclude=True)
    h1_ru: Optional[str] = Field(default=None, exclude=True)
    h1_en: Optional[str] = Field(default=None, exclude=True)

    @computed_field
    def name_localized(self) -> str:
        if self.lang == Lang.UK:
            return self.name_ua
        elif self.lang == Lang.RU:
            return self.name_ru
        elif self.lang == Lang.EN:
            return self.name_en
        return self.name_ua

    @computed_field
    def text_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.text_ua
        elif self.lang == Lang.RU:
            return self.text_ru
        elif self.lang == Lang.EN:
            return self.text_en
        return self.text_ua

    @computed_field
    def meta_title_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.meta_title_ua
        elif self.lang == Lang.RU:
            return self.meta_title_ru
        elif self.lang == Lang.EN:
            return self.meta_title_en
        return self.meta_title_ua

    @computed_field
    def meta_description_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.meta_description_ua
        elif self.lang == Lang.RU:
            return self.meta_description_ru
        elif self.lang == Lang.EN:
            return self.meta_description_en
        return self.meta_description_ua

    @computed_field
    def h1_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.h1_ua
        elif self.lang == Lang.RU:
            return self.h1_ru
        elif self.lang == Lang.EN:
            return self.h1_en
        return self.h1_ua

    class Config:
        from_attributes = True


class DistrictList(BaseModel):
    id: int
    slug: str
    order: int = 0
    lang: Lang = Field(default=Lang.UK, exclude=True)

    name_ua: str = Field(exclude=True)
    name_ru: str = Field(exclude=True)
    name_en: str = Field(exclude=True)

    @computed_field
    def name_localized(self) -> str:
        if self.lang == Lang.UK:
            return self.name_ua
        elif self.lang == Lang.RU:
            return self.name_ru
        elif self.lang == Lang.EN:
            return self.name_en
        return self.name_ua

    class Config:
        from_attributes = True


class CategoryList(BaseModel):
    slug: str
    lang: Lang = Field(default=Lang.UK, exclude=True)

    @computed_field
    def name_localized(self) -> str:
        # Use resolve_seo to get the localized name
        from .seo import load_seo, resolve_seo, get_lang_key
        
        lang_key = get_lang_key(self.lang)
        seo = load_seo("categories", self.slug)
        resolved = resolve_seo(lang_key, seo.get("translations", {}), self.slug)
        
        # Return name as the name, fallback to slug if not available
        return resolved.get("name", self.slug)

    class Config:
        from_attributes = True


class Category(BaseModel):
    slug: str
    lang: Lang = Field(default=Lang.UK, exclude=True)
    
    # SEO fields
    text_ua: Optional[str] = None
    text_ru: Optional[str] = None
    text_en: Optional[str] = None
    meta_title_ua: Optional[str] = None
    meta_title_ru: Optional[str] = None
    meta_title_en: Optional[str] = None
    meta_description_ua: Optional[str] = None
    meta_description_ru: Optional[str] = None
    meta_description_en: Optional[str] = None
    h1_ua: Optional[str] = None
    h1_ru: Optional[str] = None
    h1_en: Optional[str] = None

    @computed_field
    def name_localized(self) -> str:
        # Use resolve_seo to get the localized name
        from .seo import load_seo, resolve_seo, get_lang_key
        
        lang_key = get_lang_key(self.lang)
        seo = load_seo("categories", self.slug)
        resolved = resolve_seo(lang_key, seo.get("translations", {}), self.slug)
        
        # Return name as the name, fallback to slug if not available
        return resolved.get("name", self.slug)

    @computed_field
    def text_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.text_ua
        elif self.lang == Lang.RU:
            return self.text_ru
        elif self.lang == Lang.EN:
            return self.text_en
        return self.text_ua

    @computed_field
    def meta_title_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.meta_title_ua
        elif self.lang == Lang.RU:
            return self.meta_title_ru
        elif self.lang == Lang.EN:
            return self.meta_title_en
        return self.meta_title_ua

    @computed_field
    def meta_description_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.meta_description_ua
        elif self.lang == Lang.RU:
            return self.meta_description_ru
        elif self.lang == Lang.EN:
            return self.meta_description_en
        return self.meta_description_ua

    @computed_field
    def h1_localized(self) -> Optional[str]:
        if self.lang == Lang.UK:
            return self.h1_ua
        elif self.lang == Lang.RU:
            return self.h1_ru
        elif self.lang == Lang.EN:
            return self.h1_en
        return self.h1_ua

    class Config:
        from_attributes = True


class GirlDistrictBase(BaseModel):
    girl_id: int
    district_id: int


class GirlDistrict(GirlDistrictBase):
    district: District = Field(exclude=True)
    lang: Lang = Field(default=Lang.UK, exclude=True)
    girl_id: int = Field(exclude=True)
    district_id: int = Field(exclude=True)

    @computed_field
    def name_localized(self) -> str:
        self.district.lang = self.lang
        return self.district.name_localized

    @computed_field
    def id(self) -> int:
        return self.district.id

    @computed_field
    def slug(self) -> str:
        return self.district.slug

    class Config:
        from_attributes = True


class GirlDistrictCreate(GirlDistrictBase):
    pass


class GirlServiceBase(BaseModel):
    girl_id: int
    service_id: int
    additional_cost: Optional[int] = None


class GirlService(GirlServiceBase):
    service: Service = Field(exclude=True)
    lang: Lang = Field(default=Lang.UK, exclude=True)
    girl_id: int = Field(exclude=True)
    service_id: int = Field(exclude=True)

    @computed_field
    def name_localized(self) -> str:
        self.service.lang = self.lang
        return self.service.name_localized

    class Config:
        from_attributes = True


class GirlServiceCreate(GirlServiceBase):
    pass


class Girl(GirlBase):
    id: int
    birth_date: date = Field(exclude=True)
    photos: List[Photo] = []
    prices: List[Price] = []
    services: List[GirlService] = []
    metros: List[GirlMetro] = []
    districts: List[GirlDistrict] = []
    lang: Lang = Field(default=Lang.UK, exclude=True)

    hair_color: HairColor = Field(exclude=True)
    ethnicity: Ethnicity = Field(exclude=True)
    body_type: BodyType = Field(exclude=True)
    breast_type: BreastType = Field(exclude=True)

    @computed_field
    def slug(self) -> str:
        s = self.name.strip().lower()
        table = {
            'а':'a','б':'b','в':'v','г':'h','ґ':'g','д':'d','е':'e','ё':'yo','є':'ye','ж':'zh','з':'z','и':'i','і':'i','ї':'yi','й':'y',
            'к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts','ч':'ch','ш':'sh','щ':'shch',
            'ы':'y','ь':'','ъ':'','э':'e','ю':'yu','я':'ya'
        }
        s = ''.join(table.get(ch, ch) for ch in s)
        s = s.replace('/', ' ')
        s = re.sub(r"[^a-z0-9\s-]", '', s)
        s = re.sub(r"\s+", '-', s)
        s = re.sub(r"-+", '-', s).strip('-')
        return s

    @computed_field
    def hair_color_localized(self) -> str:
        return self.hair_color.get_translation(self.lang)

    @computed_field
    def ethnicity_localized(self) -> str:
        return self.ethnicity.get_translation(self.lang)

    @computed_field
    def body_type_localized(self) -> str:
        return self.body_type.get_translation(self.lang)

    @computed_field
    def breast_type_localized(self) -> str:
        return self.breast_type.get_translation(self.lang)

    @computed_field
    def age(self) -> int:
        return calculate_age(self.birth_date)

    description_ua: Optional[str] = Field(exclude=True)
    description_ru: Optional[str] = Field(exclude=True)
    description_en: Optional[str] = Field(exclude=True)

    @computed_field
    def description_localized(self) -> str | None:
        if self.lang == Lang.UK:
            return self.description_ua or None
        elif self.lang == Lang.RU:
            return self.description_ru or None
        elif self.lang == Lang.EN:
            return self.description_en or None
        return None

    @computed_field
    def meta_title_localized(self) -> str:
        # Build variables for meta templates
        name = self.name.strip()
        age = self.age
        # Determine minimal price if available
        min_price = None
        try:
            if self.prices:
                min_price = min(p.current_cost for p in self.prices if p and p.current_cost is not None)
        except Exception:
            min_price = None

        price_str = str(min_price) if min_price is not None else ""

        if self.lang == Lang.RU:
            # Проститутка [Имя], возраст [цифра возраста], цена [цена] грн – kyivputana.com
            return f"Проститутка {name}, возраст {age}, цена {price_str} грн – kyivputana.com".strip()
        elif self.lang == Lang.EN:
            # Prostitute [Name], age [age], price [price] UAH – kyivputana.com
            return f"Prostitute {name}, age {age}, price {price_str} UAH – kyivputana.com".strip()
        # UA by default
        # Проститутка [Ім'я], вік [цифра віку], ціна [ціна] грн – kyivputana.com
        return f"Проститутка {name}, вік {age}, ціна {price_str} грн – kyivputana.com".strip()

    @computed_field
    def meta_description_localized(self) -> str:
        name = self.name.strip()
        # Metro name localized (first one if available)
        metro_name = None
        try:
            if self.metros:
                gm = self.metros[0]
                # Ensure nested lang if not set (router also sets it explicitly)
                try:
                    gm.lang = self.lang  # type: ignore[attr-defined]
                except Exception:
                    pass
                # GirlMetro exposes name_localized via nested Metro
                metro_name = getattr(gm, "name_localized", None)
        except Exception:
            metro_name = None

        # Determine minimal price if available
        min_price = None
        try:
            if self.prices:
                min_price = min(p.current_cost for p in self.prices if p and p.current_cost is not None)
        except Exception:
            min_price = None

        price_str = str(min_price) if min_price is not None else ""

        if self.lang == Lang.RU:
            # Интим услуги от проститутки [Имя], возле метро [Привязанная станция метро], Киев. ❤️ Цена от [цена] грн. Подробная анкета, дополнительные услуги, фотографии.
            near_part = f"возле метро {metro_name}, " if metro_name else ""
            return (
                f"Интим услуги от проститутки {name}, {near_part}Киев. ❤️ Цена от {price_str} грн. Подробная анкета, дополнительные услуги, фотографии."
            ).strip()
        elif self.lang == Lang.EN:
            # Intimate services from prostitute [Name], near metro [Tied metro station], Kyiv. ❤️ Price from [price] UAH. Detailed profile, additional services, photos.
            near_part = f"near metro {metro_name}, " if metro_name else ""
            return (
                f"Intimate services from prostitute {name}, {near_part}Kyiv. ❤️ Price from {price_str} UAH. Detailed profile, additional services, photos."
            ).strip()
        # UA by default
        # Інтим послуги від повії [Ім'я], біля метро [Прив'язана станція метро], Київ. ❤️ Ціна від [ціна] грн. Детальна анкета, додаткові послуги, фотографії.
        near_part = f"біля метро {metro_name}, " if metro_name else ""
        return (
            f"Інтим послуги від повії {name}, {near_part}Київ. ❤️ Ціна від {price_str} грн. Детальна анкета, додаткові послуги, фотографії."
        ).strip()

    class Config:
        from_attributes = True


class GirlShort(BaseModel):
    id: int
    name: str
    birth_date: date = Field(exclude=True)
    height: int
    weight: int
    is_verified: bool
    photos: Optional[List[Photo]] = Field(default_factory=list, exclude=True)
    prices: Optional[List[Price]] = Field(default_factory=list, exclude=True)

    @computed_field
    def age(self) -> int:
        return calculate_age(self.birth_date)

    @computed_field
    def main_photo(self) -> Optional[str]:
        if self.photos:
            return self.photos[0].file_url
        return None

    @computed_field
    def min_price(self) -> Optional[int]:
        if self.prices:
            return min(price.current_cost for price in self.prices)
        return None

    @computed_field
    def slug(self) -> str:
        s = self.name.strip().lower()
        table = {
            'а':'a','б':'b','в':'v','г':'h','ґ':'g','д':'d','е':'e','ё':'yo','є':'ye','ж':'zh','з':'z','и':'i','і':'i','ї':'yi','й':'y',
            'к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts','ч':'ch','ш':'sh','щ':'shch',
            'ы':'y','ь':'','ъ':'','э':'e','ю':'yu','я':'ya'
        }
        s = ''.join(table.get(ch, ch) for ch in s)
        s = s.replace('/', ' ')
        s = re.sub(r"[^a-z0-9\s-]", '', s)
        s = re.sub(r"\s+", '-', s)
        s = re.sub(r"-+", '-', s).strip('-')
        return s

    class Config:
        from_attributes = True
