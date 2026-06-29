from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class FamilyContact(BaseModel):
    name: str
    relationship: str = "Family"
    email: EmailStr
    phone: str


class IntakeRequest(BaseModel):
    resident_id: str
    resident_name: str
    date_of_birth: str
    state: str
    medical_notes: str
    medications: list[str] = Field(default_factory=list)
    care_plan: str
    family_contact: FamilyContact


class MedicalSummaryOutput(BaseModel):
    summary: str
    risk_flags: list[str] = Field(default_factory=list)
    care_considerations: list[str] = Field(default_factory=list)
    status: Literal["success", "fallback"] = "success"


class ComplianceReviewOutput(BaseModel):
    state: str
    compliance_status: Literal["compliant", "needs_review", "non_compliant"] = "needs_review"
    missing_items: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    status: Literal["success", "fallback"] = "success"


class FamilyWelcomeOutput(BaseModel):
    welcome_summary: str
    family_next_steps: list[str] = Field(default_factory=list)
    status: Literal["success", "fallback"] = "success"


class IntakeResponse(BaseModel):
    resident_id: str
    medical_summary: MedicalSummaryOutput | None = None
    compliance_review: ComplianceReviewOutput | None = None
    family_welcome_summary: FamilyWelcomeOutput | None = None
    incomplete: list[str] = Field(default_factory=list)
    status: Literal["completed", "completed_with_warnings", "failed"] = "completed"
