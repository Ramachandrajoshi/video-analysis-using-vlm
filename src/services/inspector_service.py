import logging
from typing import Optional
from src.domain.models import InspectionResult
from src.infrastructure.vlm_client import VLMClient
from src.domain.interfaces import NotificationProvider

logger = logging.getLogger(__name__)

class InspectorService:
    def __init__(self, vlm_client: VLMClient, notification_provider: NotificationProvider):
        self.vlm_client = vlm_client
        self.notification_provider = notification_provider

    def process_image(self, image_path: str) -> Optional[InspectionResult]:
        logger.info(f"Processing image: {image_path}")
        
        result = self.vlm_client.inspect_image(image_path)
        
        if result and result.notify_house_keeper:
            message = f"Items found in corridor: {', '.join(result.items_found)}"
            self.notification_provider.send(message)
            
        return result
    
    def process_video(self, video_path: str) -> Optional[InspectionResult]:
        """Process video file for inspection"""
        logger.info(f"Processing video: {video_path}")
        
        result = self.vlm_client.inspect_video(video_path)
        
        if result and result.notify_house_keeper:
            items = ', '.join(result.items_found) if result.items_found else 'suspicious activity'
            message = f"Video analysis alert - Items/Activity detected: {items}"
            if result.summary:
                message += f"\nSummary: {result.summary}"
            self.notification_provider.send(message)
            
        return result
