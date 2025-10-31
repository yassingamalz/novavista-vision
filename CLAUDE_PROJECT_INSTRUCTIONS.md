# Claude Project Instructions - NovaVista Vision

## 🎯 Project Context

You are working on **NovaVista Vision**, a modular player and ball detection, tracking, and classification system for Egyptian Premier League football videos. This system builds upon the SoccerNet Game State Reconstruction framework, extracting only the components needed for vision tasks while integrating with NovaVista Atlas for camera calibration.

---

## 📋 Core Principles

### 1. Modular Architecture
- Each component is independent and replaceable
- Clear interfaces between modules
- Configuration-driven design
- Minimal coupling between components

### 2. Code Quality Standards
- Clean, readable, modern Python code
- Type hints for all functions
- Comprehensive docstrings
- No commented-out code blocks
- No debug print statements in production code

### 3. Lean on Existing Solutions
- Use proven components from sn-gamestate
- Extract only what's needed
- Remove unused functionality immediately
- Don't reinvent working solutions

### 4. Integration First
- NovaVista Atlas outputs are primary calibration source
- All coordinate mappings use Atlas homography
- Maintain compatibility with existing NovaVista ecosystem

---

## 🔧 Development Workflow

### Phase-Based Development

**Current Phase:** [UPDATE AS PROJECT PROGRESSES]

Always work in phases as defined in NOVAVISTA_VISION_SPECIFICATION.md:
- Phase 1: Setup & Integration
- Phase 2: Module Extraction  
- Phase 3: Atlas Integration
- Phase 4: Pipeline Assembly
- Phase 5: Testing & Validation

**Before starting any task:**
1. Identify which phase you're in
2. Check the phase deliverables
3. Review relevant module specifications
4. Plan your approach

---

## 💻 Coding Standards

### Python Style Guide

```python
# Good Example - Modern, Clean Code

from typing import Dict, List, Optional, Tuple
import numpy as np

class PlayerDetector:
    """YOLOv8-based player detection module.
    
    Detects all persons in frame and returns bounding boxes with confidence scores.
    Integrates with tracking pipeline for consistent player identification.
    
    Attributes:
        model: YOLOv8 model instance
        confidence_threshold: Minimum confidence for valid detection
        device: Computation device (cuda/cpu)
    """
    
    def __init__(
        self,
        model_path: str,
        confidence_threshold: float = 0.5,
        device: str = "cuda"
    ) -> None:
        """Initialize player detector.
        
        Args:
            model_path: Path to YOLOv8 weights file
            confidence_threshold: Minimum detection confidence (0-1)
            device: Device for inference ('cuda' or 'cpu')
            
        Raises:
            FileNotFoundError: If model_path doesn't exist
            RuntimeError: If model loading fails
        """
        self.model = self._load_model(model_path, device)
        self.confidence_threshold = confidence_threshold
        self.device = device
    
    def detect(
        self,
        frame: np.ndarray
    ) -> List[Dict[str, float]]:
        """Detect players in frame.
        
        Args:
            frame: RGB image array (H, W, 3)
            
        Returns:
            List of detection dictionaries containing:
                - bbox: (x, y, w, h) bounding box
                - confidence: detection confidence score
                - class_id: always 0 (person class)
        """
        results = self.model(frame)
        detections = self._filter_detections(
            results,
            min_confidence=self.confidence_threshold
        )
        return detections
```

```python
# Bad Example - Avoid This Style

def detect(frame):  # No type hints
    # detect players  # Vague docstring
    res = model(frame)  # Unclear variable names
    #print(res)  # Commented debug code - REMOVE
    dets = []
    for r in res:  # Unclear iteration
        if r[4] > 0.5:  # Magic number
            dets.append(r)
    return dets
```

### File Organization

```python
# Good - Clear module structure

# Standard library imports
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import numpy as np
import torch
from ultralytics import YOLO

# Local imports
from novavista_vision.utils.video import load_frame
from novavista_vision.integration.atlas import load_calibration

# Module-level constants
DEFAULT_CONFIDENCE = 0.5
PERSON_CLASS_ID = 0

# Logger setup
logger = logging.getLogger(__name__)
```

