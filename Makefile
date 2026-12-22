PY := .venv/bin/python
.PHONY: setup up down download pipeline dashboard report test sql all

setup:
	uv venv --python 3.12 .venv
	uv pip install -r requirements.txt

up:
	docker compose up -d

down:
	docker compose down

download:
	$(PY) -m etl.descargar_sbs --desde 2024-01 --hasta 2026-10 --out data/raw/sbs

pipeline:
	$(PY) -m etl.run_pipeline --desde 2024-01 --hasta 2026-10

dashboard:
	$(PY) -m dashboards.generar_dashboard

report:
	$(PY) -m reports.generar_informe

test:
	$(PY) -m pytest -q

sql:
	docker exec -it cartera-mora-sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$${MSSQL_PASSWORD:-CarteraMora2026!}" -C -d CarteraMoraDW -i /dev/stdin < sql/queries/validaciones.sql

all: up pipeline test
