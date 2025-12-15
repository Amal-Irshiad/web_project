# ads_manager.py
from ads_service import sync_ad_accounts, sync_campaigns_for_all_accounts, sync_adsets_for_all_campaigns, sync_ads_for_all_adsets, sync_insights_for_all_ads
from logs import logger

def full_ads_sync():
    logger.info("Start full ads sync")
    sync_ad_accounts()
    sync_campaigns_for_all_accounts()
    sync_adsets_for_all_campaigns()
    sync_ads_for_all_adsets()
    sync_insights_for_all_ads(days=5)
    logger.info("Full ads sync finished")
