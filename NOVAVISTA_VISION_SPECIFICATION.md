# NovaVista Vision - Complete System Specification
## Player & Ball Detection, Tracking, and Classification System

---

## 📋 Project Overview

**NovaVista Vision** is an intelligent player and ball detection, tracking, and team classification system built on the proven SoccerNet Game State Reconstruction framework. It processes Egyptian Premier League football video footage to provide real-time player positions, ball tracking, team assignments, and jersey number recognition.

### Core Value Proposition
- **Modular Architecture**: Built on TrackLab framework for easy component replacement
- **Pre-trained Models**: Leverages SoccerNet's proven weights and algorithms
- **Atlas Integration**: Seamlessly consumes NovaVista Atlas calibration outputs
- **Production Ready**: Battle-tested components from academic research
- **Upgradeable**: Swap any module (YOLOv8 → YOLOv11) via configuration

---

## 🎯 System Objectives

### Primary Objectives
1. Detect all players and ball in video frames with >85% accuracy
2. Maintain consistent player tracking IDs across frames (>75% MOTA)
3. Classify players into teams (home/away/referee) with >90% accuracy
4. Recognize jersey numbers with >70% accuracy (optional)
5. Map all detections to field coordinates using Atlas calibration

### Secondary Objectives
1. Process video at 15-25 FPS (real-time capable)
2. Handle occlusions and partial visibility
3. Maintain tracking through camera cuts
4. Provide confidence scores for all detections
5. Generate visualization outputs for validation

---

## 🏗️ System Architecture

### Module Overview

```
NovaVista Vision Pipeline
├── Input: Video frames + Atlas calibration JSON
├── 1. Player Detection (YOLOv8)
├── 2. Ball Detection (YOLOv8)
├── 3. Player Tracking (StrongSORT)
├── 4. Ball Tracking (Simple tracker)
├── 5. Team Classification (K-means on colors)
├── 6. Jersey Number Recognition (MMOCR)
├── 7. Coordinate Mapping (Atlas integration)
└── Output: Tracked players + ball with field coordinates
```

### Components from sn-gamestate (KEEP)

**1. Player Detection**
- Module: `bbox_detector` (YOLOv8)
- Input: RGB video frame (1920x1080)
- Output: Bounding boxes for all "person" class detections
- Pretrained: Yes (COCO weights)

**2. Player Tracking**
- Module: `track` (StrongSORT with BPBreID)
- Input: Player bounding boxes + ReID features
- Output: Consistent tracking IDs across frames
- Pretrained: Yes (PRTReID on SoccerNet)

**3. Ball Detection**
- Module: `bbox_detector` (YOLOv8 - sports ball class)
- Input: RGB video frame
- Output: Ball bounding box
- Pretrained: Yes (COCO weights)

**4. ReID Feature Extraction**
- Module: `reid` (PRTReID)
- Input: Player crops from bounding boxes
- Output: 256-dim embedding vectors
- Pretrained: Yes (trained on SoccerNet)

**5. Team Classification**
- Module: `team` (K-means on ReID embeddings)
- Input: ReID embeddings + jersey crops
- Output: Team assignment (home/away/referee)
- Method: Clustering on appearance features

**6. Jersey Number Recognition**
- Module: `jersey_number_detect` (MMOCR)
- Input: Player crops (back view preferred)
- Output: Jersey number (0-99)
- Pretrained: Yes (TextOCR)

### Components from sn-gamestate (REMOVE)

**❌ Pitch Detection** - We use Atlas
**❌ Camera Calibration** - We use Atlas  
**❌ Team Side Classification** - Not needed for MVP
**❌ Tracklet Aggregation** - Simplified for our use
**❌ Role Classification** - Using team classification only

---

## 📊 Input/Output Specifications

### Input Data Structure

**From Video Processing:**
```json
{
  "video_path": "/path/to/match.mp4",
  "frame_id": 1234,
  "timestamp": "00:15:34.500",
  "frame_data": "1920x1080 RGB numpy array"
}
```

