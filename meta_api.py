# meta_api.py
import requests
from token_service import get_token_record
from config import GRAPH_API_BASE
from logs import logger

def get_token(token_type='page'):
    rec = get_token_record(token_type)
    if not rec:
        logger.error("No %s token found in DB", token_type)
        return None
    return rec['access_token']

def graph_get(path, params=None, token_type='page'):
    token = get_token(token_type)
    if not token:
        return None
    params = params.copy() if params else {}
    params['access_token'] = token
    url = f"{GRAPH_API_BASE}/{path}"
    try:
        r = requests.get(url, params=params, timeout=30)
        data = r.json()
    except Exception as e:
        logger.exception("Graph GET failed for %s: %s", path, e)
        return None
    if 'error' in data:
        logger.error("Graph API error %s -> %s", path, data['error'])
        return None
    return data