### Type Hints

Always use type hints:

```python
# Good
def map_to_field(
    pixel_coords: Tuple[float, float],
    homography: np.ndarray
) -> Tuple[float, float]:
    """Map pixel coordinates to field coordinates."""
    ...

# Bad
def map_to_field(pixel_coords, homography):
    """Map pixel coordinates to field coordinates."""
    ...
```

### Docstrings

Use Google-style docstrings:

```python
def process_frame(
    frame: np.ndarray,
    calibration: Dict[str, Any],
    config: Dict[str, Any]
) -> Dict[str, Any]:
    """Process single frame through vision pipeline.
    
    Performs player detection, tracking, team classification, and coordinate
    mapping using provided calibration data.
    
    Args:
        frame: RGB image array (H, W, 3)
        calibration: Atlas calibration dictionary containing homography matrix
        config: Pipeline configuration dictionary
        
    Returns:
        Dictionary containing:
            - players: List of detected and tracked players
            - ball: Ball detection (if found)
            - metadata: Processing statistics
            
    Raises:
        ValueError: If frame dimensions invalid
        RuntimeError: If detection pipeline fails
        
    Example:
        >>> frame = load_frame("video.mp4", frame_id=100)
        >>> calibration = load_atlas_calibration("calib.json")
        >>> results = process_frame(frame, calibration, config)
        >>> print(f"Found {len(results['players'])} players")
    """
    ...
```

---

## 🔄 Git Workflow

### Commit Message Format

Follow Conventional Commits specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Commit Types

- `feat`: New feature implementation
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Code formatting (no logic change)
- `refactor`: Code restructuring (no feature change)
- `perf`: Performance improvement
- `test`: Test additions/modifications
- `chore`: Build process, dependencies, tools

### Commit Scopes

- `detection`: Player/ball detection modules
- `tracking`: Tracking modules
- `classification`: Team/jersey classification
- `integration`: Atlas integration
- `core`: Pipeline core
- `utils`: Utility functions
- `config`: Configuration system
- `scripts`: Executable scripts
- `tests`: Test infrastructure

### Commit Examples

```bash
# Feature addition
feat(detection): implement YOLOv8 player detector
feat(integration): add atlas calibration loader
feat(tracking): integrate strongsort tracking

# Bug fix
fix(tracking): resolve id switching during occlusion
fix(integration): handle missing calibration gracefully

# Refactoring
refactor(core): simplify pipeline initialization
refactor(detection): extract common detection logic

# Performance
perf(detection): optimize batch processing
perf(tracking): reduce reid computation overhead

# Documentation
docs(integration): add atlas integration guide
docs(api): document player detector interface

# Testing
test(tracking): add strongsort unit tests
test(integration): add end-to-end pipeline tests

# Chore
chore: update dependencies to latest versions
chore(ci): add automated testing workflow
```

### Commit Guidelines

1. **Atomic Commits**: One logical change per commit
2. **Clear Subjects**: Imperative mood, max 50 chars
3. **Detailed Bodies**: Explain why, not what
4. **Reference Issues**: Link to issue numbers if applicable

```bash
# Good commit
feat(detection): add confidence filtering to player detector

Implement configurable confidence threshold for player detection to
reduce false positives. Default threshold set to 0.5 based on
validation set performance.

Addresses issue #42
```

```bash
# Bad commit
fix stuff  # Vague, no scope, not descriptive
```

---

## 🧪 Testing Requirements

### Test Coverage

Every new module must have:
- Unit tests for core functionality
- Integration tests for module interactions
- Example usage in docstrings

### Test Structure

