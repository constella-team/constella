import yaml
import subprocess
import os
from typing import Dict, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class KometaService:
    """Service for Kometa YAML configuration and execution"""
    
    def __init__(self, kometa_path: str = None):
        self.kometa_path = kometa_path or os.getenv("KOMETA_PATH", "/opt/kometa")
        self.config_dir = Path("config")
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
    
    def run_kometa(self, collections_only: bool = True) -> Dict[str, Any]:
        """Execute Kometa"""
        try:
            cmd = ["python", f"{self.kometa_path}/kometa.py"]
            
            if collections_only:
                cmd.append("--collections-only")
            
            logger.info(f"Running Kometa: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                cwd=self.kometa_path,
                capture_output=True,
                text=True,
                timeout=600
            )
            
            success = result.returncode == 0
            logger.info(f"Kometa execution {'successful' if success else 'failed'}")
            
            return {
                "success": success,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            logger.error("Kometa execution timeout")
            return {
                "success": False,
                "error": "Execution timeout (10 minutes)"
            }
        except Exception as e:
            logger.error(f"Kometa execution failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
