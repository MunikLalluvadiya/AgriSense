"""
WSGI entrypoint for Vercel Serverless deployments from repository root.
"""
import os
import sys
from pathlib import Path

# Ensure Django project root is on Python path
REPO_ROOT = Path(__file__).resolve().parent.parent
PROJECT_DIR = REPO_ROOT / 'AgriSense-main' / 'bitnbuild'
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bitnbuild.settings')

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
app = application
