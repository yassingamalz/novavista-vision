# NovaVista Vision - Workflow & Architecture Summary

## 🎯 System Overview

```
Egyptian League Video → NovaVista Vision → Player/Ball Tracking Data
                              ↑
                    NovaVista Atlas (Calibration)
```

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        INPUT SOURCES                             │
├─────────────────────────────────────────────────────────────────┤
│  Video Frame (1920x1080)  │  Atlas Calibration JSON             │
│  - Egyptian League match  │  - Homography matrix                │
│  - Broadcast quality      │  - Camera parameters                │
│  - 25-30 FPS             │  - Field boundaries                 │
└──────────┬────────────────┴──────────────┬──────────────────────┘
           │                               │
           ↓                               ↓
┌──────────────────────────────────────────────────────────────────┐
│                    NOVAVISTA VISION PIPELINE                      │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  STAGE 1: DETECTION                                      │   │
│  ├─────────────────────────────────────────────────────────┤   │
│  │  ┌──────────────────┐      ┌──────────────────┐        │   │
│  │  │ Player Detector  │      │  Ball Detector   │        │   │
│  │  │   (YOLOv8)      │      │    (YOLOv8)      │        │   │
│  │  └────────┬─────────┘      └────────┬─────────┘        │   │
│  │           │                         │                   │   │
│  │           ↓                         ↓                   │   │
│  │    [Player Bboxes]           [Ball Bbox]               │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          ↓                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  STAGE 2: FEATURE EXTRACTION                            │   │
│  ├─────────────────────────────────────────────────────────┤   │
│  │  ┌──────────────────────────────────────┐              │   │
│  │  │  ReID Feature Extractor (PRTReID)    │              │   │
│  │  │  - Extract 256-dim embeddings         │              │   │
│  │  │  - For appearance-based tracking      │              │   │
│  │  └────────────────┬─────────────────────┘              │   │
│  │                   ↓                                      │   │
│  │            [ReID Embeddings]                             │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          ↓                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  STAGE 3: TRACKING                                       │   │
│  ├─────────────────────────────────────────────────────────┤   │
│  │  ┌─────────────────┐        ┌──────────────────┐       │   │
│  │  │ Player Tracker  │        │  Ball Tracker    │       │   │
│  │  │  (StrongSORT)   │        │  (Simple IoU)    │       │   │
│  │  └────────┬────────┘        └────────┬─────────┘       │   │
│  │           │                          │                  │   │
│  │           ↓                          ↓                  │   │
│  │   [Consistent Track IDs]      [Ball Track ID]          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          ↓                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  STAGE 4: CLASSIFICATION                                 │   │
│  ├─────────────────────────────────────────────────────────┤   │
│  │  ┌────────────────┐      ┌──────────────────┐          │   │
│  │  │ Team Classifier│      │  Jersey Numbers  │          │   │
│  │  │  (K-means)     │      │    (MMOCR)       │          │   │
│  │  └───────┬────────┘      └────────┬─────────┘          │   │
│  │          │                        │                     │   │
│  │          ↓                        ↓                     │   │
│  │  [home/away/ref]          [Jersey Number 0-99]         │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          ↓                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  STAGE 5: COORDINATE MAPPING                             │   │
│  ├─────────────────────────────────────────────────────────┤   │
│  │  ┌──────────────────────────────────────────┐           │   │
│  │  │  Coordinate Mapper                       │           │   │
│  │  │  - Use Atlas homography matrix           │           │   │
│  │  │  - Transform pixel → field coords        │           │   │
│  │  │  - Get foot position from bbox           │           │   │
│  │  └──────────────────┬───────────────────────┘           │   │
│  │                     ↓                                    │   │
│  │           [Field Coordinates (meters)]                  │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                          OUTPUT                                  │
├─────────────────────────────────────────────────────────────────┤
│  JSON with:                                                      │
│  - Player tracks (ID, bbox, position_field, team, jersey)       │
│  - Ball position (bbox, position_field, velocity)               │
│  - Metadata (processing time, quality metrics)                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🏗️ Module Architecture

