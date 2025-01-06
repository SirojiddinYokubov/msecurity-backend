""" Celery configuration file """

import os

from celery import Celery

from .settings import REDIS_URL, TIME_ZONE

# set the default Django settings module for the 'celery' program.
# this is also used in manage.py
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

celery_app = Celery("msecurity_celery")

# Using a string here means the worker don't have to serialize
# the configuration object to child processes.
# - namespace='CELERY' means all celery-related configuration keys
#   should have a `CELERY_` prefix.
celery_app.config_from_object("django.conf:settings", namespace="CELERY")

# Load task modules from all registered Django celery_app configs.
celery_app.autodiscover_tasks()

celery_app.conf.broker_connection_retry_on_startup = True
celery_app.conf.broker_url = REDIS_URL
celery_app.conf.beat_scheduler = "django_celery_beat.schedulers.DatabaseScheduler"
celery_app.conf.result_backend = "django-db"
celery_app.conf.timezone = TIME_ZONE
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]
