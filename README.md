# NovaVista Vision

Modular player and ball detection, tracking, and team classification system for Egyptian Premier League football videos.

## 🎯 Overview

NovaVista Vision extracts vision components from SoccerNet's proven framework, integrating with NovaVista Atlas for camera calibration to provide real-time player tracking and team classification.

## 🏗️ Architecture

```
novavista-vision/
├── novavista_vision/      # Main package
│   ├── detection/         # YOLOv8 detection modules
│   ├── tracking/          # StrongSORT tracking
│   ├── classification/    # Team classification
│   ├── integration/       # Atlas integration
│   ├── core/             # Pipeline orchestration
│   └── utils/            # Utilities
├── configs/              # YAML configurations
├── scripts/              # Processing scripts
├── tests/               # Test suite
└── data/                # Input/output data
```

## 🚀 Quick Start

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Usage

```bash
# Process video
python scripts/process_video.py \
  --video data/input/videos/match.mp4 \
  --calibration data/calibration/match_calib.json \
  --output data/output/results
```

## 📋 Features

- ✅ Player detection (YOLOv8)
- ✅ Ball detection (YOLOv8)
- ✅ Player tracking (StrongSORT)
- ✅ Team classification (K-means)
- ✅ Atlas calibration integration
- ✅ Field coordinate mapping

## 📊 Performance Targets

- Detection AP: >85%
- Tracking MOTA: >75%
- Processing Speed: 15-25 FPS
- Team Classification: >90%

## 📚 Documentation

See project documentation files for detailed information:
- `NOVAVISTA_VISION_SPECIFICATION.md` - Complete technical specs
- `CLAUDE_PROJECT_INSTRUCTIONS.md` - Development guidelines
- `QUICK_START_GUIDE.md` - Day 1 implementation guide
- `WORKFLOW_ARCHITECTURE.md` - Architecture diagrams

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=novavista_vision tests/
```

## 📝 License

MIT License

## 🤝 Contributing

See `CLAUDE_PROJECT_INSTRUCTIONS.md` for coding standards and contribution guidelines.
