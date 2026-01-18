from plexapi.server import PlexServer
from typing import List, Dict, Optional
from dotenv import load_dotenv
import os
import logging

load_dotenv()
logger = logging.getLogger(__name__)

class PlexService:
    """Service for interacting with Plex Media Server"""
    
    def __init__(self, plex_url: str = None, plex_token: str = None):
        self.plex_url = plex_url or os.getenv("PLEX_URL")
        self.plex_token = plex_token or os.getenv("PLEX_TOKEN")
        self.server = None
        self._connect()
    
    def _connect(self):
        """Connect to Plex server"""
        try:
            if not self.plex_url or not self.plex_token:
                raise ValueError("Plex URL and token must be provided")
            
            self.server = PlexServer(self.plex_url, self.plex_token)
            logger.info(f"Connected to Plex server: {self.server.friendlyName}")
        except Exception as e:
            logger.error(f"Failed to connect to Plex: {str(e)}")
            raise Exception(f"Failed to connect to Plex: {str(e)}")
    
    def get_libraries(self) -> List[Dict]:
        """Get all libraries from Plex server"""
        libraries = []
        for section in self.server.library.sections():
            libraries.append({
                "key": section.key,
                "title": section.title,
                "type": section.type,
                "item_count": len(section.all())
            })
        return libraries
    
    def get_library_items(self, library_key: str, limit: int = 500) -> List[Dict]:
        """Get all items in a library"""
        section = self.server.library.sectionByID(library_key)
        items = section.all()[:limit]
        
        return [{
            "key": item.key,
            "ratingKey": item.ratingKey,
            "title": item.title,
            "type": item.type,
            "year": getattr(item, 'year', None),
            "rating": getattr(item, 'rating', None),
            "genres": [g.tag for g in getattr(item, 'genres', [])]
        } for item in items]
    
    def create_collection(self, library_key: str, collection_name: str, 
                         item_keys: List[str]) -> Dict:
        """Create a collection in Plex"""
        try:
            section = self.server.library.sectionByID(library_key)
            items = [section.fetchItem(int(key)) for key in item_keys]
            
            collection = section.createCollection(
                title=collection_name,
                items=items
            )
            
            logger.info(f"Created collection: {collection_name}")
            return {
                "success": True,
                "collection_id": str(collection.ratingKey),
                "title": collection.title
            }
        except Exception as e:
            logger.error(f"Failed to create collection: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def delete_collection(self, collection_id: str) -> Dict:
        """Delete a collection"""
        try:
            collection = self.server.fetchItem(int(collection_id))
            collection.delete()
            logger.info(f"Deleted collection ID: {collection_id}")
            return {"success": True}
        except Exception as e:
            logger.error(f"Failed to delete collection: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def update_collection_poster(self, collection_id: str, poster_url: str) -> Dict:
        """Update collection poster"""
        try:
            collection = self.server.fetchItem(int(collection_id))
            collection.uploadPoster(url=poster_url)
            logger.info(f"Updated poster for collection ID: {collection_id}")
            return {"success": True}
        except Exception as e:
            logger.error(f"Failed to update poster: {str(e)}")
            return {"success": False, "error": str(e)}