```
novavista-vision/
│
├── novavista_vision/
│   │
│   ├── detection/              # Object detection
│   │   ├── player_detector.py  ← YOLOv8 for players
│   │   └── ball_detector.py    ← YOLOv8 for ball
│   │
│   ├── tracking/               # Multi-object tracking
│   │   ├── player_tracker.py   ← StrongSORT + BPBreID
│   │   └── ball_tracker.py     ← Simple IoU tracker
│   │
│   ├── classification/         # Team & jersey
│   │   ├── team_classifier.py  ← K-means on ReID features
│   │   └── jersey_recognizer.py ← MMOCR text detection
│   │
│   ├── integration/            # NovaVista Atlas connection
│   │   ├── atlas_loader.py     ← Load calibration JSON
│   │   └── coordinate_mapper.py ← Homography transform
│   │
│   ├── core/                   # Pipeline orchestration
│   │   ├── pipeline.py         ← Main processing flow
│   │   └── state_manager.py   ← Track state management
│   │
│   └── utils/                  # Supporting utilities
│       ├── video_loader.py     ← Frame extraction
│       ├── visualization.py    ← Draw results
│       └── metrics.py          ← MOTA, IDF1, etc.
│
├── configs/                    # YAML configurations
│   ├── vision_base.yaml        ← Main config
│   ├── detection.yaml          ← Detection settings
│   └── tracking.yaml           ← Tracking settings
│
├── scripts/                    # Executable scripts
│   ├── process_video.py        ← Main processing script
│   ├── evaluate.py             ← Performance evaluation
│   └── visualize_results.py    ← Create output videos
│
└── tests/                      # Test suite
    ├── test_detection.py
    ├── test_tracking.py
    └── test_integration.py
```

---

## 🔄 Processing Flow (Per Frame)

```
Frame N arrives
    ↓
┌───────────────────────────────────┐
│ 1. Load Frame & Calibration       │
│    - Get frame N from video       │
│    - Load Atlas calib for frame N │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 2. Player Detection                │
│    - Run YOLOv8 on frame          │
│    - Filter person class          │
│    - Apply confidence threshold   │
│    → [22 player bboxes]           │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 3. Ball Detection                  │
│    - Run YOLOv8 on frame          │
│    - Filter ball class            │
│    → [1 ball bbox or None]        │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 4. ReID Feature Extraction         │
│    - Crop each player bbox        │
│    - Extract PRTReID embeddings   │
│    → [22 x 256-dim vectors]       │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 5. Player Tracking                 │
│    - Match detections to tracks   │
│    - Update Kalman filters        │
│    - Assign consistent track IDs  │
│    → [22 players with track IDs]  │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 6. Ball Tracking                   │
│    - Simple IoU matching          │
│    - Kalman filter prediction     │
│    → [Ball with track ID]         │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 7. Team Classification             │
│    - Cluster ReID embeddings      │
│    - K-means with K=3             │
│    - Assign team labels           │
│    → [home/away/referee labels]   │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 8. Jersey Number Recognition       │
│    - Detect text regions (MMOCR)  │
│    - OCR on back view             │
│    → [Jersey numbers 0-99]        │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 9. Coordinate Mapping              │
│    - Get foot position (bbox)     │
│    - Apply homography transform   │
│    - Map to field coordinates     │
│    → [Position in meters]         │
└───────────┬───────────────────────┘
            ↓
┌───────────────────────────────────┐
│ 10. Save Results                   │
│     - JSON output                 │
│     - Visualization frame         │
│     - Update tracking state       │
└───────────────────────────────────┘
            ↓
        Frame N+1
```

---

## 🎬 Example Output Structure

```json
{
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
      "tracking_age": 45,
      "reid_embedding": [0.12, -0.34, ...]
    },
    {
      "track_id": 2,
      "bbox": {"x": 650, "y": 280, "w": 75, "h": 115},
      "position_field": {"x": 52.1, "y": 18.3},
      "team": "away",
      "jersey_number": 7
    }
  ],
  "ball": {
    "detected": true,
    "bbox": {"x": 640, "y": 420, "w": 18, "h": 18},
    "confidence": 0.87,
    "position_pixel": {"x": 649, "y": 429},
    "position_field": {"x": 50.5, "y": 28.1},
    "velocity": {"vx": 2.3, "vy": -1.1},
    "tracking_age": 12
  },
  "metadata": {
    "processing_time_ms": 45.2,
    "total_detections": 23,
    "tracked_players": 22
  }
}
```

---

## 🎛️ Configuration Hierarchy

