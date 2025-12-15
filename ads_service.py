# ads_service.py

from meta_api import graph_get
from db import execute, query_dict
from datetime import datetime, timedelta
from logs import logger


# =====================================================
# Ad Accounts
# =====================================================

def sync_ad_accounts():
    logger.info("Starting ad accounts sync")

    data = graph_get(
        "me/adaccounts",
        params={
            "fields": ",".join([
                "id",
                "name",
                "currency",
                "balance",
                "amount_spent",
                "next_bill_date",
                "last_bill_date",
                "spend_cap",
                "timezone_name",
                "account_status",
                "is_prepay",
                "disable_reason",
                "owner",
                "business",
                "created_time"
            ])
        },
        token_type="user"
    )

    if not data or "data" not in data:
        logger.warning("No ad accounts returned")
        return

    for acc in data["data"]:
        execute("""
            INSERT INTO ad_accounts (
                ad_account,
                name,
                currency,
                balance,
                amount_spent,
                next_bill_date,
                last_bill_date,
                spend_cap,
                timezone,
                account_status,
                is_prepay,
                disable_reason,
                owner,
                business_id,
                created_time
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
                name=VALUES(name),
                currency=VALUES(currency),
                balance=VALUES(balance),
                amount_spent=VALUES(amount_spent),
                next_bill_date=VALUES(next_bill_date),
                last_bill_date=VALUES(last_bill_date),
                spend_cap=VALUES(spend_cap),
                timezone=VALUES(timezone),
                account_status=VALUES(account_status),
                is_prepay=VALUES(is_prepay),
                disable_reason=VALUES(disable_reason),
                owner=VALUES(owner),
                business_id=VALUES(business_id),
                created_time=VALUES(created_time)
        """, (
            acc.get("id"),
            acc.get("name"),
            acc.get("currency"),
            acc.get("balance"),
            acc.get("amount_spent"),
            acc.get("next_bill_date"),
            acc.get("last_bill_date"),
            acc.get("spend_cap"),
            acc.get("timezone_name"),
            acc.get("account_status"),
            acc.get("is_prepay"),
            acc.get("disable_reason"),
            acc.get("owner"),
            acc.get("business", {}).get("id") if acc.get("business") else None,
            acc.get("created_time")
        ))

    logger.info("Ad accounts sync done")


# =====================================================
# Campaigns
# =====================================================

def sync_campaigns_for_all_accounts():
    rows = query_dict("SELECT ad_account FROM ad_accounts")
    for r in rows:
        sync_campaigns_for_account(r["ad_account"])


def sync_campaigns_for_account(ad_account_id):
    data = graph_get(
        f"{ad_account_id}/campaigns",
        params={"fields": "id,name,status,objective,start_time,end_time"},
        token_type="user"
    )

    if not data:
        return

    for c in data.get("data", []):
        execute("""
            INSERT INTO campaigns (
                campaign_id,
                ad_account_id,
                name,
                status,
                objective,
                start_time,
                end_time
            ) VALUES (%s,%s,%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
                name=VALUES(name),
                status=VALUES(status)
        """, (
            c.get("id"),
            ad_account_id,
            c.get("name"),
            c.get("status"),
            c.get("objective"),
            c.get("start_time"),
            c.get("end_time")
        ))

    logger.info(f"Campaigns synced for account {ad_account_id}")


# =====================================================
# Ad Sets
# =====================================================

def sync_adsets_for_all_campaigns():
    rows = query_dict("SELECT campaign_id FROM campaigns")
    for r in rows:
        sync_adsets_for_campaign(r["campaign_id"])


def sync_adsets_for_campaign(campaign_id):
    data = graph_get(
        f"{campaign_id}/adsets",
        params={"fields": "id,name,status,daily_budget,start_time,end_time"},
        token_type="user"
    )

    if not data:
        return

    for a in data.get("data", []):
        execute("""
            INSERT INTO adsets (
                adset_id,
                campaign_id,
                name,
                status,
                daily_budget,
                start_time,
                end_time
            ) VALUES (%s,%s,%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
                name=VALUES(name),
                status=VALUES(status)
        """, (
            a.get("id"),
            campaign_id,
            a.get("name"),
            a.get("status"),
            a.get("daily_budget"),
            a.get("start_time"),
            a.get("end_time")
        ))

    logger.info(f"Ad sets synced for campaign {campaign_id}")


# =====================================================
# Ads
# =====================================================

def sync_ads_for_all_adsets():
    rows = query_dict("SELECT adset_id FROM adsets")
    for r in rows:
        sync_ads_for_adset(r["adset_id"])


def sync_ads_for_adset(adset_id):
    data = graph_get(
        f"{adset_id}/ads",
        params={"fields": "id,name,status,adcreatives{thumbnail_url}"},
        token_type="user"
    )

    if not data:
        return

    for ad in data.get("data", []):
        creatives = ad.get("adcreatives", {}).get("data", [])
        thumbnail = creatives[0].get("thumbnail_url") if creatives else None

        execute("""
            INSERT INTO ads (
                ad_id,
                adset_id,
                name,
                status,
                thumbnail_url
            ) VALUES (%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
                name=VALUES(name),
                status=VALUES(status),
                thumbnail_url=VALUES(thumbnail_url)
        """, (
            ad.get("id"),
            adset_id,
            ad.get("name"),
            ad.get("status"),
            thumbnail
        ))

    logger.info(f"Ads synced for adset {adset_id}")


# =====================================================
# Insights (Daily)
# =====================================================

def sync_insights_for_all_ads(days=5):
    rows = query_dict("SELECT ad_id FROM ads")
    for r in rows:
        sync_insights_for_ad(r["ad_id"], days)


def sync_insights_for_ad(ad_id, days=5):
    since = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
    until = datetime.utcnow().strftime("%Y-%m-%d")

    data = graph_get(
        f"{ad_id}/insights",
        params={
            "fields": "spend,impressions,reach",
            "time_range": {"since": since, "until": until},
            "time_increment": 1
        },
        token_type="user"
    )

    if not data or "data" not in data:
        return

    for row in data["data"]:
        execute("""
            INSERT INTO insights_daily (
                ad_id,
                insight_date,
                spend,
                impressions,
                reach
            ) VALUES (%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
                spend=VALUES(spend),
                impressions=VALUES(impressions),
                reach=VALUES(reach)
        """, (
            ad_id,
            row.get("date_start"),
            row.get("spend"),
            row.get("impressions"),
            row.get("reach")
        ))

    logger.info(f"Insights synced for ad {ad_id}")
