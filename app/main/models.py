"""Imports every SQLAlchemy model so Base.metadata knows all the tables."""

import app.delivery.infrastructure.persistence.sqlalchemy.models.delivery
import app.notification.infrastructure.persistence.sqlalchemy.models.notification
import app.notification.infrastructure.persistence.sqlalchemy.models.notification_version
import app.user.infrastructure.persistence.sqlalchemy.models.user  # noqa: F401
