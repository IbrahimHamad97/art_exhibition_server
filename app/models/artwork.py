from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

ProductType = Literal["a4-print", "a5-print", "sticker", "pen", "pin", "digital"]
CategoryTag = Literal["oc", "anime", "video-game", "fanart", "original"]


class Artwork(BaseModel):
    """Public art-card shape — mirrors the Next.js Artwork type."""

    id: str
    urlName: str
    title: str
    description: str
    price: float
    currency: Literal["QR"] = "QR"
    productTypes: list[ProductType]
    categoryTags: list[CategoryTag]
    franchiseTags: list[str] = Field(default_factory=list)
    previewWash: str
    available: bool = True
    featured: bool = False
    createdAt: datetime
    imageUrl: str | None = None


class ArtworkListResponse(BaseModel):
    """Paginated gallery payload returned by GET /artworks."""

    items: list[Artwork]
    total: int
    page: int
    totalPages: int
    perPage: int