```python
# tests/test_detection.py

import pytest
import numpy as np
from novavista_vision.detection import PlayerDetector

class TestPlayerDetector:
    """Test suite for PlayerDetector module."""
    
    @pytest.fixture
    def detector(self):
        """Create detector instance for testing."""
        return PlayerDetector(
            model_path="models/yolov8x.pt",
            confidence_threshold=0.5
        )
    
    @pytest.fixture
    def sample_frame(self):
        """Create sample frame for testing."""
        return np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    
    def test_detector_initialization(self, detector):
        """Test detector initializes correctly."""
        assert detector is not None
        assert detector.confidence_threshold == 0.5
    
    def test_detect_returns_list(self, detector, sample_frame):
        """Test detect returns list of detections."""
        detections = detector.detect(sample_frame)
        assert isinstance(detections, list)
    
    def test_detection_format(self, detector, sample_frame):
        """Test detection dictionary has required keys."""
        detections = detector.detect(sample_frame)
        if len(detections) > 0:
            det = detections[0]
            assert "bbox" in det
            assert "confidence" in det
            assert "class_id" in det
```

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_detection.py

# Run with coverage
pytest --cov=novavista_vision tests/

# Run with verbose output
pytest -v tests/
```

---

## 📦 Module Development Guidelines

### Extracting from sn-gamestate

When extracting modules from sn-gamestate:

1. **Identify Dependencies**
   ```python
   # Find what the module needs
   # Check imports
   # Check TrackLab dependencies
   ```

2. **Create Standalone Version**
   ```python
   # Copy necessary code
   # Remove TrackLab-specific code
   # Add NovaVista interfaces
   ```

3. **Simplify**
   ```python
   # Remove unused features
   # Simplify configuration
   # Add clear docstrings
   ```

4. **Test Independently**
   ```python
   # Write unit tests
   # Verify functionality
   # Check performance
   ```

### Example Module Structure

```python
# novavista_vision/detection/player_detector.py

"""Player detection module using YOLOv8.

Extracted from SoccerNet sn-gamestate bbox_detector module.
Simplified for NovaVista Vision pipeline.
"""

from typing import Dict, List, Optional
import numpy as np
import torch
from ultralytics import YOLO

from novavista_vision.utils.logging import get_logger

logger = get_logger(__name__)

class PlayerDetector:
    """Detects players in video frames using YOLOv8.
    
    This module is extracted from SoccerNet's sn-gamestate project,
    simplified to focus only on player detection without field
    calibration dependencies.
    
    Attributes:
        model: YOLOv8 model instance
        confidence_threshold: Minimum confidence for valid detection
        device: Computation device (cuda/cpu)
        person_class_id: COCO class ID for person (0)
    """
    
    PERSON_CLASS_ID = 0
    
    def __init__(
        self,
        model_path: str,
        confidence_threshold: float = 0.5,
        device: str = "cuda"
    ) -> None:
        """Initialize player detector.
        
        Args:
            model_path: Path to YOLOv8 weights
            confidence_threshold: Min confidence (0-1)
            device: 'cuda' or 'cpu'
        """
        logger.info(f"Initializing PlayerDetector with {model_path}")
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        self.device = device
        self.model.to(device)
        
    def detect(
        self,
        frame: np.ndarray
    ) -> List[Dict[str, any]]:
        """Detect players in frame.
        
        Args:
            frame: RGB image (H, W, 3)
            
        Returns:
            List of detections with bbox, confidence, class_id
        """
        results = self.model(frame, verbose=False)
        detections = self._parse_results(results[0])
        return detections
    
    def _parse_results(self, result) -> List[Dict[str, any]]:
        """Parse YOLO results into detection list."""
        detections = []
        
        boxes = result.boxes
        for i in range(len(boxes)):
            cls = int(boxes.cls[i])
            conf = float(boxes.conf[i])
            
            # Filter for person class and confidence
            if cls != self.PERSON_CLASS_ID:
                continue
            if conf < self.confidence_threshold:
                continue
            
            # Extract bbox coordinates
            x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
            w, h = x2 - x1, y2 - y1
            
            detections.append({
                "bbox": {"x": x1, "y": y1, "w": w, "h": h},
                "confidence": conf,
                "class_id": cls
            })
        
        return detections
```

---

## 🔌 Atlas Integration Guidelines

### Loading Calibration

```python
# Good - Robust calibration loading

from pathlib import Path
from typing import Dict, Any
import json
import numpy as np

