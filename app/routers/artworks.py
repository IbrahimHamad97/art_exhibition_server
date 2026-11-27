from fastapi import APIRouter, HTTPException, Query

from app.models.artwork import Artwork, ArtworkListResponse
from app.services import artwork_service

router = APIRouter(prefix="/artworks", tags=["artworks"])


def _split_csv(value: str | None) -> list[str]:
    """Turns a comma-separated query value into a trimmed list."""
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


@router.get("", response_model=ArtworkListResponse)
async def list_artworks(
    q: str = Query(default="", description="Search title, description, and tags"),
    products: str | None = Query(
        default=None,
        description="Comma-separated product types, e.g. sticker,a4-print",
    ),
    categories: str | None = Query(
        default=None,
        description="Comma-separated category tags, e.g. oc,video-game",
    ),
    franchises: str | None = Query(
        default=None,
        description="Comma-separated franchise tags, e.g. Expedition 33",
    ),
    page: int = Query(default=1, ge=1),
    perPage: int = Query(default=20, ge=1, le=100),
) -> ArtworkListResponse:
    """Returns a filtered, paginated gallery page of artworks."""
    return await artwork_service.list_artworks(
        q=q.strip(),
        products=_split_csv(products),
        categories=_split_csv(categories),
        franchises=_split_csv(franchises),
        page=page,
        per_page=perPage,
    )


@router.get("/{url_name}", response_model=Artwork)
async def get_artwork(url_name: str) -> Artwork:
    """Returns one artwork by urlName, or 404 when missing."""
    artwork = await artwork_service.get_artwork_by_url_name(url_name)
    if artwork is None:
        raise HTTPException(status_code=404, detail="Artwork not found")
    return artwork