**From NovaVista Atlas:**
```json
{
  "frame_id": 1234,
  "camera_calibration": {
    "pan_degrees": 27.55,
    "tilt_degrees": 77.29,
    "roll_degrees": 0.41,
    "position_meters": [0.78, 94.55, -23.06],
    "x_focal_length": 3004.47,
    "y_focal_length": 3004.47,
    "principal_point": [480.0, 270.0]
  },
  "homography_matrix": [
    [h11, h12, h13],
    [h21, h22, h23],
    [h31, h32, h33]
  ],
  "field_boundaries": {
    "visible_area_mask": "binary mask",
    "confidence": 0.95
  }
}
```

### Output Data Structure

```json
{
  "system": "NovaVista Vision",
  "version": "1.0.0",
  "frame_id": 1234,
  "timestamp": "00:15:34.500",
  
  "players": [
    {
      "track_id": 1,
      "bbox": {"x": 450, "y": 320, "w": 80, "h": 120},
      "bbox_confidence": 0.94,
      "position_pixel": {"x": 490, "y": 380},
      "position_field": {"x": 45.2, "y": 23.8},
      "team": "home",
      "team_confidence": 0.89,
      "jersey_number": 10,
      "jersey_confidence": 0.72,
      "reid_embedding": [256-dim vector],
      "tracking_age": 45,
      "time_since_update": 0
    }
  ],
  
  "ball": {
    "detected": true,
    "bbox": {"x": 650, "y": 420, "w": 20, "h": 20},
    "confidence": 0.87,
    "position_pixel": {"x": 660, "y": 430},
    "position_field": {"x": 52.1, "y": 28.3},
    "velocity": {"vx": 2.3, "vy": -1.1},
    "tracking_age": 12
  },
  
  "metadata": {
    "processing_time_ms": 45.2,
    "total_detections": 23,
    "tracked_players": 22,
    "frame_quality": "good"
  }
}
```

---

## 🔧 Technical Stack

### Core Dependencies (from sn-gamestate)

```yaml
Framework:
  - TrackLab: Multi-object tracking framework
  - PyTorch: 1.13.1+
  - Hydra: Configuration management

Detection:
  - Ultralytics YOLOv8: Object detection
  - ONNX Runtime: Model inference optimization

Tracking:
  - StrongSORT: Multi-object tracking
  - BPBreID: Person re-identification
  - PRTReID: Sports person ReID (pretrained)

Classification:
  - scikit-learn: K-means clustering
  - OpenCV: Image processing

OCR:
  - MMOCR: Jersey number recognition
  - PyTorch: Deep learning backend

Utilities:
  - NumPy: Array operations
  - Pandas: Data handling
  - Matplotlib: Visualization
```

### Additional Dependencies (NovaVista)

```yaml
Integration:
  - NovaVista Atlas: Calibration input

Processing:
  - FFmpeg: Video handling
  - Pillow: Image operations

Output:
  - JSON: Data serialization
  - HDF5: Optional high-performance storage
```

---

## 📁 Project Structure

