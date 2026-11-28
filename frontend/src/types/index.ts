export type SeverityLevel = 'Critical' | 'High' | 'Medium' | 'Low' | 'Info';

export type ThreatCategory =
  | 'Brute Force'
  | 'Phishing'
  | 'Malware'
  | 'Privilege Escalation'
  | 'Data Exfiltration'
  | 'Recon/Port Scan'
  | 'Benign/False Positive';

export type WorkflowState =
  | 'RECEIVED'
  | 'PARSING'
  | 'ANALYSED'
  | 'CLASSIFIED'
  | 'PRIORITISED'
  | 'REPORT_DRAFTED'
  | 'AWAITING_ANALYST_REVIEW'
  | 'APPROVED'
  | 'REJECTED'
  | 'RETRYING'
  | 'FAILED';

export interface MitreTechnique {
  id: string;
  name: string;
  tactic: string;
  description: string;
}

export interface ScoreBreakdown {
  category_score: number;
  asset_score: number;
  confidence_score: number;
  volume_score: number;
  formula_explanation: string;
  final_score: number;
}

export interface RecommendedAction {
  action_id: string;
  title: string;
  description: string;
  category: string;
  requires_human_approval: boolean;
  suggested_command_or_step?: string;
  priority: string;
}

export interface TimelineItem {
  timestamp: string;
  event_id: string;
  description: string;
  severity: SeverityLevel;
  source: string;
}

export interface EvidenceItem {
  ioc_type: string;
  value: string;
  context: string;
  reputation: string;
  threat_details?: {
    threat_actor?: string;
    malware_family?: string;
    confidence?: number;
    tags?: string[];
    notes?: string;
  };
}

export interface AnalystReview {
  incident_id: string;
  analyst_name: string;
  status: 'pending' | 'approved' | 'rejected';
  comments: string;
  reviewed_at: string;
}

export interface TriageReport {
  title: string;
  generated_at: string;
  incident_id: string;
  executive_summary: string;
  threat_category: ThreatCategory;
  severity: SeverityLevel;
  risk_score: number;
  score_breakdown: ScoreBreakdown;
  mitre_techniques: MitreTechnique[];
  affected_assets: any[];
  timeline: TimelineItem[];
  evidence: EvidenceItem[];
  pattern_findings: string[];
  recommended_actions: RecommendedAction[];
  open_questions: string[];
  markdown_content: string;
  simulation_badge: string;
  degraded_execution_notes?: string;
  analyst_review?: AnalystReview;
}

export interface Incident {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  status: WorkflowState;
  threat_category?: ThreatCategory;
  severity?: SeverityLevel;
  risk_score: number;
  confidence: number;
  reasoning?: string;
  affected_assets: string[];
  alert_count?: number;
  alert_ids?: string[];
  report?: TriageReport;
  score_breakdown?: ScoreBreakdown;
  mitre_techniques?: MitreTechnique[];
  analyst_review?: AnalystReview;
  run?: WorkflowRun;
}

export interface ToolLog {
  id: number;
  timestamp: string;
  run_id: string;
  agent: string;
  tool: string;
  input_payload: Record<string, any>;
  output_summary: Record<string, any>;
  duration_ms: number;
  status: 'success' | 'retry' | 'error';
  error_message?: string;
}

export interface StepExecution {
  step_name: string;
  agent_name: string;
  state: 'pending' | 'in_progress' | 'completed' | 'failed' | 'retrying' | 'degraded';
  started_at?: string;
  completed_at?: string;
  error?: string;
  retry_count: number;
}

export interface WorkflowRun {
  run_id: string;
  incident_id: string;
  current_state: WorkflowState;
  created_at: string;
  updated_at: string;
  steps: StepExecution[];
  logs_count: number;
  is_degraded: boolean;
  error_message?: string;
}

export interface DashboardStats {
  alerts_ingested: number;
  incidents_total: number;
  critical_open: number;
  avg_tool_duration_ms: number;
  severity_distribution: Record<string, number>;
  category_distribution: Record<string, number>;
  alerts_over_time?: { time: string; alerts: number }[];
  top_affected_assets?: { asset: string; incidents: number }[];
  simulation_mode: boolean;
}
