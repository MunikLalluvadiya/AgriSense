"""
WSGI entrypoint for Vercel Serverless deployments from repository root.
"""
from bitnbuild.wsgi import application, app

__all__ = ['application', 'app']
