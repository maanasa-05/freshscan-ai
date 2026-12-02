import yaml
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import List, Dict, Any, Optional

from app.utils.paths import CONFIG_DIR

class Settings(BaseSettings):
    config_data: Dict[str, Any] = {}
    classes_data: Dict[str, Any] = {}
    ripeness_data: Dict[str, Any] = {}

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.load_configs()

    def load_configs(self):
        try:
            with open(CONFIG_DIR / "config.yaml", "r") as f:
                self.config_data = yaml.safe_load(f) or {}
        except Exception:
            self.config_data = {}

        try:
            with open(CONFIG_DIR / "classes.yaml", "r") as f:
                self.classes_data = yaml.safe_load(f) or {}
        except Exception:
            self.classes_data = {}

        try:
            with open(CONFIG_DIR / "ripeness_models.yaml", "r") as f:
                self.ripeness_data = yaml.safe_load(f) or {}
        except Exception:
            self.ripeness_data = {}

    @property
    def confidence_threshold(self) -> float:
        if "classification" in self.config_data and "confidence_threshold" in self.config_data["classification"]:
            return float(self.config_data["classification"]["confidence_threshold"])
        if "inference" in self.config_data and "confidence_threshold" in self.config_data["inference"]:
            return float(self.config_data["inference"]["confidence_threshold"])
        return float(self.config_data.get("confidence_threshold", 0.15))

    @property
    def supported_classes(self) -> List[str]:
        return self.classes_data.get("classes", [
            "apple", "banana", "mango", "orange", "lemon", 
            "strawberry", "watermelon", "papaya", "tomato", 
            "potato", "carrot", "cucumber"
        ])

    @property
    def ripeness_supported(self) -> List[str]:
        return self.ripeness_data.get("supported_classes", ["banana", "mango", "tomato"])

    @property
    def ripeness_stages(self) -> Dict[str, List[str]]:
        return self.ripeness_data.get("stages", {
            "banana": ["green", "semi_ripe", "ripe", "overripe"],
            "mango": ["early_fruit", "premature", "mature", "ripe"],
            "tomato": ["unripe", "turning", "ripe"]
        })

settings = Settings()
