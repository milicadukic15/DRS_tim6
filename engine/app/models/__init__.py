"""Svaki model ide u svoj fajl i uvozi se ovde, npr:

from app.models.user import User            # A - Milica
from app.models.location import Location    # C - Jovana
"""
# C - Jovana
from app.models.fish_species import FishSpecies  # noqa: F401
from app.models.location import Location, location_fish  # noqa: F401