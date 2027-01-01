"""SQLAlchemy models shared by application modules.

Import every model here so ``Base.metadata`` is complete for Alembic and
schema tooling. ``User`` and ``UserRole`` are re-exported from the identity
module; ``app.models.user`` and ``app.models.refresh_session`` remain valid
import paths.
"""

from app.core.database import Base
from app.models.refresh_session import RefreshSession
from app.modules.cases.models import Case
from app.modules.identity.models import ItemCategory, Trip, User, UserRole, Vehicle

__all__ = [
    "Base",
    "Case",
    "ItemCategory",
    "RefreshSession",
    "Trip",
    "User",
    "UserRole",
    "Vehicle",
]
