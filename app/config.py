from pydantic import BaseModel
import os

class Settings(BaseModel):
    # App
    APP_NAME: str = "Event Ingestion API"
    ENV: str = os.getenv("ENV", "local")

    # JWT (we'll implement next)
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev-secret-change-me")
    JWT_ALG: str = os.getenv("JWT_ALG", "HS256")

    # Redis (rate limiter will use this)
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))

    # Kafka (later)
    KAFKA_BOOTSTRAP: str = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
    KAFKA_TOPIC: str = os.getenv("KAFKA_TOPIC", "events.v1")


settings = Settings()