```
novavista-vision/
├── README.md
├── requirements.txt
├── setup.py
│
├── configs/
│   ├── vision_base.yaml          # Main configuration
│   ├── detection.yaml             # YOLOv8 settings
│   ├── tracking.yaml              # StrongSORT settings
│   └── team_classification.yaml  # Team classifier settings
│
├── novavista_vision/
│   ├── __init__.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── pipeline.py           # Main processing pipeline
│   │   └── state_manager.py      # Tracking state management
│   │
│   ├── detection/
│   │   ├── __init__.py
│   │   ├── player_detector.py    # YOLOv8 player detection
│   │   └── ball_detector.py      # YOLOv8 ball detection
│   │
│   ├── tracking/
│   │   ├── __init__.py
│   │   ├── player_tracker.py     # StrongSORT wrapper
│   │   └── ball_tracker.py       # Simple ball tracking
│   │
│   ├── classification/
│   │   ├── __init__.py
│   │   ├── team_classifier.py    # K-means team assignment
│   │   └── jersey_recognizer.py  # MMOCR jersey numbers
│   │
│   ├── integration/
│   │   ├── __init__.py
│   │   ├── atlas_loader.py       # Load Atlas calibration
│   │   └── coordinate_mapper.py  # Pixel to field mapping
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── video_loader.py       # Video frame extraction
│   │   ├── visualization.py      # Draw bboxes, tracks
│   │   └── metrics.py            # MOTA, HOTA calculation
│   │
│   └── models/
│       ├── weights/              # Pretrained model weights
│       └── configs/              # Model configurations
│
├── scripts/
│   ├── download_weights.py       # Download pretrained models
│   ├── process_video.py          # Main processing script
│   ├── evaluate.py               # Performance evaluation
│   └── visualize_results.py     # Create visualization videos
│
├── tests/
│   ├── test_detection.py
│   ├── test_tracking.py
│   ├── test_team_classification.py
│   └── test_integration.py
│
└── data/
    ├── input/                    # Input videos
    ├── calibration/              # Atlas JSON files
    └── output/                   # Processing results
```

---

## 🔄 Processing Workflow

### Pipeline Stages

```python
# Pseudocode workflow

1. Initialize Pipeline
   ├── Load configurations
   ├── Download pretrained weights
   ├── Initialize all modules
   └── Load Atlas calibration for video

2. For Each Frame:
   ├── Load frame from video
   ├── Load Atlas calibration for frame
   │
   ├── Player Detection
   │   ├── Run YOLOv8 on frame
   │   ├── Filter 'person' class only
   │   └── Output: player bounding boxes
   │
   ├── Ball Detection
   │   ├── Run YOLOv8 on frame
   │   ├── Filter 'sports ball' class
   │   └── Output: ball bounding box
   │
   ├── ReID Feature Extraction
   │   ├── Crop player regions
   │   ├── Extract PRTReID embeddings
   │   └── Output: 256-dim vectors
   │
   ├── Player Tracking
   │   ├── Match detections to tracks (StrongSORT)
   │   ├── Update track states
   │   ├── Handle new tracks and deletions
   │   └── Output: consistent track IDs
   │
   ├── Ball Tracking
   │   ├── Simple IoU-based tracking
   │   ├── Kalman filter for prediction
   │   └── Output: ball track ID
   │
   ├── Team Classification
   │   ├── Cluster ReID embeddings (K-means)
   │   ├── Assign teams (home/away/referee)
   │   └── Output: team labels
   │
   ├── Jersey Number Recognition
   │   ├── Detect text regions (MMOCR)
   │   ├── Recognize numbers
   │   └── Output: jersey numbers
   │
   ├── Coordinate Mapping
   │   ├── Get bottom-center of each bbox
   │   ├── Apply homography from Atlas
   │   └── Output: field coordinates (meters)
   │
   └── Save Results
       ├── JSON output
       ├── Visualization frames
       └── Update tracking state

3. Post-Processing
   ├── Smooth trajectories
   ├── Fill tracking gaps
   ├── Generate statistics
   └── Create output videos
```

---

## 📈 Implementation Plan

### Phase 1: Setup & Integration (Week 1)

**Milestone: Clean sn-gamestate Installation**

**Tasks:**
1. Clone and install sn-gamestate + TrackLab
2. Run baseline on sample SoccerNet video
3. Verify all modules working
4. Document module dependencies

**Deliverables:**
- Working sn-gamestate installation
- Successful baseline run
- Module dependency map

**Git Commits:**
```bash
feat: initialize novavista-vision from sn-gamestate baseline
docs: add setup instructions and dependency list
test: verify baseline pipeline on sample video
```

---

### Phase 2: Module Extraction (Week 1-2)

**Milestone: Isolated Vision Modules**

**Tasks:**
1. Extract player detection module
   - Copy YOLOv8 detection code
   - Remove pitch detection dependencies
   - Create standalone player detector

