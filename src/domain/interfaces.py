from abc import ABC, abstractmethod
from typing import Optional
from src.domain.models import AnalysisResult

class NotificationProvider(ABC):
    @abstractmethod
    def send(self, message: str) -> None:
        """Send a notification to the target channel."""
        pass

class AnalyzerPlugin(ABC):
    """Abstract base class for analysis plugins"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the analyzer"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Description of what this analyzer does"""
        pass
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Get the system prompt for this analyzer"""
        pass
    
    @abstractmethod
    def get_response_format(self) -> str:
        """Get the expected JSON response format"""
        pass
    
    @abstractmethod
    def parse_response(self, raw_response: dict) -> AnalysisResult:
        """Parse the raw VLM response into AnalysisResult"""
        pass
    
    @abstractmethod
    def format_output(self, result: AnalysisResult) -> str:
        """Format the analysis result for display"""
        pass
