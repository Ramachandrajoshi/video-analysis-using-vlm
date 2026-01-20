from src.domain.interfaces import AnalyzerPlugin
from src.domain.models import AnalysisResult
from typing import Dict, Any

class RoadAccidentAnalyzer(AnalyzerPlugin):
    """Analyzer for road accident detection and severity assessment"""
    
    @property
    def name(self) -> str:
        return "Road Accident Detector"
    
    @property
    def description(self) -> str:
        return "Detects and analyzes road accidents, assesses severity, and identifies emergency response needs"
    
    def get_system_prompt(self) -> str:
        return (
            "You are a Road Safety and Accident Analysis AI. Analyze the provided traffic camera image(s) "
            "or video frames. Your task is to:\n"
            "1. Detect any traffic accidents, collisions, or vehicle incidents\n"
            "2. Identify vehicles involved (type, count, damage level)\n"
            "3. Assess potential injuries or danger to people\n"
            "4. Evaluate road blockages and traffic impact\n"
            "5. Determine if emergency services should be alerted\n"
            "6. Identify hazards like fire, fuel leaks, or unsafe conditions\n\n"
            "Provide a detailed analysis focusing on safety, severity, and immediate response requirements."
        )
    
    def get_response_format(self) -> str:
        return (
            "Respond in JSON format:\n"
            "{\n"
            '  "alert_required": boolean,\n'
            '  "severity": "low" | "medium" | "high" | "critical",\n'
            '  "items_detected": [list of vehicles, hazards, or issues detected],\n'
            '  "summary": "detailed description of the accident scene and conditions",\n'
            '  "confidence": 0.0 to 1.0,\n'
            '  "metadata": {\n'
            '    "vehicles_involved": number,\n'
            '    "injuries_suspected": boolean,\n'
            '    "road_blocked": boolean,\n'
            '    "fire_detected": boolean,\n'
            '    "emergency_services_needed": []\n'
            '  }\n'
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
        status_text = "ACCIDENT DETECTED - EMERGENCY RESPONSE REQUIRED" if result.alert_required else "NO ACCIDENT DETECTED"
        
        severity_colors = {
            "low": "🟢",
            "medium": "🟡",
            "high": "🟠",
            "critical": "🔴"
        }
        
        output = f"{status_emoji} {status_text}\n"
        output += f"\n{severity_colors.get(result.severity, '⚪')} Severity: {result.severity.upper()}\n"
        output += f"\n🚗 Detected Issues:\n"
        
        if result.items_detected:
            for item in result.items_detected:
                output += f"  • {item}\n"
        else:
            output += "  • None - Road appears clear\n"
        
        output += f"\n📝 Incident Analysis:\n{result.summary}\n"
        
        if result.confidence:
            output += f"\n🎯 Detection Confidence: {result.confidence * 100:.1f}%\n"
        
        # Display accident-specific metadata
        if result.metadata:
            output += "\n" + "="*50 + "\n"
            output += "📊 INCIDENT DETAILS\n"
            output += "="*50 + "\n"
            
            if "vehicles_involved" in result.metadata:
                output += f"🚙 Vehicles Involved: {result.metadata['vehicles_involved']}\n"
            
            if "injuries_suspected" in result.metadata:
                injury_status = "⚠️ YES" if result.metadata["injuries_suspected"] else "✅ NO"
                output += f"🏥 Injuries Suspected: {injury_status}\n"
            
            if "road_blocked" in result.metadata:
                blocked_status = "🚧 YES" if result.metadata["road_blocked"] else "✅ NO"
                output += f"🚦 Road Blocked: {blocked_status}\n"
            
            if "fire_detected" in result.metadata:
                fire_status = "🔥 YES" if result.metadata["fire_detected"] else "✅ NO"
                output += f"🔥 Fire/Smoke Detected: {fire_status}\n"
            
            if "emergency_services_needed" in result.metadata and result.metadata["emergency_services_needed"]:
                output += f"\n🚑 Emergency Services Required:\n"
                for service in result.metadata["emergency_services_needed"]:
                    output += f"  • {service}\n"
        
        return output
