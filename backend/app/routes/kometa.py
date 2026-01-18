from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.kometa_service import KometaService

router = APIRouter()

class YAMLValidation(BaseModel):
    yaml_content: str

class KometaRun(BaseModel):
    collections_only: bool = True
    dry_run: bool = False

@router.post("/validate-yaml")
async def validate_yaml(data: YAMLValidation):
    """Validate YAML configuration"""
    try:
        kometa = KometaService()
        result = kometa.validate_yaml(data.yaml_content)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/run")
async def run_kometa(config: KometaRun):
    """Execute Kometa with current configuration"""
    try:
        kometa = KometaService()
        result = kometa.run_kometa(collections_only=config.collections_only)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/config/preview")
async def preview_config():
    """Preview current Kometa configuration"""
    try:
        kometa = KometaService()
        config_file = kometa.config_dir / "config.yml"
        if config_file.exists():
            return {"config": config_file.read_text()}
        return {"config": None, "message": "No configuration file found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
