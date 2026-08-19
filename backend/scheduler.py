# scheduler.py
import schedule
import time
from daily_d2c_crawler import run_daily_crawl

print("=== Fashion Harvester Scheduler Started ===")
print("Scheduled to crawl all D2C brands daily at 02:00 AM.")

# Run once immediately on startup to ensure database is fresh
run_daily_crawl()

# Schedule to run every night at 2:00 AM
schedule.every().day.at("02:00").do(run_daily_crawl)

while True:
    schedule.run_pending()
    time.sleep(60)