from copy import deepcopy
from math import ceil

from app.data.seed_artworks import SEED_ARTWORKS
from app.db import get_database
from app.models.artwork import Artwork, ArtworkListResponse

# In-memory catalog used when Mongo is not configured.
_memory_artworks: list[dict] = []


def _normalize_doc(doc: dict) -> dict:
    """Strips Mongo-only fields and ensures imageUrl exists for responses."""
    cleaned = {key: value for key, value in doc.items() if key != "_id"}
    cleaned.setdefault("imageUrl", None)
    cleaned.setdefault("featured", False)
    return cleaned


def _matches_filters(
    art: dict,
    *,
    q: str,
    products: list[str],
    categories: list[str],
    franchises: list[str],
) -> bool:
    """Returns True when an artwork passes the active gallery filters."""
    if not art.get("available", True):
        return False

    if products and not any(item in art.get("productTypes", []) for item in products):
        return False

    if categories and not any(item in art.get("categoryTags", []) for item in categories):
        return False

    if franchises:
        tags = [tag.lower() for tag in art.get("franchiseTags", [])]
        if not any(franchise.lower() in tags for franchise in franchises):
            return False

    if q:
        haystack = " ".join(
            [
                art.get("title", ""),
                art.get("description", ""),
                " ".join(art.get("categoryTags", [])),
                " ".join(art.get("franchiseTags", [])),
                " ".join(art.get("productTypes", [])),
            ]
        ).lower()
        if q.lower() not in haystack:
            return False

    return True


def _sort_newest(artworks: list[dict]) -> list[dict]:
    """Sorts artworks by createdAt descending."""
    return sorted(artworks, key=lambda item: item.get("createdAt", ""), reverse=True)


async def ensure_seed_data() -> None:
    """Loads fake catalog into memory, or seeds Mongo when the collection is empty."""
    global _memory_artworks
    db = get_database()

    if db is None:
        _memory_artworks = deepcopy(SEED_ARTWORKS)
        return

    collection = db["artworks"]
    count = await collection.count_documents({})
    if count == 0:
        await collection.insert_many(deepcopy(SEED_ARTWORKS))
        await collection.create_index("urlName", unique=True)


async def list_artworks(
    *,
    q: str = "",
    products: list[str] | None = None,
    categories: list[str] | None = None,
    franchises: list[str] | None = None,
    page: int = 1,
    per_page: int = 20,
) -> ArtworkListResponse:
    """Filters, sorts, and paginates artworks for the gallery endpoint."""
    products = products or []
    categories = categories or []
    franchises = franchises or []
    page = max(1, page)
    per_page = max(1, min(per_page, 100))

    db = get_database()
    if db is None:
        source = _memory_artworks
    else:
        cursor = db["artworks"].find({})
        source = [_normalize_doc(doc) async for doc in cursor]

    filtered = [
        art
        for art in source
        if _matches_filters(
            art,
            q=q,
            products=products,
            categories=categories,
            franchises=franchises,
        )
    ]
    ordered = _sort_newest(filtered)
    total = len(ordered)
    total_pages = max(1, ceil(total / per_page)) if total else 1
    page = min(page, total_pages)
    start = (page - 1) * per_page
    items = [Artwork.model_validate(_normalize_doc(art)) for art in ordered[start : start + per_page]]

    return ArtworkListResponse(
        items=items,
        total=total,
        page=page,
        totalPages=total_pages,
        perPage=per_page,
    )


async def get_artwork_by_url_name(url_name: str) -> Artwork | None:
    """Finds one artwork by its public urlName, or returns None."""
    db = get_database()
    if db is None:
        match = next((art for art in _memory_artworks if art["urlName"] == url_name), None)
        return Artwork.model_validate(_normalize_doc(match)) if match else None

    doc = await db["artworks"].find_one({"urlName": url_name})
    if doc is None:
        return None
    return Artwork.model_validate(_normalize_doc(doc))
