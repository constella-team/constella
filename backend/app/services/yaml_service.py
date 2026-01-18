import yaml
import subprocess
import os
from typing import Dict, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class YAMLService:
    """Service for YAML configuration and collection management"""
    
    def __init__(self, config_path: str = None):
        self.config_dir = Path(config_path or "config")
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def validate_yaml(self, yaml_content: str) -> Dict[str, Any]:
        """Validate YAML syntax and structure"""
        try:
            data = yaml.safe_load(yaml_content)
            logger.info("YAML validation successful")
            return {
                "valid": True,
                "data": data,
                "message": "YAML is valid"
            }
        except yaml.YAMLError as e:
            logger.error(f"YAML validation failed: {str(e)}")
            return {
                "valid": False,
                "error": str(e),
                "message": "Invalid YAML syntax"
            }
    
    def save_config(self, filename: str, yaml_content: str) -> str:
        """Save configuration file"""
        config_file = self.config_dir / filename
        try:
            with open(config_file, 'w') as f:
                f.write(yaml_content)
            logger.info(f"Saved config: {config_file}")
            return str(config_file)
        except Exception as e:
            logger.error(f"Failed to save config: {str(e)}")
            raise Exception(f"Failed to save config: {str(e)}")
    
    def generate_collection_yaml(self, collection_name: str, 
                                 config: Dict[str, Any]) -> str:
        """Generate YAML for a collection"""
        collection_config = {
            "collections": {
                collection_name: config
            }
        }
        
        return yaml.dump(collection_config, default_flow_style=False)
    
    def load_config(self, filename: str) -> Dict[str, Any]:
        """Load configuration from file"""
        config_file = self.config_dir / filename
        if not config_file.exists():
            return None
        
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
