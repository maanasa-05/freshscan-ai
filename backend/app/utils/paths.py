import os
from pathlib import Path

# Get project root from backend/app/utils/paths.py -> backend/app/utils -> backend/app -> backend -> root
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = BACKEND_DIR.parent

CONFIG_DIR = PROJECT_ROOT / "config"
MODELS_DIR = PROJECT_ROOT / "models"
