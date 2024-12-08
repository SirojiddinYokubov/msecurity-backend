# msecurity-backend
This repository for msecurity backend part

## Installation

### Clone repository

```
git clone https://github.com/MSecDevOps/msecurity-backend.git
```

### Up project

#### 1) Create env file .env.local (Ready template: .env.example)

```
cp source/.env.example source/.env.local
```

#### 2) Create venv and activate it
```
# create virtual environment
python -m venv venv

# activate virtual environment
source ./venv/bin/activate
# or
. ./venv/bin/activate
```

#### 3) Install packages via poetry
```
make install
# or
poetry install --no-root
```

#### 3) Run server

```
make run
# or
python source/manage.py runserver
```


#### Enable pre-commit hooks
```
pre-commit install
```

#### Run pre-commit hooks
```
pre-commit run --all-files
```

#### Run tests locally
```
make test
```

#### Run tests with coverage
```
cd source
pytest --cov=. --cov-fail-under=90 --cov-branch --cov-report term-missing
```

#### Install or update package
```
# add package to specific group
poetry add <package> --group <group>
# for example: poetry add django --group dev

# add package without group
poetry add <package>
```


#### Test and build html coverage report
```
cd source
pytest --cov=. --cov-fail-under=90 --cov-branch --cov-report html --cov-report term-missing

# open source/htmlcov/index.html in your browser
```

#### Run specific test file or function
```
cd source

# run specific file
pytest -v users/tests/admin/test_users_apis.py

# run specific function
pytest -v users/tests/admin/test_users_apis.py::test_user_me
```
