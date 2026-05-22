import schedule
import time
import os
import sys
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.join(os.path.dirname(__file___), "src"))

from monitor import run_health_check

def main():
    poll_interval = int(os.getenv("POLL_INTERVAL_MINUTES", 30))

    print("=" * 50)
    print("  Workday Integration Health Monitor")
    print("  Powered by Claude AI")
    print("=" * 50)
    print(f"  Polling every {poll_interval} minutes")
    print("  Press CTRL+C to stop")
    print("=" * 50)

    run_health_check()

    schedule.every(poll_interval).minutes.do(run_health_check)

    while True:
        schedule.run_pending()
        time.sleep(60)

if __name___ == "__main__":
    main()