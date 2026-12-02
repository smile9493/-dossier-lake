# research-archive 常用命令（Windows 用 py -3；Linux/Mac 用 python3）
PY ?= py -3
DB ?= research.duckdb

.PHONY: help test etl mcp init plan status clean

help:
	@echo "make test          # 跑单测"
	@echo "make etl D=path/dossier.json C=600177.SH   # 入库(无向量)"
	@echo "make etl-embed D=... C=...                 # 入库(带向量,需TEI)"
	@echo "make mcp           # 启动检索服务 :8790"
	@echo "make status        # 批量进度"
	@echo "make clean         # 删库与缓存"

test:
	$(PY) -m pytest tests/ -v

etl:
	$(PY) etl.py --dossier $(D) --code $(C) --db $(DB) --no-embed

etl-embed:
	$(PY) etl.py --dossier $(D) --code $(C) --db $(DB)

mcp:
	$(PY) research_mcp.py --db $(DB) --host 0.0.0.0 --port 8790

status:
	$(PY) runner.py --db $(DB) status

clean:
	rm -rf research.duckdb research.duckdb.wal __pycache__ .pytest_cache
