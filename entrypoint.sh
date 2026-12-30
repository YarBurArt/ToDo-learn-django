#!/bin/sh
set -e

.venv/bin/python muzk/manage.py migrate --noinput

.venv/bin/python muzk/manage.py runserver 0.0.0.0:8000 --noreload &
child=$!
trap 'kill -TERM "$child" 2>/dev/null || true; wait "$child" || true; exit 0' TERM INT
wait "$child"
