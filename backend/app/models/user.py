"""Compatibility imports for the canonical user identity model.

The single ``User`` mapping lives in ``app.modules.identity.models`` so the
``users`` table is defined exactly once on shared metadata.
"""

from app.modules.identity.models import User, UserRole

__all__ = ["User", "UserRole"]
