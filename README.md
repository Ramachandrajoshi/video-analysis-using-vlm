# 🤖 AI Visual Analysis System

A plugin-based AI-powered visual analysis platform using Vision Language Models (VLM). The system supports multiple analysis modes including hotel corridor monitoring and road accident detection, with an extensible architecture for adding new analysis capabilities.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## 📸 Demo Screenshots

### Hotel Corridor Inspector
![Hotel Corridor Analysis](screenshots/housekeeping_analysis.png)
*Detects items left outside rooms and monitors housekeeping compliance*

### Road Accident Detector
![Road Accident Analysis](screenshots/road_accident_analysis.png)
*Identifies traffic accidents and assesses severity for emergency response*

## ✨ Features

- **🔌 Plugin Architecture** - Easy to add new analysis modes
- **📸 Image Analysis** - Instant analysis of uploaded images
- **🎬 Video Analysis** - Comprehensive video footage analysis with frame extraction
- **🤖 Multiple Analysis Modes**:
  - 🏨 **Hotel Corridor Inspector** - Housekeeping compliance and corridor monitoring
  - 🚗 **Road Accident Detector** - Traffic accident detection and severity assessment
- **📊 Standard Response Format** - Consistent output across all analyzers
- **🔔 Smart Notifications** - Automatic alerts based on severity
- **🎯 Clean Architecture** - Domain-driven design with SOLID principles

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- VLM API endpoint (Ollama, OpenAI, or compatible service)
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Ramachandrajoshi/video-analysis-using-vlm.git
cd video-analysis-using-vlm
```

2. **Create virtual environment**
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Create a `.env` file in the root directory:

```env
VLM_BASE_URL=http://your-vlm-server/v1
VLM_API_KEY=your_api_key_here
VLM_MODEL=qwenvlm
```

5. **Run the application**
```bash
python app.py
```

The web interface will be available at `http://localhost:7860`

## 🏗️ Architecture

The project follows a **plugin-based architecture** with clean separation of concerns:

```
hotel_coridor_watcher/
├── app.py                      # Gradio web interface
├── requirements.txt            # Python dependencies
├── .env                        # Environment configuration
├── .gitignore                 # Git ignore rules
└── src/
    ├── domain/                # Business logic layer
    │   ├── interfaces.py      # Abstract interfaces (AnalyzerPlugin, NotificationProvider)
    │   └── models.py          # Domain models (AnalysisResult, AnalysisMode)
    ├── infrastructure/        # External services
    │   ├── vlm_client.py      # Generic VLM API client
    │   └── notifications.py   # Notification providers
    ├── services/              # Application services
    │   ├── analysis_service.py   # Plugin-based analysis orchestration
    │   └── inspector_service.py  # Legacy hotel inspection service
    └── analyzers/             # Analysis plugins
        ├── hotel_analyzer.py      # Hotel corridor analysis
        └── road_accident_analyzer.py  # Road accident detection
```

### Key Components

- **AnalyzerPlugin** - Abstract interface for creating new analysis modes
- **AnalysisService** - Orchestrates analysis with different plugins
- **VLMClient** - Generic client for Vision Language Model APIs
- **AnalysisResult** - Standard result format across all analyzers
- **NotificationProvider** - Sends alerts based on analysis results

### Plugin System

Each analyzer plugin implements:
- `get_system_prompt()` - Returns the AI instructions
- `get_response_format()` - Defines the expected JSON structure
- `parse_response()` - Converts VLM output to AnalysisResult
- `format_output()` - Formats results for display

## 🎯 Usage

### Selecting Analysis Mode

1. Open the web interface at `http://localhost:7860`
2. Select your desired analysis mode:
   - **🏨 Hotel Corridor Inspector** - For hotel monitoring
   - **🚗 Road Accident Detector** - For traffic analysis

### Image Analysis

1. Navigate to the **📸 Image Analysis** tab
2. Upload an image
3. Click **Analyze Image**
4. Review the detailed analysis report

### Video Analysis

1. Navigate to the **🎬 Video Analysis** tab
2. Upload video footage (MP4, AVI, MOV, WEBM)
3. Click **Analyze Video**
4. The system extracts 8 key frames and analyzes them
5. Review the comprehensive analysis report

### Live Monitoring

1. Navigate to the **📹 Live Monitor** tab
2. Grant webcam permissions
3. The system continuously analyzes the feed
4. Real-time alerts for detected issues

## 🔧 Configuration

### Supported VLM Models

- **Qwen3-VL-30B**
- **GPT-4 Vision**
- **LLaVA**
- **Any OpenAI-compatible VLM API**

### Video Processing

The system extracts frames from videos for analysis. You can customize frame extraction:

