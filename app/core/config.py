from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    CONFIG_DIR: Path = BASE_DIR / "config"
    REPORT_DIR: Path = BASE_DIR / "reports"
    SAVE_DIR: Path = BASE_DIR / "saves"
    DB_PATH: Path = BASE_DIR / "mapping.db"
    ALLOWED_EXT: str = ".csv,.xlsx,.json"

    # S3
    S3_ENDPOINT: str | None = None
    S3_REGION: str = "ru-central1"
    S3_BUCKET: str | None = None
    S3_KEY: str | None = None
    S3_SECRET: str | None = None

    # External API
    SENDER_ENDPOINT: str = "https://api.partner.com/v1/upload"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("UPLOAD_DIR", "CONFIG_DIR", "REPORT_DIR", "SAVE_DIR", "DB_PATH", mode="before")
    @classmethod
    def resolve_path(cls, value: str | Path) -> Path:
        path = Path(value).expanduser()
        return path if path.is_absolute() else BASE_DIR / path

    @property
    def allowed_extensions(self) -> frozenset[str]:
        return frozenset(
            extension if extension.startswith(".") else f".{extension}"
            for raw_extension in self.ALLOWED_EXT.split(",")
            if (extension := raw_extension.strip().lower())
        )


settings = Settings()
