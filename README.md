# msecurity-backend
This repository for msecurity backend part

## Installation

### Clone repository

```
git clone https://github.com/MSecDevOps/msecurity-backend.git
```

### Up project

<details>
<summary>via runserver locally</summary>

#### 1) Create env file .env.local (Ready template: .env.example)

```
cp source/.env.example source/.env.local
```

#### 2) Create venv and install packages via poetry
```
python -m venv venv
source ./venv/bin/activate
pip install poetry
cd source && poetry install --no-root
```

#### 3) Run server

```
python manage.py runserver
```


#### Enable pre-commit hooks
```
pre-commit install
```
