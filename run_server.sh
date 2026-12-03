#!/bin/bash

# Navigate to the project directory
cd "$(dirname "$0")/inventorySite"

# Run the Django development server using the virtual environment's Python
../inventoryvenv/bin/python3 manage.py runserver 0.0.0.0:8080