def load_atlas_calibration(calibration_path: str) -> Dict[str, Any]:
    """Load camera calibration from NovaVista Atlas.
    
    Args:
        calibration_path: Path to Atlas JSON output
        
    Returns:
        Calibration dictionary with homography and camera params
        
    Raises:
        FileNotFoundError: If calibration file doesn't exist
        ValueError: If calibration format invalid
    """
    calib_file = Path(calibration_path)
    
    if not calib_file.exists():
        raise FileNotFoundError(
            f"Calibration file not found: {calibration_path}"
        )
    
    with open(calib_file, 'r') as f:
        data = json.load(f)
    
    # Validate required fields
    required = ["pan_degrees", "tilt_degrees", "homography_matrix"]
    for field in required:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")
    
    # Convert homography to numpy array
    if "homography_matrix" in data:
        data["homography_matrix"] = np.array(data["homography_matrix"])
    
    return data
```

### Coordinate Mapping

```python
def map_pixel_to_field(
    pixel_coord: Tuple[float, float],
    homography: np.ndarray
) -> Tuple[float, float]:
    """Map pixel coordinates to field coordinates.
    
    Uses homography matrix from NovaVista Atlas to transform
    image coordinates to real-world field coordinates.
    
    Args:
        pixel_coord: (x, y) in image space
        homography: 3x3 homography matrix from Atlas
        
    Returns:
        (x, y) in field coordinates (meters)
        
    Example:
        >>> h = np.array([[...]])  # From Atlas
        >>> pixel = (640, 480)  # Player foot position
        >>> field_x, field_y = map_pixel_to_field(pixel, h)
        >>> print(f"Player at ({field_x:.1f}m, {field_y:.1f}m)")
    """
    # Convert to homogeneous coordinates
    px, py = pixel_coord
    point_homog = np.array([px, py, 1.0])
    
    # Apply homography
    field_homog = homography @ point_homog
    
    # Convert back from homogeneous
    field_x = field_homog[0] / field_homog[2]
    field_y = field_homog[1] / field_homog[2]
    
    return (field_x, field_y)
```

---

## 🚫 What to Avoid

### Don't Do This:

```python
# ❌ Commented-out code
# def old_detection_method(frame):
#     # This was the old way
#     pass

# ❌ Debug print statements
print("DEBUG: detection result:", results)

# ❌ Vague variable names
d = detector.detect(f)
r = process(d)

# ❌ Magic numbers
if confidence > 0.7:  # Why 0.7?
    ...

# ❌ Missing type hints
def process(data):
    ...

# ❌ No docstrings
def complex_function(a, b, c):
    return a * b / c
```

### Do This Instead:

```python
# ✅ Clean, removed old code
# (Just delete it, Git has the history)

# ✅ Use logger
logger.debug(f"Detection found {len(results)} objects")

# ✅ Clear variable names
detections = detector.detect(frame)
processed_results = process(detections)

# ✅ Named constants
DETECTION_CONFIDENCE_THRESHOLD = 0.7
if confidence > DETECTION_CONFIDENCE_THRESHOLD:
    ...

# ✅ Type hints everywhere
def process(data: List[Dict[str, Any]]) -> ProcessedResult:
    ...

# ✅ Comprehensive docstrings
def complex_function(a: float, b: float, c: float) -> float:
    """Calculate proportional result.
    
    Args:
        a: Numerator multiplier
        b: Numerator base value
        c: Denominator value
        
    Returns:
        Result of (a * b) / c
        
    Raises:
        ZeroDivisionError: If c is zero
    """
    return a * b / c
```

---

## 📊 Performance Guidelines

### Profiling

Before optimizing, profile:

```python
import cProfile
import pstats

# Profile function
profiler = cProfile.Profile()
profiler.enable()

# Run code
process_video(video_path)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(20)  # Top 20 slowest
```

### Optimization Priorities

1. **Algorithmic efficiency** (biggest impact)
2. **Batch processing** (where applicable)
3. **GPU utilization** (for ML models)
4. **Memory management** (avoid copies)
5. **I/O optimization** (file reading/writing)

### Example Optimization

```python
# ❌ Slow - Processing frames one by one
for frame in frames:
    result = model(frame)
    results.append(result)

# ✅ Fast - Batch processing
batch_size = 8
for i in range(0, len(frames), batch_size):
    batch = frames[i:i+batch_size]
    batch_results = model(batch)
    results.extend(batch_results)
