"""Integration with NovaVista Atlas for calibration and coordinate mapping."""

from novavista_vision.integration.atlas_loader import load_atlas_calibration
from novavista_vision.integration.coordinate_mapper import map_to_field, get_foot_position

__all__ = ["load_atlas_calibration", "map_to_field", "get_foot_position"]
