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

import sqlite3
from django.core.management import call_command
from django.conf import settings

try:
    db_config = settings.DATABASES.get('default', {})
    db_path = str(db_config.get('NAME', ''))

    if 'sqlite3' in db_config.get('ENGINE', '') and db_path:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='auth_user';")
        has_auth_table = cur.fetchone()
        conn.close()

        if not has_auth_table:
            print("Missing auth_user table in SQLite instance. Running automatic migrations...")
            call_command('migrate', interactive=False)
            print("Automated migrations executed successfully.")
except Exception as e:
    print(f"Auto-migration hook caught exception: {e}")

app = application
