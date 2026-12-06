#!/usr/bin/env bash
# Exit on error
set -o errexit

# Install dependencies
pip install -r requirements.txt

# Convert static asset files
python manage.py collectstatic --no-input

# Run database migrations
python manage.py migrate

# Seed database with resume data
python manage.py seed_data