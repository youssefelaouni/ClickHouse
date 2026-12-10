"""Run the whole project: start ClickHouse, run every step, open the dashboard.

Run from the project folder:
    python run_all.py            (500 000 events)
    python run_all.py 1000000    (choose the number of events)

Stop the dashboard with Ctrl+C.
"""
import os
import subprocess
import sys
import time
import urllib.request

# Always work from the project folder, wherever the script is started from
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Number of events to generate
if len(sys.argv) > 1:
    n_events = sys.argv[1]
else:
    n_events = "500000"

python = sys.executable  # the same Python that runs this script (your venv)


def run(title, command):
    """Print a title, run the command, stop everything if it fails."""
    print()
    print("=" * 60)
    print(">>>", title)
    print("=" * 60)
    result = subprocess.run(command)
    if result.returncode != 0:
        sys.exit(f"\n!!! Step failed: {title}. "
                 "Read the error above (is Docker Desktop running?)")


def wait_for_clickhouse():
    """Wait until ClickHouse answers on http://localhost:8123/ping."""
    print(">>> Waiting for ClickHouse...")
    for i in range(60):
        try:
            urllib.request.urlopen("http://localhost:8123/ping")
            print(">>> ClickHouse is ready")
            return
        except OSError:
            time.sleep(1)
    sys.exit("ClickHouse did not start in 60 s. Is Docker Desktop running?")


run("1. Start ClickHouse (Docker)", ["docker", "compose", "up", "-d"])
wait_for_clickhouse()
run("2. Generate the data", [python, "scripts/generate_data.py", n_events])
run("3. Load the data into ClickHouse", [python, "scripts/ingest.py"])
run("4. Queries and benchmark", [python, "scripts/queries.py"])
run("5. Compute the KPI tables", [python, "sql_jobs/kpis.py"])
run("6. Compare pandas and ClickHouse", [python, "sql_jobs/compare.py"])

try:
    run("7. Dashboard on http://localhost:8501 (Ctrl+C to stop)",
        [python, "-m", "streamlit", "run", "dashboard/app.py"])
except KeyboardInterrupt:
    print("\n>>> Dashboard stopped. ClickHouse is still running "
          "(stop it with: docker compose down)")
