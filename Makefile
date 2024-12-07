#!/usr/bin/make
export PYTHONPATH=:$(PWD)/source

help:
	@echo "make"
	@echo "	hello"
	@echo "		print hello world"

hello:
	echo "Hello, World"
run:
	python source/manage.py runserver
env:
	. ./venv/bin/activate
install:
	pip install poetry
	cd source && poetry install --no-root
test:
	cd source && pytest --cov=. --cov-fail-under=90 --cov-branch --cov-report term-missing
lint:
	pylint --rcfile=.pylintrc source/**/*.py --fail-under=9
