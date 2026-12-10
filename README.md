# E-commerce Big Data Pipeline (ClickHouse)

## Goal
Build a mini big data pipeline: generate synthetic e-commerce events, store them in
ClickHouse (column-oriented database), compute KPIs with SQL, and display them in a
Streamlit dashboard.

## Architecture
CSV (data/events.csv) -> ClickHouse table `shop.events` -> SQL KPI tables `shop.kpi_*` -> Streamlit dashboard

## Prerequisites
- Git + Git Bash
- Python 3.10 to 3.12
- Docker Desktop (running)
- 4 GB of free RAM

## Reproduce the project

```bash
git clone <repository-url>
cd ClickHouse
python -m venv .venv
source .venv/Scripts/activate   # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python run_all.py 500000
```

`run_all.py` starts ClickHouse, runs every step, then opens the dashboard at
http://localhost:8501. Press Ctrl+C to stop the dashboard, and
`docker compose down` to stop ClickHouse.

## Project structure
- `docker-compose.yml`: starts ClickHouse
- `scripts/generate_data.py`: generates `data/events.csv`
- `scripts/ingest.py`: creates the table and loads the CSV
- `scripts/queries.py`: aggregations, projection, benchmark
- `run_all.py`: runs the whole project, dashboard included
- `scripts/run_all.sh`: runs the pipeline without the dashboard (Git Bash)
- `sql_jobs/kpis.py`: computes the KPI tables with SQL
- `sql_jobs/compare.py`: ClickHouse vs pandas timing
- `dashboard/app.py`: Streamlit dashboard

## Authors
- Person 1: data and storage
- Person 2: processing
- Person 3: infrastructure and dashboard
