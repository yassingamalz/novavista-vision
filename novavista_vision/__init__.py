"""NovaVista Vision - Player and Ball Detection, Tracking, and Classification System.

Modular vision pipeline for Egyptian Premier League football video analysis.
Built on SoccerNet framework, integrating with NovaVista Atlas for calibration.
"""

__version__ = "1.0.0"
__author__ = "NovaVista Team"

from novavista_vision.detection import PlayerDetector, BallDetector
from novavista_vision.tracking import PlayerTracker, BallTracker
from novavista_vision.classification import TeamClassifier
from novavista_vision.integration import load_atlas_calibration, map_to_field

__all__ = [
    "PlayerDetector",
    "BallDetector",
    "PlayerTracker",
    "BallTracker",
    "TeamClassifier",
    "load_atlas_calibration",
    "map_to_field",
]