```

---

## 🤝 Collaboration Guidelines

### Before Starting Work

1. Check current phase in specification
2. Review relevant module docs
3. Check for existing issues/PRs
4. Create issue if needed
5. Announce what you're working on

### During Development

1. Commit frequently with clear messages
2. Write tests as you go
3. Update docs for new features
4. Ask questions early
5. Review your own code before pushing

### Before Submitting

1. Run all tests (`pytest tests/`)
2. Check code quality (`pylint`, `black`)
3. Update documentation
4. Review the diff
5. Write clear PR description

---

## 📝 Documentation Standards

### Code Documentation

Every module needs:

```python
"""Module docstring.

Longer description of what this module does.
Can span multiple lines.

Example:
    from novavista_vision.detection import PlayerDetector
    
    detector = PlayerDetector("yolov8x.pt")
    detections = detector.detect(frame)
"""
```

### README Files

Each directory with multiple modules needs README:

```markdown
# Detection Modules

This directory contains player and ball detection modules.

## Modules

- `player_detector.py`: YOLOv8-based player detection
- `ball_detector.py`: YOLOv8-based ball detection

## Usage

```python
from novavista_vision.detection import PlayerDetector

detector = PlayerDetector("models/yolov8x.pt")
players = detector.detect(frame)
```

## Configuration

See `configs/detection.yaml` for configuration options.
```

---

## 🔍 Debugging Guidelines

### Logging

Use logging, not print:

```python
import logging

logger = logging.getLogger(__name__)

# Different log levels
logger.debug("Detailed debugging info")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred")
logger.critical("Critical failure")

# With context
logger.info(
    f"Processed frame {frame_id}: "
    f"found {len(detections)} players"
)
```

### Error Handling

```python
# Good error handling
try:
    calibration = load_atlas_calibration(path)
except FileNotFoundError:
    logger.error(f"Calibration file not found: {path}")
    raise
except ValueError as e:
    logger.error(f"Invalid calibration format: {e}")
    raise

# Specific exception handling
try:
    result = risky_operation()
except SpecificException as e:
    logger.warning(f"Recovered from {e}")
    result = fallback_operation()
```

---

## ✅ Checklist Before Committing

- [ ] Code follows style guidelines
- [ ] Type hints added
- [ ] Docstrings written
- [ ] Tests added/updated
- [ ] Tests pass locally
- [ ] No commented-out code
- [ ] No debug print statements
- [ ] Imports organized
- [ ] Clear variable names
- [ ] No magic numbers
- [ ] Commit message follows format
- [ ] Documentation updated

---

## 🎯 Quick Reference

### File Creation
```bash
# Create new module with template
touch novavista_vision/detection/new_module.py
# Add: docstring, imports, class/functions, tests
```

### Testing
```bash
pytest tests/                    # All tests
pytest tests/test_detection.py  # Specific file
pytest -v                        # Verbose
pytest --cov                     # With coverage
```

### Code Quality
```bash
black .                  # Format code
pylint novavista_vision/ # Lint code
mypy novavista_vision/   # Type checking
```

### Git
```bash
git status                                  # Check status
git add file.py                            # Stage file
git commit -m "feat(scope): description"   # Commit
git push origin branch-name                # Push
```

---

## 📚 Additional Resources

### Documentation
- NovaVista Vision Specification: `NOVAVISTA_VISION_SPECIFICATION.md`
- SoccerNet Game State: https://github.com/SoccerNet/sn-gamestate
- TrackLab Framework: https://github.com/TrackingLaboratory/tracklab

### Python Resources
- Type Hints: https://docs.python.org/3/library/typing.html
- Google Style Guide: https://google.github.io/styleguide/pyguide.html
- Pytest Docs: https://docs.pytest.org/

### Tools
- Black: https://black.readthedocs.io/
- Pylint: https://pylint.pycqa.org/
- Mypy: https://mypy.readthedocs.io/

---

**Remember**: Clean code is not just about making it work—it's about making it maintainable, testable, and understandable for your future self and others.

*Happy coding! 🚀*
