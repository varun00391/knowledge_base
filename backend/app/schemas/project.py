from datetime import datetime

from pydantic import BaseModel, Field


class ProjectCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)


class ProjectResponse(BaseModel):
    project_id: str
    name: str
    description: str
    created_at: datetime


class ProjectStatsResponse(BaseModel):
    total_files: int = 0
    total_size: int = 0
    processed_files: int = 0
    pending_files: int = 0


class ProjectDetailResponse(ProjectResponse):
    stats: ProjectStatsResponse
