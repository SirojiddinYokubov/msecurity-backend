import os

ENVIRONMENT = os.getenv("ENVIRONMENT", "local")
print("Environment:", ENVIRONMENT)

if ENVIRONMENT in ["local", "test"]:
    from .testing import *  # noqa
else:
    from .live import *  # noqa
