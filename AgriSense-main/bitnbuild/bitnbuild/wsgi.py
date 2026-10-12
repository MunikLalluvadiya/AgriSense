"""
WSGI config for bitnbuild project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bitnbuild.settings')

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
