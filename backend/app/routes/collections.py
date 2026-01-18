from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from app.services.plex_service import PlexService

router = APIRouter()

class CollectionCreate(BaseModel):
    name: str
    library_key: str
    description: Optional[str] = None
    poster_url: Optional[str] = None
    items: List[str]  # Rating keys

class CollectionResponse(BaseModel):
    success: bool
    collection_id: Optional[str] = None
    title: Optional[str] = None
    message: str

@router.post("/create", response_model=CollectionResponse)
async def create_collection(request: CollectionCreate):
    """Create a new collection in Plex"""
    try:
        plex = PlexService()
        result = plex.create_collection(
            request.library_key,
            request.name,
            request.items
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result.get("error"))
        
        # Set poster if provided
        if request.poster_url and result.get("collection_id"):
            plex.update_collection_poster(
                result["collection_id"],
                request.poster_url
            )
        
        return CollectionResponse(
            success=True,
            collection_id=result.get("collection_id"),
            title=result.get("title"),
            message=f"Collection '{request.name}' created successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{collection_id}")
async def delete_collection(collection_id: str):
    """Delete a collection"""
    try:
        plex = PlexService()
        result = plex.delete_collection(collection_id)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result.get("error"))
        
        return {"success": True, "message": "Collection deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{collection_id}/poster")
async def update_poster(collection_id: str, poster_url: str):
    """Update collection poster"""
    try:
        plex = PlexService()
        result = plex.update_collection_poster(collection_id, poster_url)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result.get("error"))
        
        return {"success": True, "message": "Poster updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
