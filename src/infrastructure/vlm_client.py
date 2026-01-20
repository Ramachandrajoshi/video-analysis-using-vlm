import base64
import json
import re
import logging
import os
import tempfile
from typing import Optional, Dict, Any, List
from openai import OpenAI
from src.domain.models import AnalysisResult, InspectionResult
from src.domain.interfaces import AnalyzerPlugin

logger = logging.getLogger(__name__)

class VLMClient:
    def __init__(self, base_url: str, api_key: str, model_name: str):
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.model_name = model_name

    def _encode_image(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    
    def _extract_frames(self, video_path: str, num_frames: int = 8) -> List[str]:
        """Extract frames from video file using OpenCV"""
        try:
            import cv2
        except ImportError:
            logger.error("OpenCV not installed. Install with: pip install opencv-python")
            raise ImportError("opencv-python is required for video processing")
        
        frames_base64 = []
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            logger.error(f"Failed to open video file: {video_path}")
            return []
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        duration = total_frames / fps if fps > 0 else 0
        
        logger.info(f"Video: {total_frames} frames, {fps} fps, {duration:.2f}s duration")
        
        # Extract frames evenly distributed across the video
        frame_indices = [int(i * total_frames / num_frames) for i in range(num_frames)]
        
        for frame_idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            
            if ret:
                # Convert frame to JPEG and encode to base64
                _, buffer = cv2.imencode('.jpg', frame)
                frame_base64 = base64.b64encode(buffer).decode('utf-8')
                frames_base64.append(frame_base64)
            else:
                logger.warning(f"Failed to read frame at index {frame_idx}")
        
        cap.release()
        logger.info(f"Extracted {len(frames_base64)} frames from video")
        return frames_base64

    def analyze_with_plugin(self, image_path: str, analyzer: AnalyzerPlugin, is_video: bool = False, num_frames: int = 8) -> Optional[AnalysisResult]:
        """Generic analysis method that works with any analyzer plugin"""
        try:
            # Build the complete prompt
            full_prompt = f"{analyzer.get_system_prompt()}\n\n{analyzer.get_response_format()}"
            
            if is_video:
                logger.info(f"Starting video analysis with {analyzer.name}")
                frames_base64 = self._extract_frames(image_path, num_frames)
                
                if not frames_base64:
                    logger.error("No frames extracted from video")
                    return None
                
                # Build content array with text prompt and all frames
                content = [{"type": "text", "text": full_prompt}]
                for frame_base64 in frames_base64:
                    content.append({
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{frame_base64}"},
                    })
            else:
                logger.info(f"Starting image analysis with {analyzer.name}")
                base64_image = self._encode_image(image_path)
                content = [
                    {"type": "text", "text": full_prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
                    },
                ]
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": content,
                    }
                ],
                response_format={"type": "json_object"} if "gpt-4o" in self.model_name else None
            )

            raw_content = response.choices[0].message.content
            parsed_json = self._parse_json_content(raw_content)
            
            if parsed_json:
                return analyzer.parse_response(parsed_json)
            return None

        except ImportError as e:
            logger.error(f"Missing dependency: {e}")
            return None
        except Exception as e:
            logger.error(f"VLM analysis failed: {e}")
            return None
    
    def _parse_json_content(self, content: str) -> Optional[dict]:
        """Extract and parse JSON from VLM response"""
        try:
            # Handle potential markdown code blocks
            json_str = content
            if "```json" in content:
                json_str = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL).group(1)
            elif "```" in content:
                json_str = re.search(r"```\s*(.*?)\s*```", content, re.DOTALL).group(1)
            
            return json.loads(json_str)
        except Exception as e:
            logger.error(f"Failed to parse JSON response: {e}. Content: {content}")
            return None

    # Legacy methods for backward compatibility
    def inspect_image(self, image_path: str) -> Optional[InspectionResult]:
        """Legacy method - use analyze_with_plugin instead"""
        try:
            system_prompt = (
                "You are Hotels House Keeping inspector. I'm providing a CCTV camera image "
                "of a hotel corridor, inspect the image and answer me if any items are laying "
                "outside of room doors which looks odd to our guest. Respond in JSON format: "
                "{'notify_house_keeper': boolean, 'items_found': []}."
            )
            base64_image = self._encode_image(image_path)
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": system_prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
                            },
                        ],
                    }
                ],
                response_format={"type": "json_object"} if "gpt-4o" in self.model_name else None
            )

            raw_content = response.choices[0].message.content
            return self._parse_json_response(raw_content)

        except Exception as e:
            logger.error(f"VLM API call failed: {e}")
            return None

    def inspect_video(self, video_path: str, num_frames: int = 8) -> Optional[InspectionResult]:
        """Legacy method - use analyze_with_plugin instead"""
        try:
            video_prompt = (
                "You are Hotels House Keeping inspector. I'm providing multiple frames from a CCTV video footage "
                "of a hotel corridor. Analyze these frames thoroughly and identify if any items are laying "
                "outside of room doors which looks odd to our guests, or if there are any suspicious activities. "
                "Look for patterns across the frames. Provide a comprehensive analysis. Respond in JSON format: "
                "{'notify_house_keeper': boolean, 'items_found': [], 'summary': 'detailed observation'}."
            )
            logger.info(f"Starting video analysis for: {video_path}")
            
            # Extract frames from video
            frames_base64 = self._extract_frames(video_path, num_frames)
            
            if not frames_base64:
                logger.error("No frames extracted from video")
                return None
            
            # Build content array with text prompt and all frames
            content = [{"type": "text", "text": video_prompt}]
            
            for idx, frame_base64 in enumerate(frames_base64):
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{frame_base64}"},
                })
            
            logger.info(f"Sending {len(frames_base64)} frames to VLM for analysis")
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": content,
                    }
                ],
                response_format={"type": "json_object"} if "gpt-4o" in self.model_name else None
            )

            raw_content = response.choices[0].message.content
            return self._parse_json_response(raw_content)

        except ImportError as e:
            logger.error(f"Missing dependency for video processing: {e}")
            return None
        except Exception as e:
            logger.error(f"VLM video analysis failed: {e}")
            return None

    def _parse_json_response(self, content: str) -> Optional[InspectionResult]:
        """Legacy parser for InspectionResult"""
        try:
            # Handle potential markdown code blocks
            json_str = content
            if "```json" in content:
                json_str = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL).group(1)
            elif "```" in content:
                json_str = re.search(r"```\s*(.*?)\s*```", content, re.DOTALL).group(1)
            
            # Clean up potential trailing commas or minor issues
            data = json.loads(json_str)
            return InspectionResult(**data)
        except Exception as e:
            logger.error(f"Failed to parse VLM response: {e}. Content: {content}")
            return None
