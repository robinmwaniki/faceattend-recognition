from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    environment: str = "local"
    log_level: str = "INFO"
    service_name: str = "faceattend-recognition"

    attendance_challenge_public_key: str | None = None
    attendance_challenge_key_id: str | None = None
    recognition_assertion_private_key: str | None = None
    recognition_assertion_key_id: str | None = None
    recognition_allowed_model_versions: str = ""

    @property
    def allowed_model_versions(self) -> frozenset[str]:
        return frozenset(
            version.strip()
            for version in self.recognition_allowed_model_versions.split(",")
            if version.strip()
        )

    model_config = SettingsConfigDict(
        env_prefix="FACEATTEND_",
        env_file=".env",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
