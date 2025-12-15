import os
from dotenv import load_dotenv
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "MetaAdsdb")

APP_ID = os.getenv("APP_ID")
APP_SECRET = os.getenv("APP_SECRET")

DEFAULT_USER_TOKEN = os.getenv("DEFAULT_USER_TOKEN")
DEFAULT_PAGE_TOKEN = os.getenv("DEFAULT_PAGE_TOKEN")

INSIGHTS_INTERVAL_MINUTES = int(os.getenv("INSIGHTS_INTERVAL_MINUTES", "60"))
POSTS_INTERVAL_MINUTES = int(os.getenv("POSTS_INTERVAL_MINUTES", "10"))
TOKEN_REFRESH_DAYS = int(os.getenv("TOKEN_REFRESH_DAYS", "55"))

MEDIA_ROOT = os.getenv("MEDIA_ROOT", "./media")

S3_ENABLED = os.getenv("S3_ENABLED", "false").lower() == "true"
S3_BUCKET = os.getenv("S3_BUCKET")
S3_REGION = os.getenv("S3_REGION")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")

FB_API_VERSION = "v21.0"
GRAPH_API_BASE = f"https://graph.facebook.com/{FB_API_VERSION}"