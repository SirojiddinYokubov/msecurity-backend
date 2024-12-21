#!/bin/bash

echo "Starting poetry"
poetry install --without dev --no-root
echo "Successfully installed required packages"

if [ "$DB_ENGINE" = "django.db.backends.postgresql" ]; then
  echo "Waiting for postgres..."
  while ! nc -z $DB_HOST $DB_PORT; do
    sleep 0.1
  done
  echo "PostgreSQL started"
fi

echo "Running migrations"
python manage.py migrate
echo "Successfully migrated database"

echo "Creating initial data"
python manage.py initial_data
echo "Successfully created initial data"

#echo "Collecting static files"
#python manage.py collectstatic --no-input
#echo "Successfully collected static files"


echo "Starting server"
uvicorn core.asgi:application --host 0.0.0.0 --port $SVC_PORT --timeout-keep-alive 300
