from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()

# Pre-built templates
TEMPLATES = {
    "mcu": {
        "name": "Marvel Cinematic Universe",
        "description": "Complete MCU collection with chronological ordering",
        "category": "universe",
        "yaml_template": """collections:
  Marvel Cinematic Universe:
    plex_search:
      all:
        label: Marvel Cinematic Universe
    sort_by: release.asc
    collection_order: release
    summary: The complete Marvel Cinematic Universe saga"""
    },
    "wizard": {
        "name": "Wizarding World",
        "description": "Harry Potter and Fantastic Beasts collections",
        "category": "universe",
        "yaml_template": """collections:
  Wizarding World:
    plex_search:
      any:
        title.is: Harry Potter
        title.is: Fantastic Beasts
    sort_by: release.asc
    collection_order: release"""
    },
    "starwars": {
        "name": "Star Wars Saga",
        "description": "Complete Star Wars timeline",
        "category": "universe",
        "yaml_template": """collections:
  Star Wars:
    plex_search:
      all:
        label: Star Wars
    sort_by: release.asc
    collection_order: release"""
    },
    "disney_plus": {
        "name": "Disney+ Originals",
        "description": "Disney+ exclusive content",
        "category": "streaming",
        "yaml_template": """collections:
  Disney+ Originals:
    plex_search:
      all:
        label: Disney+
    sort_by: release.desc
    collection_order: release"""
    },
    "action_2020": {
        "name": "Modern Action (2020+)",
        "description": "Action movies from 2020 onwards",
        "category": "genre",
        "yaml_template": """collections:
  Modern Action:
    plex_search:
      all:
        genre: Action
        year.gte: 2020
    sort_by: rating.desc
    collection_order: release"""
    }
}

class TemplateResponse(BaseModel):
    id: str
    name: str
    description: str
    category: str

@router.get("/list")
async def list_templates():
    """Get all available templates"""
    templates_list = [
        {
            "id": key,
            "name": template["name"],
            "description": template["description"],
            "category": template["category"]
        }
        for key, template in TEMPLATES.items()
    ]
    return {"templates": templates_list, "count": len(templates_list)}

@router.get("/{template_id}")
async def get_template(template_id: str):
    """Get specific template details"""
    if template_id not in TEMPLATES:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return TEMPLATES[template_id]

@router.get("/categories")
async def get_categories():
    """Get all template categories"""
    categories = list(set(t["category"] for t in TEMPLATES.values()))
    return {"categories": categories}
