from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.yaml_service import YAMLService

router = APIRouter()

class YAMLValidation(BaseModel):
    yaml_content: str

class YAMLGenerate(BaseModel):
    collection_name: str
    template_type: str  # "universe", "genre", "streaming", etc.
    config: dict

@router.post("/validate")
async def validate_yaml(data: YAMLValidation):
    """Validate YAML configuration"""
    try:
        yaml_service = YAMLService()
        result = yaml_service.validate_yaml(data.yaml_content)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate")
async def generate_yaml(data: YAMLGenerate):
    """Generate YAML from template"""
    try:
        yaml_service = YAMLService()
        yaml_content = yaml_service.generate_collection_yaml(
            data.collection_name,
            data.config
        )
        return {
            "success": True,
            "yaml": yaml_content
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/save")
async def save_yaml(collection_name: str, yaml_content: str):
    """Save YAML configuration"""
    try:
        yaml_service = YAMLService()
        file_path = yaml_service.save_config(
            f"{collection_name}.yml",
            yaml_content
        )
        return {
            "success": True,
            "file": file_path
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/preview")
async def preview_config():
    """Preview current configuration"""
    try:
        yaml_service = YAMLService()
        config_file = yaml_service.config_dir / "config.yml"
        if config_file.exists():
            return {"config": config_file.read_text()}
        return {"config": None, "message": "No configuration file found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
