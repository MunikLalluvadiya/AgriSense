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

from django.core.management import call_command
from django.db import connection

try:
    has_auth = False
    with connection.cursor() as cursor:
        if connection.vendor == 'postgresql':
            cursor.execute("SELECT to_regclass('public.auth_user');")
            res = cursor.fetchone()
            has_auth = bool(res and res[0])
        else:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='auth_user';")
            has_auth = bool(cursor.fetchone())

    if not has_auth:
        print("Supabase missing tables. Running initial migrations...")
        call_command('migrate', interactive=False)
        print("Supabase migrations completed.")

    from django.contrib.auth.models import User
    if not User.objects.filter(username='farmer1').exists():
        User.objects.create_user('farmer1', 'farmer1@example.com', 'Kisan@123')
        print("Default demo user 'farmer1' seeded successfully.")
except Exception as e:
    print(f"Migration check notice: {e}")

app = application
