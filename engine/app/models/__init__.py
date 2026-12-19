"""Svaki model ide u svoj fajl i uvozi se ovde."""
from app.models.user import User  # noqa: F401  (A - Milica)

# C - Jovana
from app.models.fish_species import FishSpecies  # noqa: F401
from app.models.location import Location, location_fish  # noqa: F401
from app.models.rating import Rating  # noqa: F401
from app.models.favorite import Favorite  # noqa: F401


# A - Milica
from app.models.comment import Comment  # noqa: F401
# B - Nina
from app.models.role_request import RoleRequest  # noqa: F401
