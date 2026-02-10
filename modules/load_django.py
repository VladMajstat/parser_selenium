import os
import sys
import django

# Add the Django project path and set the settings module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "braincom_project")))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "braincom_project.settings")
django.setup()