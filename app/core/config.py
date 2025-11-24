from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./wokelo_blog.db"
    SUPABASE_URL: str
    SUPABASE_KEY: str
    SUPABASE_BUCKET: str = "blog-media"
    EXTERNAL_AUTH_URL: str
    EXTERNAL_AUTH_CLIENT_ID: str
    EXTERNAL_AUTH_CLIENT_SECRET: str

    class Config:
        env_file = ".env"


settings = Settings()