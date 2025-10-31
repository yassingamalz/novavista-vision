# NovaVista Vision - Quick Start Guide

## 🚀 Getting Started Today

This guide will get you from zero to a working vision pipeline in one day.

---

## Phase 1: Initial Setup (2-3 hours)

### Step 1: Clone Base Repository

```bash
# Create project directory
mkdir -p ~/novavista/vision
cd ~/novavista/vision

# Clone sn-gamestate (base framework)
git clone https://github.com/SoccerNet/sn-gamestate.git
cd sn-gamestate

# Clone TrackLab dependency
cd ..
git clone https://github.com/TrackingLaboratory/tracklab.git

# Initialize our repo
git init novavista-vision
cd novavista-vision
```

### Step 2: Environment Setup

```bash
# Create virtual environment
python3.9 -m venv venv
source venv/bin/activate

# Install base dependencies
cd ../sn-gamestate
pip install -e .

# Install tracklab
cd ../tracklab
pip install -e .

# Return to our project
cd ../novavista-vision
```

### Step 3: Test Baseline

```bash
# Copy test script from sn-gamestate
cp ../sn-gamestate/run_baseline.py ./test_baseline.py

# Download sample video (if needed)
# Or use your Egyptian League video

# Run baseline
python test_baseline.py \
  --video /path/to/test/video.mp4 \
  --output ./baseline_test/

# Check if it works
ls baseline_test/
```

**Expected Output:**
- Detection results (JSON files)
- Tracking results (player IDs)
- Visualization video
- Processing stats

**First Commit:**
```bash
git add .gitignore requirements.txt test_baseline.py
git commit -m "chore: initialize project from sn-gamestate baseline"
```

---

## Phase 2: Module Extraction (Day 1-2)

### Step 4: Create Project Structure

```bash
# Create directory structure
mkdir -p novavista_vision/{detection,tracking,classification,integration,core,utils}
mkdir -p configs scripts tests data/{input,output}

# Create __init__.py files
touch novavista_vision/__init__.py
touch novavista_vision/{detection,tracking,classification,integration,core,utils}/__init__.py
```

### Step 5: Extract Player Detection

**File: `novavista_vision/detection/player_detector.py`**

```python
"""Player detection using YOLOv8.

Extracted from sn-gamestate bbox_detector module.
"""

from typing import Dict, List
import numpy as np
from ultralytics import YOLO


class PlayerDetector:
    """YOLOv8-based player detector."""
    
    PERSON_CLASS_ID = 0
    
    def __init__(
        self,
        model_path: str = "yolov8x.pt",
        confidence: float = 0.5,
        device: str = "cuda"
    ):
        """Initialize detector.
        
        Args:
            model_path: Path to YOLOv8 weights
            confidence: Detection threshold
            device: cuda or cpu
        """
        self.model = YOLO(model_path)
        self.confidence = confidence
        self.device = device
        self.model.to(device)
    
    def detect(self, frame: np.ndarray) -> List[Dict]:
        """Detect players in frame.
        
        Args:
            frame: RGB image array
            
        Returns:
            List of detections with bbox and confidence
        """
        results = self.model(frame, verbose=False)
        detections = []
        
        boxes = results[0].boxes
        for i in range(len(boxes)):
            cls = int(boxes.cls[i])
            conf = float(boxes.conf[i])
            
            if cls != self.PERSON_CLASS_ID:
                continue
            if conf < self.confidence:
                continue
            
            x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
            
            detections.append({
                "bbox": {
                    "x": float(x1),
                    "y": float(y1),
                    "w": float(x2 - x1),
                    "h": float(y2 - y1)
                },
                "confidence": conf
            })
        
        return detections
```

**Test File: `tests/test_detection.py`**

```python
"""Test player detection module."""

import pytest
import numpy as np
from novavista_vision.detection import PlayerDetector


def test_player_detector_initialization():
    """Test detector can be initialized."""
    detector = PlayerDetector(
        model_path="yolov8n.pt",  # Use nano for testing
        confidence=0.5
    )
    assert detector is not None


def test_detect_returns_list():
    """Test detect returns list."""
    detector = PlayerDetector("yolov8n.pt")
    frame = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    detections = detector.detect(frame)
    assert isinstance(detections, list)


def test_detection_format():
    """Test detection has correct format."""
    detector = PlayerDetector("yolov8n.pt")
    frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    detections = detector.detect(frame)
    
    if len(detections) > 0:
        det = detections[0]
        assert "bbox" in det
        assert "confidence" in det
        assert "x" in det["bbox"]
```