2. Extract player tracking module
   - Copy StrongSORT + BPBreID code
   - Remove unnecessary TrackLab dependencies
   - Create standalone tracker

3. Extract team classification
   - Copy K-means clustering code
   - Simplify for our use case

4. Extract jersey recognition
   - Copy MMOCR integration
   - Make optional (can disable)

5. Extract ball detection
   - Copy ball detection code
   - Create simple ball tracker

**Deliverables:**
- `novavista_vision/detection/` modules
- `novavista_vision/tracking/` modules
- `novavista_vision/classification/` modules
- Unit tests for each module

**Git Commits:**
```bash
feat(detection): extract YOLOv8 player detector from sn-gamestate
feat(detection): extract ball detector module
feat(tracking): extract StrongSORT player tracking
feat(tracking): implement simple ball tracker
feat(classification): extract team classifier from sn-gamestate
feat(classification): extract jersey number recognizer
test: add unit tests for all extracted modules
refactor: remove unused sn-gamestate dependencies
```

---

### Phase 3: Atlas Integration (Week 2)

**Milestone: Vision + Atlas Working Together**

**Tasks:**
1. Create Atlas calibration loader
   - Read JSON from Atlas output
   - Parse homography matrix
   - Parse camera parameters

2. Create coordinate mapper
   - Implement pixel-to-field transformation
   - Handle edge cases (out of bounds)
   - Validate against known positions

3. Integrate with detection pipeline
   - Add calibration input to pipeline
   - Map all detections to field coordinates
   - Validate accuracy

**Deliverables:**
- `atlas_loader.py` module
- `coordinate_mapper.py` module
- Integration tests with sample Atlas outputs
- Visualization of mapped coordinates

**Git Commits:**
```bash
feat(integration): add atlas calibration loader
feat(integration): implement coordinate mapping from homography
test: add integration tests with atlas outputs
feat: connect detection pipeline with atlas coordinate mapping
docs: add atlas integration guide
```

---

### Phase 4: Pipeline Assembly (Week 3)

**Milestone: End-to-End Processing**

**Tasks:**
1. Create main pipeline orchestrator
   - Initialize all modules
   - Handle frame-by-frame processing
   - Manage tracking state

2. Implement video processing script
   - Read video frames
   - Process with pipeline
   - Save outputs

3. Add visualization tools
   - Draw bounding boxes
   - Show tracking IDs
   - Display team colors
   - Show field coordinates overlay

**Deliverables:**
- `pipeline.py` main orchestrator
- `process_video.py` script
- Visualization outputs
- Sample processed video

**Git Commits:**
```bash
feat(core): implement main vision pipeline orchestrator
feat(core): add state management for tracking
feat(scripts): add video processing script
feat(utils): implement visualization tools
test: add end-to-end pipeline tests
docs: add usage examples and tutorials
```

---

### Phase 5: Testing & Validation (Week 3-4)

**Milestone: Production-Ready System**

**Tasks:**
1. Test on Egyptian League videos
   - Process multiple matches
   - Measure accuracy metrics
   - Identify failure cases

2. Performance optimization
   - Profile bottlenecks
   - Optimize slow modules
   - Add batch processing

3. Error handling
   - Handle missing detections
   - Handle tracking failures
   - Graceful degradation

4. Documentation
   - API documentation
   - User guide
   - Troubleshooting guide

**Deliverables:**
- Performance benchmarks
- Accuracy metrics report
- Complete documentation
- Production-ready v1.0

**Git Commits:**
```bash
test: add egyptian league video test suite
perf: optimize detection module for speed
perf: add batch processing for multiple frames
fix: improve error handling in tracking module
docs: add comprehensive api documentation
docs: add user guide and troubleshooting
chore: prepare v1.0.0 release
```

---

## 🎯 Configuration System

### Main Configuration (configs/vision_base.yaml)