```
vision_base.yaml (Main Config)
    ├── io settings
    ├── device settings
    └── modules
        │
        ├── detection.yaml
        │   ├── Player: YOLOv8x, conf=0.5
        │   └── Ball: YOLOv8x, conf=0.3
        │
        ├── tracking.yaml
        │   ├── StrongSORT params
        │   ├── ReID: PRTReID
        │   └── Kalman filter settings
        │
        ├── team_classification.yaml
        │   ├── Method: K-means
        │   ├── Clusters: 3
        │   └── Features: ReID embeddings
        │
        └── jersey_recognition.yaml
            ├── Enabled: false (optional)
            ├── OCR: MMOCR
            └── Region: back view
```

---

## 📈 Performance Pipeline

```
Target Performance:
├── Detection: 30ms/frame
├── ReID: 5ms/frame
├── Tracking: 10ms/frame
├── Classification: 3ms/frame
├── Mapping: 2ms/frame
└── Total: ~50ms/frame = 20 FPS

Optimization Strategies:
├── Batch processing (process N frames together)
├── TensorRT (optimize models)
├── Half precision (FP16)
├── GPU utilization (parallel processing)
└── Frame skipping (process every Nth frame)
```

---

## 🔗 Integration Points

### With NovaVista Atlas:
```python
# Atlas provides
calibration = {
    "homography_matrix": [[...], [...], [...]],
    "camera_params": {...},
    "field_boundaries": {...}
}

# Vision consumes
for detection in detections:
    field_pos = map_to_field(
        pixel_pos,
        calibration["homography_matrix"]
    )
```

### With NovaVista Insight (Future):
```python
# Vision provides
tracking_data = {
    "players": [...],
    "ball": {...}
}

# Insight consumes for event detection
events = detect_events(tracking_data)
# → Goals, passes, shots, etc.
```

### With NovaVista Core (Future):
```python
# Vision provides
frame_results = process_frame(frame)

# Core stores in database
database.save_tracking_data(frame_results)
database.update_statistics(frame_results)
```

---

## 🧪 Testing Strategy

```
Unit Tests (Per Module)
├── test_detection.py
│   ├── Test YOLOv8 loads
│   ├── Test detection format
│   └── Test confidence filtering
├── test_tracking.py
│   ├── Test StrongSORT init
│   ├── Test track ID consistency
│   └── Test ReID features
└── test_integration.py
    ├── Test Atlas loading
    ├── Test coordinate mapping
    └── Test end-to-end pipeline

Integration Tests (Full Pipeline)
├── Test on sample Egyptian League video
├── Test with different camera angles
├── Test with occlusions
├── Test with poor lighting
└── Test edge cases (no ball, few players)

Performance Tests
├── Measure FPS on different GPUs
├── Measure accuracy (MOTA, IDF1)
├── Test memory usage
└── Profile bottlenecks
```

---

## 🚀 Development Roadmap

```
Week 1: Foundation
├── Day 1-2: Setup + Module Extraction
├── Day 3-4: Atlas Integration
└── Day 5: Basic Pipeline Working

Week 2: Enhancement
├── Day 1-2: Add Tracking (StrongSORT)
├── Day 3-4: Add Team Classification
└── Day 5: Testing & Debugging

Week 3: Optimization
├── Day 1-2: Performance Optimization
├── Day 3-4: Add Visualization
└── Day 5: Documentation

Week 4: Polish
├── Day 1-2: Full Testing Suite
├── Day 3-4: Bug Fixes
└── Day 5: v1.0 Release

Future Enhancements:
├── Upgrade YOLOv8 → YOLOv11
├── Better team classifier (deep learning)
├── Jersey number refinement
├── Real-time streaming support
└── Multi-camera integration
```

---

## 📊 Success Metrics

```
Technical Metrics:
✓ Detection AP > 85%
✓ Tracking MOTA > 75%
✓ Processing Speed > 15 FPS
✓ Team Classification > 90%
✓ Coordinate Error < 1m

Business Metrics:
✓ Working demo video
✓ Egyptian League test results
✓ Documentation complete
✓ Ready for pilot clubs
✓ Modular for future upgrades
```

---

**This workflow ensures a clean, modular, production-ready system that leverages proven solutions while maintaining flexibility for future improvements.** 🎯
