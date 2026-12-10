from pydantic_settings import BaseSettings,SettingsConfigDict
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent /".env")
class Setting(BaseSettings):
    DATABASE_URL:str
    SECRET_KEY:str
    ALGORITHM:str="HS256"
    ACCESS_TOKEN_EXP_TIME:int=30

    model_config = SettingsConfigDict(env_file=".env")

settings=Setting()