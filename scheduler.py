# scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from logs import logger
from token_service import ensure_tokens_fresh
from posts_service import sync_posts_for_all_pages
from ads_manager import full_ads_sync
from config import INSIGHTS_INTERVAL_MINUTES, POSTS_INTERVAL_MINUTES

sched = BackgroundScheduler()

def start():
    logger.info("Starting scheduler")
    # refresh tokens daily
    sched.add_job(ensure_tokens_fresh, 'interval', days=1, id='token_refresh')
    # posts job
    sched.add_job(sync_posts_for_all_pages, 'interval', minutes=POSTS_INTERVAL_MINUTES, id='sync_posts')
    # full ads sync
    sched.add_job(full_ads_sync, 'interval', minutes=INSIGHTS_INTERVAL_MINUTES, id='sync_ads')
    sched.start()
