from src.domain.interfaces import AnalyzerPlugin
from src.domain.models import AnalysisResult
from typing import Dict, Any

class HotelCorridorAnalyzer(AnalyzerPlugin):
    """Analyzer for hotel corridor monitoring and housekeeping compliance"""
    
    @property
    def name(self) -> str:
        return "Hotel Corridor Inspector"
    
    @property
    def description(self) -> str:
        return "Monitors hotel corridors for items left outside rooms and housekeeping compliance"
    
    def get_system_prompt(self) -> str:
        return (
            "You are a Hotel Housekeeping Inspector AI. Analyze the provided CCTV camera image(s) "
            "or video frames of a hotel corridor. Your task is to:\n"
            "1. Identify any items laying outside of room doors that look odd or inappropriate for guests\n"
            "2. Detect housekeeping carts, luggage, shoes, trash, or any other items in the corridor\n"
            "3. Assess if the corridor appears clean and well-maintained\n"
            "4. Determine if housekeeping staff should be notified\n\n"
            "Provide a thorough analysis focusing on cleanliness, safety, and guest experience."
        )
    
    def get_response_format(self) -> str:
        return (
            "Respond in JSON format:\n"
            "{\n"
            '  "alert_required": boolean,\n'
            '  "severity": "low" | "medium" | "high" | "critical",\n'
            '  "items_detected": [list of items found],\n'
            '  "summary": "detailed observation of the corridor condition",\n'
            '  "confidence": 0.0 to 1.0,\n'
            '  "metadata": {"room_numbers": [], "areas_of_concern": []}\n'
            "}"
        )
    
    def parse_response(self, raw_response: dict) -> AnalysisResult:
        """Parse VLM response into AnalysisResult"""
        return AnalysisResult(
            alert_required=raw_response.get("alert_required", False),
            severity=raw_response.get("severity", "low"),
            items_detected=raw_response.get("items_detected", []),
            summary=raw_response.get("summary", "No analysis available"),
            confidence=raw_response.get("confidence"),
            metadata=raw_response.get("metadata", {})
        )
    
    def format_output(self, result: AnalysisResult) -> str:
        """Format analysis result for display"""
        status_emoji = "🚨" if result.alert_required else "✅"
        status_text = "ALERT - HOUSEKEEPING REQUIRED" if result.alert_required else "ALL CLEAR"
        
        severity_colors = {
            "low": "🟢",
            "medium": "🟡",
            "high": "🟠",
            "critical": "🔴"
        }
        
        output = f"{status_emoji} {status_text}\n"
        output += f"\n{severity_colors.get(result.severity, '⚪')} Severity: {result.severity.upper()}\n"
        output += f"\n📋 Items Detected:\n"
        
        if result.items_detected:
            for item in result.items_detected:
                output += f"  • {item}\n"
        else:
            output += "  • None\n"
        
        output += f"\n📝 Analysis Summary:\n{result.summary}\n"
        
        if result.confidence:
            output += f"\n🎯 Confidence: {result.confidence * 100:.1f}%\n"
        
        if result.metadata:
            if "room_numbers" in result.metadata and result.metadata["room_numbers"]:
                output += f"\n🚪 Affected Rooms: {', '.join(map(str, result.metadata['room_numbers']))}\n"
            if "areas_of_concern" in result.metadata and result.metadata["areas_of_concern"]:
                output += f"\n⚠️ Areas of Concern: {', '.join(result.metadata['areas_of_concern'])}\n"
        
        return output
