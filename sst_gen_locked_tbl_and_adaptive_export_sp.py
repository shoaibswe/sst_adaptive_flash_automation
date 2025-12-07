import os
import subprocess
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from dateutil.relativedelta import relativedelta

load_dotenv()

host = os.getenv("PGHOST")
port = os.getenv("PGPORT")
user = os.getenv("PGUSER")
password = os.getenv("PGPASSWORD")
dbname = os.getenv("PGDATABASE")

# Generate migration_param as YYMMDD_HHMM of current UTC time
migration_param = datetime.now(timezone.utc).strftime('%y%m%d_%H%M')

def run_postgres_function(host, port, dbname, user, password, function_query):
    try:
        command = [
            "psql",
            f"-h{host}",
            f"-p{port}",
            f"-d{dbname}",
            f"-U{user}",
            "-c", function_query
        ]
        env = {"PGPASSWORD": password, **dict(**subprocess.os.environ)}
        result = subprocess.run(command, env=env, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout
        else:
            return f"Error: {result.stderr}"
    except Exception as e:
        return f"Exception: {e}"

# TEST MODE - Main logic commented out for master script testing
print("="*60)
print("TEST MODE: sst_gen_locked_tbl_and_adaptive_export_sp.py")
print(f"Started at: {datetime.now(datetime.UTC)}")
print(f"Migration parameter: {migration_param}")
print("\nSimulating locked tables generation...")
import time
time.sleep(2)

# Print sample locked tables
print("\n" + "="*60)
print(f"Sample LOCKED TABLES (migration_param: {migration_param})")
print("="*60)
sample_tables = [
    f"ufdm_archive.spider_man_tmjs_lcoked_{migration_param}",
    f"ufdm_archive.monthly_metrics_tmjs_lcoked_{migration_param}",
    f"ufdm_archive.arr_tmjs_lcoked_{migration_param}"
]
for table in sample_tables:
    print(f"  - {table}")
print("  ... (17 more tables)")
print("="*60)

# Calculate last day of previous month
today = datetime.now()
first_day_current_month = today.replace(day=1)
last_day_previous_month = (first_day_current_month - relativedelta(days=1)).strftime('%Y-%m-%d')

print(f"\nSimulating adaptive exports...")
print(f"Date range: 2019-01-01 to {last_day_previous_month}")
time.sleep(2)
print(f"\nLocked tables and adaptive exports completed")
print(f"Finished at: {datetime.now(datetime.UTC)}")
print("="*60)
print("\n")

# nohup python run_bridge_script.py > log.log 2>&1 &
# or
# screen -S myscript
# python run_bridge_script.py > log.log 2>&1
# Detach from screen: Press Ctrl+A then D
# Reattach later: screen -r myscript

