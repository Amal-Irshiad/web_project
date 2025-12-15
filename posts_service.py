# posts_service.py

from meta_api import graph_get
from db import execute, query_dict
from utils import media_path_for
from media_service import download_file
from logs import logger

def sync_posts_for_all_pages(last_hours=24):
    pages = query_dict("SELECT page_id FROM pages")
    for p in pages:
        page_id = p['page_id']
        since = None  # facebook since param sometimes unsupported for posts; filter locally
        data = graph_get(f"{page_id}/posts", params={"fields":"id,message,permalink_url,created_time,full_picture,attachments{media,media_type}"}, token_type='page')
        if not data: continue
        for post in data.get('data', []):
            created = post.get('created_time')
            # optionally filter by last_hours here
            thumbnail = post.get('full_picture')
            media_url = None
            attachments = post.get('attachments', {}).get('data', [])
            if attachments:
                m = attachments[0].get('media', {})
                media_url = m.get('image', {}).get('src') or m.get('source')
            execute("""
                INSERT INTO posts (page_id, post_id, media_type, permalink, thumbnail_url, media_url, created_time)
                VALUES (%s,%s,%s,%s,%s,%s,%s)
                ON DUPLICATE KEY UPDATE thumbnail_url=%s, media_url=%s
            """, (page_id, post['id'], post.get('media_type'), post.get('permalink_url'),
                  thumbnail, media_url, created, thumbnail, media_url))
            # download media optionally
            if media_url:
                dest = media_path_for(page_id, "posts")
                download_file(media_url, dest)
        logger.info("Posts synced for page %s", page_id)
