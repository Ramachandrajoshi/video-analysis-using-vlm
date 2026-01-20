# Architecture Migration Guide

## Overview
The project has been refactored from a single-purpose hotel corridor monitoring system to a **multi-purpose AI visual analysis platform** with a plugin-based architecture.

## Key Changes

### 1. New Plugin System

**Before:** Hard-coded hotel inspection logic
**After:** Extensible analyzer plugins implementing `AnalyzerPlugin` interface

### 2. Standard Response Format

All analyzers now return `AnalysisResult` with:
- `alert_required`: Boolean flag for notifications
- `severity`: "low" | "medium" | "high" | "critical"
- `items_detected`: List of detected items/issues
- `summary`: Detailed description
- `confidence`: Optional confidence score (0-1)
- `metadata`: Analyzer-specific additional data

### 3. Available Analyzers

#### HotelCorridorAnalyzer
- Monitors hotel corridors
- Detects items outside rooms
- Assesses housekeeping compliance

#### RoadAccidentAnalyzer
- Detects traffic accidents
- Assesses severity
- Identifies emergency needs

### 4. New Architecture Components

```
src/
├── domain/
│   ├── models.py
│   │   ├── AnalysisMode (enum)
│   │   ├── AnalysisResult (standard format)
│   │   └── InspectionResult (legacy)
│   └── interfaces.py
│       ├── AnalyzerPlugin (interface)
│       └── NotificationProvider
├── analyzers/
│   ├── hotel_analyzer.py
│   └── road_accident_analyzer.py
└── services/
    ├── analysis_service.py (new - plugin orchestration)
    └── inspector_service.py (legacy - backward compatibility)
```

### 5. VLM Client Updates

**New Method:** `analyze_with_plugin(image_path, analyzer, is_video, num_frames)`
- Generic analysis method that works with any analyzer
- Constructs prompts from analyzer's system_prompt + response_format
- Handles both images and videos

**Legacy Methods Preserved:**
- `inspect_image()` - Still works for backward compatibility
- `inspect_video()` - Still works for backward compatibility

### 6. UI Improvements

- Mode selector at the top
- Unified interface for all analysis types
- Better visual organization with tabs
- Copy button for reports
- About page explaining available modes

## Adding New Analysis Modes

### Step 1: Create Analyzer Plugin

```python
# src/analyzers/my_analyzer.py
from src.domain.interfaces import AnalyzerPlugin
from src.domain.models import AnalysisResult

class MyAnalyzer(AnalyzerPlugin):
    @property
    def name(self) -> str:
        return "My Analyzer"
    
    @property
    def description(self) -> str:
        return "What this analyzer does"
    
    def get_system_prompt(self) -> str:
        return "AI instructions..."
    
    def get_response_format(self) -> str:
        return "JSON format description..."
    
    def parse_response(self, raw: dict) -> AnalysisResult:
        return AnalysisResult(...)
    
    def format_output(self, result: AnalysisResult) -> str:
        return "Formatted output..."
```

### Step 2: Add to AnalysisMode Enum

```python
# src/domain/models.py
class AnalysisMode(str, Enum):
    HOTEL_CORRIDOR = "hotel_corridor"
    ROAD_ACCIDENT = "road_accident"
    MY_MODE = "my_mode"  # Add here
```

### Step 3: Register in AnalysisService

```python
# src/services/analysis_service.py
from src.analyzers.my_analyzer import MyAnalyzer

def __init__(self, ...):
    self.analyzers = {
        AnalysisMode.HOTEL_CORRIDOR: HotelCorridorAnalyzer(),
        AnalysisMode.ROAD_ACCIDENT: RoadAccidentAnalyzer(),
        AnalysisMode.MY_MODE: MyAnalyzer()  # Register here
    }
```

### Step 4: Update UI

```python
# app.py
mode_selector = gr.Radio(
    choices=[
        ("🏨 Hotel", AnalysisMode.HOTEL_CORRIDOR.value),
        ("🚗 Accident", AnalysisMode.ROAD_ACCIDENT.value),
        ("🆕 My Mode", AnalysisMode.MY_MODE.value),  # Add here
    ],
    ...
)
```

## Standard Response Format Contract

Every analyzer must return this structure:

```json
{
  "alert_required": true,
  "severity": "high",
  "items_detected": ["item1", "item2"],
  "summary": "Detailed description",
  "confidence": 0.95,
  "metadata": {
    // Analyzer-specific fields
  }
}
```

## Backward Compatibility

All legacy code continues to work:
- `InspectorService` still available
- `inspect_image()` and `inspect_video()` methods preserved
- `InspectionResult` model maintained

## Benefits

1. **Extensibility**: Add new analyzers without modifying core code
2. **Consistency**: Standard format across all analyzers
3. **Maintainability**: Clear separation of concerns
4. **Testability**: Each analyzer can be tested independently
5. **Scalability**: Easy to add new features and modes
6. **Reusability**: VLM client works with any analyzer

## Migration Notes

- Old code using `InspectorService` will continue to work
- New code should use `AnalysisService` with mode selection
- Response format is now standardized but more flexible
- Plugin system allows community contributions
