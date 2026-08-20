"""
Sentry integration for error tracking.
"""

import sentry_sdk
from sentry_sdk.integrations.asgi import SentryAsgiMiddleware
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

from app.core.config import settings


def init_sentry():
    """
    Initialize Sentry for error tracking.
    """
    if not settings.SENTRY_DSN:
        return None
    
    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.APP_ENV,
        traces_sample_rate=0.1 if settings.APP_ENV == "production" else 0.5,
        profiles_sample_rate=0.1 if settings.APP_ENV == "production" else 0.5,
        sample_rate=0.1 if settings.APP_ENV == "production" else 0.5,
        integrations=[
            LoggingIntegration(
                level=logging.INFO,
                event_level=logging.ERROR,
            ),
            SqlalchemyIntegration(),
        ],
        release=settings.APP_VERSION,
    )
    
    return sentry_sdk


def capture_exception(error: Exception, context: dict = None):
    """
    Capture an exception in Sentry with optional context.
    """
    import sentry_sdk
    
    if context:
        with sentry_sdk.configure_scope() as scope:
            for key, value in context.items():
                scope.set_context(key, value)
    
    sentry_sdk.capture_exception(error)


def capture_message(message: str, level: str = "info", context: dict = None):
    """
    Capture a message in Sentry.
    """
    import sentry_sdk
    
    if context:
        with sentry_sdk.configure_scope() as scope:
            for key, value in context.items():
                scope.set_context(key, value)
    
    sentry_sdk.capture_message(message, level=level)


def add_breadcrumb(message: str, category: str = "default", data: dict = None):
    """
    Add a breadcrumb to Sentry.
    """
    import sentry_sdk
    
    sentry_sdk.add_breadcrumb(
        message=message,
        category=category,
        data=data or {},
    )


def set_user_context(user_id: str, email: str = None, **kwargs):
    """
    Set user context in Sentry.
    """
    import sentry_sdk
    
    with sentry_sdk.configure_scope() as scope:
        scope.set_user({
            "id": user_id,
            "email": email,
            **kwargs
        })