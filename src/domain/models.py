from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class AnalysisMode(str, Enum):
    """Available analysis modes"""
    HOTEL_CORRIDOR = "hotel_corridor"
    ROAD_ACCIDENT = "road_accident"

class AnalysisResult(BaseModel):
    """Standard analysis result format for all analyzers"""
    alert_required: bool = Field(..., description="Whether an alert should be sent")
    severity: str = Field(..., description="Severity level: low, medium, high, critical")
    items_detected: List[str] = Field(default_factory=list, description="List of items/issues detected")
    summary: str = Field(..., description="Detailed summary of the analysis")
    confidence: Optional[float] = Field(None, description="Confidence score (0-1)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional analyzer-specific data")

# Legacy model for backward compatibility
class InspectionResult(BaseModel):
    notify_house_keeper: bool = Field(..., description="Whether to alert housekeeping")
    items_found: List[str] = Field(default_factory=list, description="List of items found in the corridor")
    summary: Optional[str] = Field(None, description="Detailed summary of the analysis")
