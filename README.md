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

#### 2) Create venv and install packages via poetry
```
python -m venv venv
source ./venv/bin/activate

make install
```

#### 3) Run server

```
make run
```


#### Enable pre-commit hooks
```
pre-commit install
```

#### Run tests locally
```
make test
```
