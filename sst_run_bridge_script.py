import os
import subprocess
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

load_dotenv()

host = os.getenv("PGHOST")
port = os.getenv("PGPORT")
user = os.getenv("PGUSER")
password = os.getenv("PGPASSWORD")
dbname = os.getenv("PGDATABASE")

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

# Function queries to run
queries_1 = ["""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 1,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
    """,
    """
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 1,    run_ps_license_bridge := 0
    );
    """
    ]
queries_2 = [
"""
select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 1
    );
""",
"""
        select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 1,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
""",
"""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 1,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
""",
"""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 1,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
""",
"""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 1,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
""",
"""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 1,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
""",
"""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 1,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
""",
"""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 1,    run_eol_bridge := 0,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
""",
"""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 1,         run_services_bridge := 0,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
""",
"""
    select sandbox_tmjs.sp_populate_sst_customer_product_bridges
    (
        refresh_all_snapshots := 1, snapshot_date_from := null, snapshot_date_to := null,
        run_non_ai_core_bridge := 0,  run_non_core_bridge := 0,      run_ai_bridge := 0,          run_non_ai_bridge := 0,
        run_core_bridge := 0,         run_total_bridge := 0,         run_software_bridge := 0,    run_eol_bridge := 0,         run_services_bridge := 1,
        run_pg_bridge := 0,            run_pg_license_bridge := 0,    run_ps_license_bridge := 0
    );
"""
]
print(f"Starting Product bridges {datetime.now()}")
# Run first 2 in parallel
with ThreadPoolExecutor(max_workers=len(queries_1)) as executor:
    futures = [
        executor.submit(run_postgres_function, host, port, dbname, user, password, q)
        for q in queries_1
    ]
    for future in as_completed(futures):
        print(future.result())
print(f"Product Bridge Thread Pool Run Successful at {datetime.now()}")
print("\n")

print(f"Starting Customer bridges {datetime.now()}")

# Run next 3 in parallel
with ThreadPoolExecutor(max_workers=len(queries_2)) as executor:
    futures = [
        executor.submit(run_postgres_function, host, port, dbname, user, password, q)
        for q in queries_2
    ]
    for future in as_completed(futures):
        print(future.result())
print(f"Customer Bridge Thread Pool Run Successful at {datetime.now()}")
print("\n")
print(f"All Bridges Run Successful")
print("\n")

# nohup python run_bridge_script.py > log.log 2>&1 &
# or
# screen -S myscript
# python run_bridge_script.py > log.log 2>&1
# Detach from screen: Press Ctrl+A then D
# Reattach later: screen -r myscript