**Run Tests:**
```bash
pip install pytest
pytest tests/test_detection.py -v
```

**Commit:**
```bash
git add novavista_vision/detection/ tests/test_detection.py
git commit -m "feat(detection): extract player detector from sn-gamestate"
```

### Step 6: Extract Ball Detection

**File: `novavista_vision/detection/ball_detector.py`**

```python
"""Ball detection using YOLOv8."""

from typing import Dict, Optional
import numpy as np
from ultralytics import YOLO


class BallDetector:
    """YOLOv8-based ball detector."""
    
    BALL_CLASS_ID = 32  # COCO sports ball
    
    def __init__(
        self,
        model_path: str = "yolov8x.pt",
        confidence: float = 0.3,
        device: str = "cuda"
    ):
        self.model = YOLO(model_path)
        self.confidence = confidence
        self.device = device
        self.model.to(device)
    
    def detect(self, frame: np.ndarray) -> Optional[Dict]:
        """Detect ball in frame.
        
        Returns:
            Ball detection dict or None if not found
        """
        results = self.model(frame, verbose=False)
        
        boxes = results[0].boxes
        for i in range(len(boxes)):
            cls = int(boxes.cls[i])
            conf = float(boxes.conf[i])
            
            if cls != self.BALL_CLASS_ID:
                continue
            if conf < self.confidence:
                continue
            
            x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
            
            return {
                "bbox": {
                    "x": float(x1),
                    "y": float(y1),
                    "w": float(x2 - x1),
                    "h": float(y2 - y1)
                },
                "confidence": conf
            }
        
        return None
```

**Commit:**
```bash
git add novavista_vision/detection/ball_detector.py
git commit -m "feat(detection): add ball detector module"
```

---

## Phase 3: Atlas Integration (Day 2-3)

### Step 7: Create Atlas Loader

**File: `novavista_vision/integration/atlas_loader.py`**

```python
"""Load calibration from NovaVista Atlas."""

from pathlib import Path
from typing import Dict, Any
import json
import numpy as np


def load_atlas_calibration(json_path: str) -> Dict[str, Any]:
    """Load Atlas calibration JSON.
    
    Args:
        json_path: Path to Atlas output JSON
        
    Returns:
        Calibration dictionary
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If format invalid
    """
    path = Path(json_path)
    if not path.exists():
        raise FileNotFoundError(f"Calibration not found: {json_path}")
    
    with open(path) as f:
        data = json.load(f)
    
    # Validate required fields
    required = ["pan_degrees", "tilt_degrees", "position_meters"]
    for field in required:
        if field not in data:
            raise ValueError(f"Missing field: {field}")
    
    return data


def get_homography(calibration: Dict[str, Any]) -> np.ndarray:
    """Extract homography matrix from calibration.
    
    Args:
        calibration: Atlas calibration dict
        
    Returns:
        3x3 homography matrix
    """
    # If Atlas provides homography directly
    if "homography_matrix" in calibration:
        H = np.array(calibration["homography_matrix"])
        return H
    
    # Otherwise compute from camera parameters
    # (Implementation depends on Atlas output format)
    raise NotImplementedError("Homography computation not yet implemented")
```

**File: `novavista_vision/integration/coordinate_mapper.py`**

```python
"""Map pixel coordinates to field coordinates."""

from typing import Tuple
import numpy as np


def map_to_field(
    pixel_coord: Tuple[float, float],
    homography: np.ndarray
) -> Tuple[float, float]:
    """Transform pixel coordinates to field coordinates.
    
    Args:
        pixel_coord: (x, y) in pixels
        homography: 3x3 transformation matrix from Atlas
        
    Returns:
        (x, y) in meters on field
    """
    px, py = pixel_coord
    
    # Homogeneous coordinates
    point = np.array([px, py, 1.0])
    
    # Transform
    field_point = homography @ point
    
    # Convert from homogeneous
    fx = field_point[0] / field_point[2]
    fy = field_point[1] / field_point[2]
    
    return (fx, fy)


def get_foot_position(bbox: dict) -> Tuple[float, float]:
    """Get player foot position from bbox.
    
    Args:
        bbox: Bounding box dict with x, y, w, h
        
    Returns:
        (x, y) of player's foot (bottom center of bbox)
    """
    x = bbox["x"] + bbox["w"] / 2  # Center x
    y = bbox["y"] + bbox["h"]      # Bottom y
    return (x, y)
```

**Test Integration:**

