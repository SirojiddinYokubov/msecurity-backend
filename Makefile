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
	cd source && poetry install
test:
	cd source && pytest