```yaml
# NovaVista Vision Configuration

# System
system:
  name: "NovaVista Vision"
  version: "1.0.0"
  device: "cuda"  # cuda, cpu, mps
  num_workers: 4
  batch_size: 1

# Input/Output
io:
  video_dir: "data/input/videos"
  atlas_dir: "data/input/calibration"
  output_dir: "data/output"
  save_visualization: true
  save_json: true
  save_tracking_state: true

# Modules
modules:
  detection:
    enabled: true
    config: "configs/detection.yaml"
  
  tracking:
    enabled: true
    config: "configs/tracking.yaml"
  
  team_classification:
    enabled: true
    config: "configs/team_classification.yaml"
  
  jersey_recognition:
    enabled: false  # Optional
    config: "configs/jersey_recognition.yaml"

# Pipeline
pipeline:
  frame_skip: 1  # Process every Nth frame
  max_frames: null  # null = process all
  visualization_fps: 25

# Performance
performance:
  use_tensorrt: false
  half_precision: false
  benchmark_mode: false
```

### Detection Configuration (configs/detection.yaml)

```yaml
# YOLOv8 Detection Configuration

player_detection:
  model: "yolov8x"  # yolov8n, yolov8s, yolov8m, yolov8l, yolov8x
  weights: "models/weights/yolov8x.pt"
  confidence_threshold: 0.5
  nms_threshold: 0.45
  input_size: 640
  classes: [0]  # person class only

ball_detection:
  model: "yolov8x"
  weights: "models/weights/yolov8x.pt"
  confidence_threshold: 0.3
  nms_threshold: 0.45
  input_size: 640
  classes: [32]  # sports ball class
```

### Tracking Configuration (configs/tracking.yaml)

```yaml
# StrongSORT Tracking Configuration

player_tracking:
  max_age: 30
  min_hits: 3
  iou_threshold: 0.3
  
  reid:
    model: "prtreid"
    weights: "models/weights/prtreid_soccernet.pth"
    embedding_dim: 256
  
  kalman_filter:
    std_weight_position: 1./20
    std_weight_velocity: 1./160

ball_tracking:
  max_age: 10
  min_hits: 3
  iou_threshold: 0.5
```

### Team Classification Configuration

```yaml
# Team Classification Configuration

team_classifier:
  method: "kmeans"  # kmeans, color_histogram, deep_classifier
  num_clusters: 3  # home, away, referee
  use_reid_features: true
  min_samples_per_team: 5
  
  color_extraction:
    region: "torso"  # torso, full, jersey
    color_space: "hsv"  # rgb, hsv, lab
```

---

## 📏 Performance Targets

### Accuracy Metrics

```
Detection:
- Player Detection AP: >85%
- Ball Detection AP: >75%

Tracking:
- MOTA (Multi-Object Tracking Accuracy): >75%
- MOTP (Multi-Object Tracking Precision): >80%
- IDF1 (ID F1 Score): >70%

Classification:
- Team Classification Accuracy: >90%
- Jersey Number Recognition: >70%

Coordinate Mapping:
- Position Error: <1 meter average
- Mapping Success Rate: >95%
```

### Speed Metrics

```
Processing Speed:
- Target: 15-25 FPS on RTX 3060
- Acceptable: 10+ FPS on RTX 2060
- Minimum: 5+ FPS on GTX 1660

Latency:
- Detection: <30ms per frame
- Tracking: <10ms per frame
- Classification: <5ms per frame
- Total: <50ms per frame
```

---

## 🧪 Testing Strategy

### Unit Tests

```python
# tests/test_detection.py
def test_player_detector_loads()
def test_player_detection_output_format()
def test_detection_confidence_threshold()
def test_ball_detector_loads()

# tests/test_tracking.py
def test_tracker_initialization()
def test_track_id_consistency()
def test_track_deletion()
def test_reid_feature_extraction()

# tests/test_team_classification.py
def test_team_classifier_initialization()
def test_kmeans_clustering()
def test_team_assignment()

# tests/test_integration.py
def test_atlas_calibration_loader()
def test_coordinate_mapping()
def test_end_to_end_pipeline()
```

