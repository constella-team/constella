from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from app.services.plex_service import PlexService
from pydantic import BaseModel

router = APIRouter()

class LibraryResponse(BaseModel):
    key: str
    title: str
    type: str
    item_count: int

class MediaItem(BaseModel):
    key: int
    ratingKey: int
    title: str
    type: str
    year: Optional[int] = None
    rating: Optional[float] = None

def get_plex_service():
    """Dependency to get Plex service"""
    return PlexService()

@router.get("/libraries", response_model=List[LibraryResponse])
async def get_libraries(plex: PlexService = Depends(get_plex_service)):
    """Get all Plex libraries"""
    try:
        libraries = plex.get_libraries()
        return libraries
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/libraries/{library_key}/items")
async def get_library_items(
    library_key: str,
    limit: int = 100,
    plex: PlexService = Depends(get_plex_service)
):
    """Get items from a specific library"""
    try:
        items = plex.get_library_items(library_key, limit)
        return {"library_key": library_key, "items": items, "count": len(items)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/test-connection")
async def test_connection(plex: PlexService = Depends(get_plex_service)):
    """Test Plex server connection"""
    try:
        libraries = plex.get_libraries()
        return {
            "connected": True,
            "library_count": len(libraries),
            "server_name": plex.server.friendlyName if plex.server else "Unknown"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Connection failed: {str(e)}")
