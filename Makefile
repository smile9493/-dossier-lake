# dossier-lake 常用命令（Windows 用 py -3；Linux/Mac 用 python3）
PY ?= py -3
DB ?= research.duckdb
GPU = -f docker-compose.yml -f docker-compose.gpu.yml
MCP_URL ?= http://127.0.0.1:8790/mcp
MCP_TOKEN ?=

.PHONY: help test bootstrap up up-cpu down logs etl etl-embed mcp verify status clean skills-zip

help:
	@echo "make bootstrap     # 全新克隆一键首跑（查模型→建库→起容器→健康检查）"
	@echo "make up            # GPU 机器启动（叠加 docker-compose.gpu.yml）"
	@echo "make up-cpu        # 无 GPU 启动（需 TEI_IMAGE=cpu 版）"
	@echo "make test          # 跑单测"
	@echo "make etl D=path/dossier.json C=600177.SH   # 单司入库(无向量)"
	@echo "make etl-embed D=... C=...                 # 单司入库(带向量,需TEI)"
	@echo "make mcp           # 宿主直跑检索服务 :8790"
	@echo "make verify MCP_URL=... MCP_TOKEN=...   # MCP 鉴权与协议自检"
	@echo "make server-push   # 挖完数据：推 DB+dossier 到 admin.wumingaicg.website 并重建容器"
	@echo "make status        # 批量进度"
	@echo "make skills-zip    # 打包 skills/ 为 dist/dossier-lake-skills.zip"
	@echo "make clean         # 删库与缓存"

test:
	$(PY) -m pytest tests/ -v

bootstrap:
	$(PY) scripts/bootstrap.py

up:
	docker compose $(GPU) up -d --build

up-cpu:
	docker compose up -d --build

down:
	docker compose $(GPU) down

logs:
	docker compose $(GPU) logs -f

etl:
	$(PY) etl.py --dossier $(D) --code $(C) --db $(DB) --no-embed

etl-embed:
	$(PY) etl.py --dossier $(D) --code $(C) --db $(DB)

mcp:
	$(PY) research_mcp.py --db $(DB) --host 0.0.0.0 --port 8790

verify:
	$(PY) scripts/verify_mcp.py --url "$(MCP_URL)" --token "$(MCP_TOKEN)"

server-push:
	$(PY) scripts/push_data.py

status:
	$(PY) runner.py --db $(DB) status

skills-zip:
	$(PY) scripts/pack_skills.py

clean:
	rm -rf research.duckdb research.duckdb.wal __pycache__ .pytest_cache