### Integration Tests

```
Test Videos:
1. Egyptian League - Clear view (baseline)
2. Egyptian League - Partial occlusion
3. Egyptian League - Multiple camera angles
4. Egyptian League - Poor lighting
5. Egyptian League - Close-up shots
```

### Validation Metrics

```python
Required Metrics:
- Detection Precision/Recall
- Tracking MOTA/MOTP/IDF1
- Team Classification Accuracy
- Coordinate Mapping Error (vs ground truth)
- Processing FPS
```

---

## 🛠️ Development Tools

### Recommended IDE Setup

```
VSCode Extensions:
- Python
- Pylance
- GitLens
- YAML
- Jupyter
```

### Code Quality Tools

```yaml
Linting:
  - pylint
  - flake8
  - black (formatter)

Type Checking:
  - mypy

Testing:
  - pytest
  - pytest-cov (coverage)

Profiling:
  - py-spy
  - memory_profiler
```

---

## 📝 Git Commit Standards

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Test additions/changes
- `chore`: Build/tooling changes

### Scopes
- `detection`: Detection modules
- `tracking`: Tracking modules
- `classification`: Team/jersey classification
- `integration`: Atlas integration
- `core`: Core pipeline
- `utils`: Utility functions
- `config`: Configuration
- `scripts`: Scripts

### Examples

```bash
feat(detection): add YOLOv8 player detector
fix(tracking): resolve ID switching on occlusion
docs(integration): add atlas calibration guide
refactor(core): simplify pipeline initialization
perf(detection): optimize batch processing
test(tracking): add strongsort unit tests
```

---

## 🚀 Getting Started

### Prerequisites

```bash
# System Requirements
- Python 3.9+
- CUDA 11.7+ (for GPU)
- 16GB+ RAM
- 4GB+ GPU VRAM

# Software
- Git
- FFmpeg
- CUDA Toolkit (optional, for GPU)
```

### Installation

```bash
# 1. Clone repository
git clone <novavista-vision-repo>
cd novavista-vision

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download pretrained weights
python scripts/download_weights.py

# 5. Verify installation
pytest tests/
```

### Quick Start

```bash
# Process single video
python scripts/process_video.py \
  --video data/input/videos/match.mp4 \
  --calibration data/input/calibration/match_calibration.json \
  --output data/output/match_results

# With visualization
python scripts/process_video.py \
  --video data/input/videos/match.mp4 \
  --calibration data/input/calibration/match_calibration.json \
  --output data/output/match_results \
  --visualize
```

---

## 📚 Documentation

### User Documentation
- Installation Guide
- Quick Start Tutorial
- Configuration Reference
- API Documentation
- Troubleshooting Guide

### Developer Documentation
- Architecture Overview
- Module Development Guide
- Testing Guide
- Contributing Guidelines
- Release Process

---

## 🔍 Troubleshooting

### Common Issues

**Issue: CUDA out of memory**
```yaml
Solution:
- Reduce batch_size in config
- Use smaller YOLO model (yolov8n instead of yolov8x)
- Enable half_precision mode
```

**Issue: Slow processing**
```yaml
Solution:
- Enable TensorRT optimization
- Increase frame_skip
- Use GPU if available
- Profile with py-spy
```

**Issue: Poor tracking accuracy**
```yaml
Solution:
- Adjust detection confidence threshold
- Tune tracking max_age and min_hits
- Check Atlas calibration quality
- Verify ReID model loaded correctly
```

---

## 📞 Contact & Support

**NovaVista Vision Development Team**

For issues and questions:
- GitHub Issues: [repository]/issues
- Documentation: [repository]/docs
- Email: vision@novavista.ai

---

## 📄 License

MIT License - See LICENSE file for details

Incorporates components from:
- SoccerNet Game State Reconstruction (MIT License)
- TrackLab (MIT License)
- Ultralytics YOLOv8 (AGPL-3.0)

---

*© 2024 NovaVista. Building the Future of Football Analytics.*