```python
# In app.py or when using the service directly
result = analysis_service.analyze_video(video_path, mode, num_frames=12)  # Extract 12 frames instead of 8
```

### Adding New Analysis Modes

Create a new analyzer by implementing the `AnalyzerPlugin` interface:

```python
# src/analyzers/my_analyzer.py
from src.domain.interfaces import AnalyzerPlugin
from src.domain.models import AnalysisResult

class MyCustomAnalyzer(AnalyzerPlugin):
    @property
    def name(self) -> str:
        return "My Custom Analyzer"
    
    @property
    def description(self) -> str:
        return "Description of what this analyzer does"
    
    def get_system_prompt(self) -> str:
        return "Your AI instructions here..."
    
    def get_response_format(self) -> str:
        return "Expected JSON format description..."
    
    def parse_response(self, raw_response: dict) -> AnalysisResult:
        return AnalysisResult(
            alert_required=raw_response["alert_required"],
            severity=raw_response["severity"],
            items_detected=raw_response["items_detected"],
            summary=raw_response["summary"],
            metadata=raw_response.get("metadata", {})
        )
    
    def format_output(self, result: AnalysisResult) -> str:
        # Format the output for display
        return f"Status: {result.summary}"
```

Then register it in `analysis_service.py`:

```python
from src.analyzers.my_analyzer import MyCustomAnalyzer
from src.domain.models import AnalysisMode

# Add to AnalysisMode enum
class AnalysisMode(str, Enum):
    HOTEL_CORRIDOR = "hotel_corridor"
    ROAD_ACCIDENT = "road_accident"
    MY_CUSTOM = "my_custom"  # Add new mode

# Register in AnalysisService
self.analyzers[AnalysisMode.MY_CUSTOM] = MyCustomAnalyzer()
```

### Notification Channels

Currently supports console notifications. Extend by implementing the `NotificationProvider` interface:

```python
class CustomNotificationProvider(NotificationProvider):
    def send(self, message: str) -> None:
        # Your notification logic
        pass
```

## 📊 Example Output

### Hotel Corridor Analysis
```
🚨 ALERT - HOUSEKEEPING REQUIRED

🟠 Severity: HIGH

📋 Items Detected:
  • Luggage bag
  • Room service tray
  • Shoes

📝 Analysis Summary:
Multiple items detected outside room 305. A large luggage bag 
and pair of shoes are visible near the door. An uncollected 
room service tray is positioned in the hallway.

🎯 Confidence: 92.5%

🚪 Affected Rooms: 305
⚠️ Areas of Concern: Hallway obstruction, uncollected items
```

### Road Accident Analysis
```
🚨 ACCIDENT DETECTED - EMERGENCY RESPONSE REQUIRED

🔴 Severity: CRITICAL

🚗 Detected Issues:
  • Multi-vehicle collision
  • Vehicle damage - severe
  • Road blockage
  • Possible injuries

📝 Incident Analysis:
Serious collision involving 2-3 vehicles detected. Significant 
vehicle damage visible. Road appears completely blocked. 
Emergency response required immediately.

🎯 Detection Confidence: 95.8%

==================================================
📊 INCIDENT DETAILS
==================================================
🚙 Vehicles Involved: 3
🏥 Injuries Suspected: ⚠️ YES
🚦 Road Blocked: 🚧 YES
🔥 Fire/Smoke Detected: ✅ NO

🚑 Emergency Services Required:
  • Ambulance
  • Police
  • Traffic management
```

## 🛠️ Development

### Running Tests
```bash
pytest tests/
```

### Code Style
```bash
# Format code
black src/

# Lint
pylint src/
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Qwen Team** - For the powerful Qwen3-VL-30B model
- **Gradio** - For the excellent web interface framework
- **OpenCV** - For video processing capabilities

## 📧 Contact

For questions and support, please open an issue on GitHub.

## 🔮 Future Enhancements

- [ ] Additional analysis modes:
  - 🏭 Industrial safety monitoring
  - 🛒 Retail theft detection
  - 🚧 Construction site safety
  - 🏥 Healthcare facility monitoring
- [ ] RTSP stream integration for IP cameras
- [ ] Multi-camera support with zone management
- [ ] Historical analytics dashboard
- [ ] Email/SMS/Slack notification providers
- [ ] Custom detection zones and ROI
- [ ] Integration with hotel/facility management systems
- [ ] Mobile app for field staff
- [ ] Real-time alerting with webhook support
- [ ] Multi-language support
- [ ] Advanced analytics and reporting

## ⚠️ Disclaimer

This system is designed to assist monitoring operations and should not be relied upon as the sole method of surveillance or safety monitoring. Human oversight is recommended for critical decisions.

---

**Made with ❤️ for intelligent visual monitoring | Extensible Plugin Architecture**
