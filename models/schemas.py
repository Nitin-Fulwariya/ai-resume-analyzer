from pydantic import BaseModel, Field
from typing import List, Optional

class SkillGap(BaseModel):
    skill: str
    importance: str
    reason: str

class ResumeAnalysisResponse(BaseModel):
    ats_score: int = Field(..., description="Estimated ATS score out of 100")
    matching_skills: List[str] = Field(..., description="Skills from the job description found in the resume")
    missing_skills: List[str] = Field(..., description="Skills from the job description missing from the resume")
    skill_gaps: List[SkillGap] = Field(..., description="Detailed analysis of missing skills")
    improvement_suggestions: List[str] = Field(..., description="Actionable suggestions to improve the resume")
