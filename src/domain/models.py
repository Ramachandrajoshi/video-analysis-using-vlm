from pydantic import BaseModel, Field
from typing import List, Optional

class InspectionResult(BaseModel):
    notify_house_keeper: bool = Field(..., description="Whether to alert housekeeping")
    items_found: List[str] = Field(default_factory=list, description="List of items found in the corridor")
    summary: Optional[str] = Field(None, description="Detailed summary of the analysis")
