from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    POSTGRES_USER: str = 'ims_user'
    POSTGRES_PASSWORD: str = 'ims_pass'
    POSTGRES_DB: str = 'ims_db'
    POSTGRES_HOST: str = 'postgres'
    POSTGRES_PORT: int = 5432
    MONGO_URL: str = 'mongodb://mongo:27017'
    MONGO_DB: str = 'ims_signals'
    REDIS_URL: str = 'redis://redis:6379/0'
    BUFFER_MAX_SIZE: int = 50_000
    RATE_LIMIT_RPS: int = 12_000
    DEBOUNCE_WINDOW_SEC: int = 10
    DEBOUNCE_THRESHOLD: int = 100

    @property
    def POSTGRES_URL(self) -> str:
        return (
            f'postgresql+asyncpg://{self.POSTGRES_USER}:'
            f'{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:'
            f'{self.POSTGRES_PORT}/{self.POSTGRES_DB}'
        )

    class Config:
        env_file = '.env'


settings = Settings()
