import logging
from typing import Optional, Dict
from src.domain.models import AnalysisResult, AnalysisMode
from src.infrastructure.vlm_client import VLMClient
from src.domain.interfaces import NotificationProvider, AnalyzerPlugin
from src.analyzers.hotel_analyzer import HotelCorridorAnalyzer
from src.analyzers.road_accident_analyzer import RoadAccidentAnalyzer

logger = logging.getLogger(__name__)

class AnalysisService:
    """Generic analysis service that supports multiple analyzer plugins"""
    
    def __init__(self, vlm_client: VLMClient, notification_provider: NotificationProvider):
        self.vlm_client = vlm_client
        self.notification_provider = notification_provider
        
        # Register available analyzers
        self.analyzers: Dict[AnalysisMode, AnalyzerPlugin] = {
            AnalysisMode.HOTEL_CORRIDOR: HotelCorridorAnalyzer(),
            AnalysisMode.ROAD_ACCIDENT: RoadAccidentAnalyzer()
        }
    
    def get_analyzer(self, mode: AnalysisMode) -> AnalyzerPlugin:
        """Get the analyzer for the specified mode"""
        return self.analyzers.get(mode)
    
    def get_available_modes(self) -> Dict[str, str]:
        """Get all available analysis modes with their descriptions"""
        return {
            mode.value: analyzer.description
            for mode, analyzer in self.analyzers.items()
        }
    
    def analyze_image(self, image_path: str, mode: AnalysisMode) -> Optional[AnalysisResult]:
        """Analyze an image using the specified analyzer mode"""
        logger.info(f"Analyzing image with mode: {mode.value}")
        
        analyzer = self.get_analyzer(mode)
        if not analyzer:
            logger.error(f"No analyzer found for mode: {mode.value}")
            return None
        
        result = self.vlm_client.analyze_with_plugin(image_path, analyzer, is_video=False)
        
        if result and result.alert_required:
            message = self._build_notification_message(analyzer.name, result)
            self.notification_provider.send(message)
        
        return result
    
    def analyze_video(self, video_path: str, mode: AnalysisMode, num_frames: int = 8) -> Optional[AnalysisResult]:
        """Analyze a video using the specified analyzer mode"""
        logger.info(f"Analyzing video with mode: {mode.value}")
        
        analyzer = self.get_analyzer(mode)
        if not analyzer:
            logger.error(f"No analyzer found for mode: {mode.value}")
            return None
        
        result = self.vlm_client.analyze_with_plugin(video_path, analyzer, is_video=True, num_frames=num_frames)
        
        if result and result.alert_required:
            message = self._build_notification_message(analyzer.name, result)
            self.notification_provider.send(message)
        
        return result
    
    def _build_notification_message(self, analyzer_name: str, result: AnalysisResult) -> str:
        """Build notification message from analysis result"""
        items = ', '.join(result.items_detected) if result.items_detected else 'issue detected'
        message = f"[{analyzer_name}] ALERT ({result.severity.upper()}): {items}"
        if result.summary:
            message += f"\n{result.summary}"
        return message
