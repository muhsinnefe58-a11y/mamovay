from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class EditType(str, Enum):
    BACKGROUND = "background"
    STYLE = "style"
    OBJECT_REMOVE = "object_remove"
    OBJECT_ADD = "object_add"
    FILTER = "filter"


class StyleType(str, Enum):
    IMPRESSIONIST = "impressionist"
    POP_ART = "pop_art"
    WATERCOLOR = "watercolor"
    OIL_PAINTING = "oil_painting"
    ANIME = "anime"
    CYBERPUNK = "cyberpunk"
    VINTAGE = "vintage"
    MINIMALIST = "minimalist"


class FilterType(str, Enum):
    BEAUTY = "beauty"
    WARM = "warm"
    COOL = "cool"
    DRAMATIC = "dramatic"
    BLACK_AND_WHITE = "black_and_white"
    SEPIA = "sepia"
    VIGNETTE = "vignette"


class EditRequest(BaseModel):
    edit_type: EditType
    prompt: Optional[str] = None
    style: Optional[StyleType] = None
    filter_type: Optional[FilterType] = None
    object_to_remove: Optional[str] = None
    object_to_add: Optional[str] = None


class EditResponse(BaseModel):
    success: bool
    message: str
    image_url: Optional[str] = None
    image_base64: Optional[str] = None


class StyleInfo(BaseModel):
    id: StyleType
    name: str
    description: str


class FilterInfo(BaseModel):
    id: FilterType
    name: str
    description: str
