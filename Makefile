PYTHON ?= .venv/bin/python
SCRAPY ?= .venv/bin/scrapy
PYTEST ?= .venv/bin/pytest
SHUB ?= .venv/bin/shub
PROJECT_ID ?= 000000

.PHONY: install test crawl dashboard zyte-login zyte-deploy zyte-run zyte-items

install:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements-dev.txt

test:
	$(PYTEST) -q

crawl:
	$(SCRAPY) crawl opportunities -a data_dir=data

dashboard:
	$(PYTHON) scripts/build_dashboard.py

zyte-login:
	$(SHUB) login

zyte-deploy:
	$(SHUB) deploy $(PROJECT_ID)

zyte-run:
	$(SHUB) schedule $(PROJECT_ID)/opportunities -u 1

zyte-items:
	@echo "Usage: make zyte-items JOB=PROJECT/SPIDER/JOB"
	$(SHUB) items $(JOB) > data/zyte-items.jsonl
	$(PYTHON) scripts/import_zyte_items.py data/zyte-items.jsonl --job-id $(JOB)
	$(PYTHON) scripts/build_dashboard.py
