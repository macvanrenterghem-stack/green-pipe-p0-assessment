"""
Pydantic data models for the Merchant Data Quality Assessment application
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator


class IntegrationType(str, Enum):
    """Merchant integration types"""
    FLAT_FILE = "Flat-file"
    API = "API"
    PROVIDER = "Provider"


class ValidationStatus(str, Enum):
    """Validation result statuses"""
    PASS = "PASS"
    FAIL = "FAIL"
    WARNING = "WARNING"
    NOT_APPLICABLE = "N/A"


class OverallResult(str, Enum):
    """Overall assessment result"""
    PASS = "PASS"
    FAIL = "FAIL"
    NEEDS_REVIEW = "NEEDS_REVIEW"


class DoorDashField(BaseModel):
    """Configuration for a DoorDash field"""
    name: str
    display_name: str
    required: bool
    min_coverage: Optional[float] = None
    description: str
    vertical_specific: bool = False

    class Config:
        frozen = True


class AssessmentConfig(BaseModel):
    """Configuration for running an assessment"""
    merchant_name: str = Field(..., min_length=1)
    merchant_id: Optional[str] = None
    integration_type: IntegrationType
    vertical: Optional[str] = None
    epm_name: str = Field(..., min_length=1)
    epm_email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    upload_filename: str = Field(..., min_length=1)
    total_skus: int = Field(..., gt=0)

    @field_validator('vertical')
    @classmethod
    def validate_vertical(cls, v):
        from config import VERTICALS
        if v and v not in VERTICALS:
            raise ValueError(f"Invalid vertical. Must be one of: {VERTICALS}")
        return v


class ColumnMapping(BaseModel):
    """Mapping from merchant column to DoorDash field"""
    merchant_column: str
    doordash_field: str


class ValidationResult(BaseModel):
    """Result from validating a single attribute"""
    attribute_name: str
    attribute_display_name: str
    required_type: str  # "Required", "Nice To Have", "Required on Specific Verticals Only"
    min_coverage_pct: Optional[float] = None
    actual_coverage_pct: float
    skus_with_data: int
    skus_missing_data: int
    duplicate_count: int = 0
    validation_status: ValidationStatus
    issues_found: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    sample_bad_data: List[str] = Field(default_factory=list)
    sample_good_data: List[str] = Field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage"""
        return {
            "attribute_name": self.attribute_name,
            "attribute_display_name": self.attribute_display_name,
            "required_type": self.required_type,
            "min_coverage_pct": self.min_coverage_pct,
            "actual_coverage_pct": self.actual_coverage_pct,
            "skus_with_data": self.skus_with_data,
            "skus_missing_data": self.skus_missing_data,
            "duplicate_count": self.duplicate_count,
            "validation_status": self.validation_status.value,
            "issues_found": "|".join(self.issues_found),
            "recommendations": "|".join(self.recommendations),
        }


class DataQualityIssue(BaseModel):
    """A specific data quality issue found during validation"""
    attribute_name: str
    issue_type: str  # 'missing', 'duplicate', 'invalid_format', 'broken_url', 'default_value'
    sample_value: Optional[str] = None
    affected_sku_count: int
    severity: str  # 'critical', 'high', 'medium', 'low'

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage"""
        return {
            "attribute_name": self.attribute_name,
            "issue_type": self.issue_type,
            "sample_value": self.sample_value,
            "affected_sku_count": self.affected_sku_count,
            "severity": self.severity,
        }


class Assessment(BaseModel):
    """Complete assessment record"""
    assessment_id: str
    merchant_name: str
    merchant_id: Optional[str] = None
    integration_type: IntegrationType
    vertical: Optional[str] = None
    epm_name: str
    epm_email: str
    upload_filename: str
    total_skus: int
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    status: str = "completed"  # 'in_progress', 'completed', 'failed'
    overall_result: Optional[OverallResult] = None
    notes: Optional[str] = None

    # Related data (not stored in main table)
    column_mappings: Dict[str, str] = Field(default_factory=dict)
    validation_results: List[ValidationResult] = Field(default_factory=list)
    data_quality_issues: List[DataQualityIssue] = Field(default_factory=list)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage (main table only)"""
        return {
            "assessment_id": self.assessment_id,
            "merchant_name": self.merchant_name,
            "merchant_id": self.merchant_id,
            "integration_type": self.integration_type.value,
            "vertical": self.vertical,
            "epm_name": self.epm_name,
            "epm_email": self.epm_email,
            "upload_filename": self.upload_filename,
            "total_skus": self.total_skus,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "status": self.status,
            "overall_result": self.overall_result.value if self.overall_result else None,
            "notes": self.notes,
        }


class AssessmentSummary(BaseModel):
    """Summary information for displaying in lists"""
    assessment_id: str
    merchant_name: str
    integration_type: str
    vertical: Optional[str]
    epm_name: str
    created_at: datetime
    overall_result: Optional[str]
    total_skus: int

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }
