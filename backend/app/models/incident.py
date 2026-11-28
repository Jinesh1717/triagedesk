from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class ThreatCategory(str, Enum):
    BRUTE_FORCE = "Brute Force"
    PHISHING = "Phishing"
    MALWARE = "Malware"
    PRIVILEGE_ESCALATION = "Privilege Escalation"
    DATA_EXFILTRATION = "Data Exfiltration"
    RECON_PORT_SCAN = "Recon/Port Scan"
    BENIGN_FALSE_POSITIVE = "Benign/False Positive"

class Severity(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    INFO = "Info"

class MitreTechnique(BaseModel):
    id: str
    name: str
    tactic: str
    description: str

class ScoreBreakdown(BaseModel):
    category_score: float = Field(..., description="Weight based on threat category (0-100)")
    asset_score: float = Field(..., description="Weight based on highest affected asset criticality (0-100)")
    confidence_score: float = Field(..., description="Classifier confidence (0-100)")
    volume_score: float = Field(..., description="Signal volume / burst factor (0-100)")
    formula_explanation: str = Field(..., description="Human readable explanation of weighted components")
    final_score: int = Field(..., description="Calculated 0-100 risk score")

class RecommendedAction(BaseModel):
    action_id: str
    title: str
    description: str
    category: str  # Containment, Eradication, Investigation, Hardening
    requires_human_approval: bool = True
    suggested_command_or_step: Optional[str] = None
    priority: str = "P1"

class IncidentTimelineItem(BaseModel):
    timestamp: str
    event_id: str
    description: str
    severity: Severity = Severity.INFO
    source: str

class EvidenceItem(BaseModel):
    ioc_type: str
    value: str
    context: str
    reputation: Optional[str] = "unknown"
    threat_details: Optional[Dict[str, Any]] = None

class AnalystReviewStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class AnalystReview(BaseModel):
    incident_id: str
    analyst_name: str
    status: AnalystReviewStatus
    comments: str
    reviewed_at: str

class TriageReport(BaseModel):
    title: str
    generated_at: str
    incident_id: str
    executive_summary: str
    threat_category: ThreatCategory
    severity: Severity
    risk_score: int
    score_breakdown: ScoreBreakdown
    mitre_techniques: List[MitreTechnique]
    affected_assets: List[Dict[str, Any]]
    timeline: List[IncidentTimelineItem]
    evidence: List[EvidenceItem]
    pattern_findings: List[str]
    recommended_actions: List[RecommendedAction]
    open_questions: List[str]
    markdown_content: str
    simulation_badge: str = "Simulation mode – read-only, no actions executed"
    analyst_review: Optional[AnalystReview] = None
    degraded_execution_notes: Optional[str] = None

class Incident(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    status: str = "RECEIVED"
    threat_category: Optional[ThreatCategory] = None
    severity: Optional[Severity] = None
    risk_score: int = 0
    confidence: float = 0.0
    reasoning: Optional[str] = None
    affected_assets: List[str] = Field(default_factory=list)
    alert_ids: List[str] = Field(default_factory=list)
    report: Optional[TriageReport] = None
    score_breakdown: Optional[ScoreBreakdown] = None
    mitre_techniques: List[MitreTechnique] = Field(default_factory=list)
    analyst_review: Optional[AnalystReview] = None
