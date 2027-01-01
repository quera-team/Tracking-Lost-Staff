"""Import every model so that Base.metadata is complete."""

from app.core.database import Base
from app.modules.cases.models import Case
from app.modules.identity.models import ItemCategory, Trip, User, Vehicle

__all__ = ["Base", "Case", "ItemCategory", "Trip", "User", "Vehicle"]
