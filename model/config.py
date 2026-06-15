import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "recomart_db")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

APP_NAME = os.getenv("APP_NAME", "RecoMart")
APP_ENV = os.getenv("APP_ENV", "development")
APP_MODE = os.getenv("APP_MODE", "development").lower()

_DATASETS_DIR = Path(__file__).resolve().parent / "datasets"
MOCK_DATASET_PATH = _DATASETS_DIR / "mock_retail_dataset.xlsx"
PRODUCTION_DATASET_PATH = _DATASETS_DIR / "Online Retail.xlsx"

DEV_PURCHASE_LIMIT = 100


def get_database_url() -> str:
    return (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )


def is_development_mode() -> bool:
    return APP_MODE == "development"


def is_production_mode() -> bool:
    return APP_MODE == "production"


def get_dataset_path() -> Path:
    if is_development_mode():
        return MOCK_DATASET_PATH
    return PRODUCTION_DATASET_PATH


def get_dev_purchase_limit() -> int | None:
    if is_development_mode():
        return DEV_PURCHASE_LIMIT
    return None
