# token_service.py
import requests
from datetime import datetime, timedelta
from db import query_dict, execute
from config import APP_ID, APP_SECRET, TOKEN_REFRESH_DAYS, GRAPH_API_BASE
from logs import logger

FB_OAUTH_URL = f"{GRAPH_API_BASE}/oauth/access_token"

def get_token_record(token_type):
    rows = query_dict("SELECT * FROM tokens WHERE token_type=%s LIMIT 1", (token_type,))
    return rows[0] if rows else None

def upsert_token(token_type, access_token, expires_at=None):
    existing = get_token_record(token_type)
    if existing:
        execute("UPDATE tokens SET access_token=%s, expires_at=%s, updated_at=NOW() WHERE id=%s",
                (access_token, expires_at, existing['id']))
    else:
        execute("INSERT INTO tokens (token_type, access_token, expires_at) VALUES (%s,%s,%s)",
                (token_type, access_token, expires_at))

def renew_user_token():
    rec = get_token_record('user')
    if not rec:
        logger.error("No user token in DB to renew")
        return None
    old = rec['access_token']
    params = {
        "grant_type": "fb_exchange_token",
        "client_id": APP_ID,
        "client_secret": APP_SECRET,
        "fb_exchange_token": old
    }
    r = requests.get(FB_OAUTH_URL, params=params, timeout=30).json()
    if "access_token" not in r:
        logger.error("Failed to renew user token: %s", r)
        return None
    new = r["access_token"]
    expires_at = None
    if "expires_in" in r:
        expires_at = datetime.utcnow() + timedelta(seconds=int(r["expires_in"]))
    else:
        expires_at = datetime.utcnow() + timedelta(days=TOKEN_REFRESH_DAYS)
    upsert_token('user', new, expires_at)
    logger.info("User token renewed (expires_at=%s)", expires_at)
    return new

def renew_page_token():
    # requires fresh user token
    user = get_token_record('user')
    if not user:
        logger.error("No user token to fetch page tokens")
        return None
    url = f"{GRAPH_API_BASE}/me/accounts"
    r = requests.get(url, params={"access_token": user['access_token']}, timeout=30).json()
    if "data" not in r:
        logger.error("Failed to fetch pages list: %s", r)
        return None
    # choose first page token or logic to select specific page
    page = r["data"][0]
    page_token = page.get("access_token")
    expires_at = datetime.utcnow() + timedelta(days=TOKEN_REFRESH_DAYS)
    upsert_token('page', page_token, expires_at)
    logger.info("Page token updated for page_id=%s", page.get("id"))
    return page_token

def ensure_tokens_fresh():
    now = datetime.utcnow()
    for t in ('user','page'):
        rec = get_token_record(t)
        if not rec:
            logger.info("No %s token recorded => attempting to renew", t)
            if t == 'user':
                renew_user_token()
                renew_page_token()
            continue
        if rec.get('expires_at') is None:
            continue
        if rec['expires_at'] <= now + timedelta(days=5):
            logger.info("%s token expiring soon -> renew", t)
            if t == 'user':
                renew_user_token()
                renew_page_token()
            else:
                renew_page_token()
