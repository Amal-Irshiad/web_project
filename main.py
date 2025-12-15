# main.py
from logs import logger
from scheduler import start
from token_service import ensure_tokens_fresh

if __name__ == "__main__":
    logger.info("Starting meta collector")
    ensure_tokens_fresh()
    start()
    try:
        import time
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Stopped by user")
