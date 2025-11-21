import os
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_ROOT: Path = Path(__file__).parent.resolve()
    DATA_DIR: Path = PROJECT_ROOT / "data"
    DB_PATH: Path = DATA_DIR / "dyson_reviews.duckdb"
    
    # Data Generation Settings
    MOCK_DATA_MONTHS: int = 6
    MOCK_DATA_SIZE: int = 1000  # Number of reviews to generate per run for testing

    class Config:
        env_file = ".env"

settings = Settings()

# Ensure data directory exists
os.makedirs(settings.DATA_DIR, exist_ok=True)