```python
# tests/test_integration.py

import numpy as np
from novavista_vision.integration import (
    load_atlas_calibration,
    map_to_field,
    get_foot_position
)


def test_load_calibration():
    """Test loading Atlas calibration."""
    # Use your actual Atlas output
    calib = load_atlas_calibration(
        "data/calibration/sample_calib.json"
    )
    assert "pan_degrees" in calib


def test_coordinate_mapping():
    """Test pixel to field mapping."""
    # Example homography (replace with real one)
    H = np.eye(3)
    
    pixel = (640, 480)
    field_x, field_y = map_to_field(pixel, H)
    
    assert isinstance(field_x, float)
    assert isinstance(field_y, float)
```

**Commit:**
```bash
git add novavista_vision/integration/
git commit -m "feat(integration): add atlas calibration loader and coordinate mapper"
```

---

## Phase 4: Simple Pipeline (Day 3-4)

### Step 8: Create Basic Pipeline

**File: `scripts/process_video.py`**

```python
#!/usr/bin/env python3
"""Process video with NovaVista Vision pipeline."""

import argparse
import json
from pathlib import Path
import cv2
import numpy as np

from novavista_vision.detection import PlayerDetector, BallDetector
from novavista_vision.integration import (
    load_atlas_calibration,
    map_to_field,
    get_foot_position
)


def process_video(
    video_path: str,
    calibration_path: str,
    output_path: str
):
    """Process video with vision pipeline.
    
    Args:
        video_path: Path to input video
        calibration_path: Path to Atlas calibration JSON
        output_path: Path to save results
    """
    # Initialize
    player_detector = PlayerDetector()
    ball_detector = BallDetector()
    calibration = load_atlas_calibration(calibration_path)
    homography = get_homography(calibration)
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    frame_id = 0
    results = []
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect
        players = player_detector.detect(frame_rgb)
        ball = ball_detector.detect(frame_rgb)
        
        # Map to field coordinates
        for player in players:
            foot_pos = get_foot_position(player["bbox"])
            field_pos = map_to_field(foot_pos, homography)
            player["position_field"] = {
                "x": field_pos[0],
                "y": field_pos[1]
            }
        
        if ball:
            ball_center = get_foot_position(ball["bbox"])
            ball_field = map_to_field(ball_center, homography)
            ball["position_field"] = {
                "x": ball_field[0],
                "y": ball_field[1]
            }
        
        # Save frame result
        results.append({
            "frame_id": frame_id,
            "players": players,
            "ball": ball
        })
        
        frame_id += 1
        
        if frame_id % 100 == 0:
            print(f"Processed {frame_id} frames...")
    
    cap.release()
    
    # Save results
    output_file = Path(output_path) / "detections.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"Saved results to {output_file}")
    print(f"Processed {frame_id} frames total")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--calibration", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    
    process_video(args.video, args.calibration, args.output)


if __name__ == "__main__":
    main()
```

**Make executable:**
```bash
chmod +x scripts/process_video.py
```

**Test it:**
```bash
python scripts/process_video.py \
  --video data/input/test_video.mp4 \
  --calibration data/calibration/test_calib.json \
  --output data/output/test_results/
```

**Commit:**
```bash
git add scripts/process_video.py
git commit -m "feat(scripts): add basic video processing pipeline"
```

---

## Day 1 Complete! ✅

You now have:
- ✅ Working detection modules
- ✅ Atlas integration
- ✅ Basic processing pipeline
- ✅ Clean code structure
- ✅ Tests in place

**Next Steps (Days 2-4):**
1. Add tracking (StrongSORT)
2. Add team classification
3. Optimize performance
4. Add visualization
5. Full testing

---

## Quick Commands Reference

```bash
# Activate environment
source venv/bin/activate

# Run tests
pytest tests/ -v

# Process video
python scripts/process_video.py \
  --video data/input/video.mp4 \
  --calibration data/calibration/calib.json \
  --output data/output/

# Check code quality
black novavista_vision/
pylint novavista_vision/

# Git workflow
git status
git add <files>
git commit -m "type(scope): message"
git push
```

---

## Troubleshooting

**Issue: CUDA not available**
```bash
# Check PyTorch CUDA
python -c "import torch; print(torch.cuda.is_available())"

# If false, reinstall PyTorch with CUDA
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

**Issue: YOLOv8 slow**
```bash
# Use smaller model for testing
# In code: model_path="yolov8n.pt" instead of "yolov8x.pt"
```

**Issue: Can't find Atlas calibration**
```bash
# Check file exists
ls -la data/calibration/

# Check JSON format
cat data/calibration/your_file.json | python -m json.tool
```

---

**You're ready to build! Start with Phase 1 and commit frequently.** 🚀
