# 🏨 Hotel Corridor Watcher

An AI-powered visual monitoring system for hotel corridor compliance using Vision Language Models (VLM). This system automatically inspects CCTV footage to detect items left outside room doors and identifies suspicious activities, helping housekeeping staff maintain corridor cleanliness and safety standards.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## ✨ Features

- **📸 Image Analysis** - Upload CCTV snapshots for instant corridor inspection
- **🎬 Video Analysis** - Comprehensive video footage analysis with frame extraction
- **📹 Live Stream Monitoring** - Real-time webcam/IP camera integration
- **🤖 AI-Powered Detection** - Leverages Vision Language Models (Qwen3-VL-30B)
- **🔔 Smart Notifications** - Automatic alerts for housekeeping staff
- **🎯 Clean Architecture** - Domain-driven design with dependency injection

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- VLM API endpoint (Ollama, OpenAI, or compatible service)
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/hotel_coridor_watcher.git
cd hotel_coridor_watcher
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

The project follows clean architecture principles with clear separation of concerns:

```
hotel_coridor_watcher/
├── app.py                      # Gradio web interface
├── requirements.txt            # Python dependencies
├── .env                        # Environment configuration
├── .gitignore                 # Git ignore rules
└── src/
    ├── domain/                # Business logic layer
    │   ├── interfaces.py      # Abstract interfaces
    │   └── models.py          # Domain models (Pydantic)
    ├── infrastructure/        # External services
    │   ├── vlm_client.py      # VLM API client
    │   └── notifications.py   # Notification providers
    └── services/              # Application services
        └── inspector_service.py  # Main inspection logic
```

### Key Components

- **VLMClient** - Handles communication with Vision Language Model APIs
- **InspectorService** - Orchestrates inspection workflow
- **NotificationProvider** - Sends alerts to housekeeping staff
- **InspectionResult** - Domain model for analysis results

## 🎯 Usage

### Image Analysis

1. Navigate to the **📸 Image Upload** tab
2. Upload a CCTV corridor snapshot
3. Click **Inspect Corridor**
4. Review the analysis report

### Video Analysis

1. Navigate to the **🎬 Video Upload** tab
2. Upload video footage (MP4, AVI, MOV, WEBM)
3. Click **Analyze Video**
4. The system extracts 8 key frames and analyzes them
5. Review the comprehensive analysis report

### Live Monitoring

1. Navigate to the **📹 Live Stream** tab
2. Grant webcam permissions
3. The system continuously analyzes the feed
4. Real-time alerts for detected items

## 🔧 Configuration

### Supported VLM Models

- **Qwen3-VL-30B** (Recommended)
- **GPT-4 Vision**
- **LLaVA**
- **Any OpenAI-compatible VLM API**

### Video Processing

The system extracts frames from videos for analysis. You can customize frame extraction:

```python
# In vlm_client.py
def inspect_video(self, video_path: str, num_frames: int = 8):
    # Adjust num_frames for more/fewer frames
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

```
Status: 🚨 ALERT SENT
Items Found: Luggage, Cleaning cart, Shoes

Detailed Analysis:
Multiple items detected outside room 305. A luggage bag 
and pair of shoes are visible near the door. A cleaning 
cart is positioned in the hallway blocking partial access.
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

- [ ] RTSP stream integration for IP cameras
- [ ] Multi-camera support
- [ ] Historical analytics dashboard
- [ ] Email/SMS notification providers
- [ ] Custom detection zones
- [ ] Integration with hotel management systems
- [ ] Mobile app for housekeeping staff

## ⚠️ Disclaimer

This system is designed to assist housekeeping operations and should not be relied upon as the sole method of monitoring. Human oversight is recommended for critical decisions.

---

**Made with ❤️ for the hospitality industry**
