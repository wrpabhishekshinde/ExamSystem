"""
Render workaround: This file exposes the Django WSGI application as 'app'
to satisfy Render's default start command 'gunicorn app:app'.
"""
from examsystem.wsgi import application as app
