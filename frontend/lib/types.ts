export interface FamilyContact {
  name: string;
  relationship: string;
  email: string;
  phone: string;
}

export interface IntakeRequest {
  resident_id: string;
  resident_name: string;
  date_of_birth: string;
  state: string;
  medical_notes: string;
  medications: string[];
  care_plan: string;
  family_contact: FamilyContact;
}

export interface IntakeResponse {
  resident_id: string;
  medical_summary: {
    summary: string;
    risk_flags: string[];
    care_considerations?: string[];
    status: string;
  } | null;
  compliance_review: {
    state: string;
    compliance_status: string;
    missing_items: string[];
    recommendations: string[];
    status: string;
  } | null;
  family_welcome_summary: {
    welcome_summary: string;
    family_next_steps: string[];
    status: string;
  } | null;
  incomplete: string[];
  status: string;
}

export interface IncidentRequest {
  incident_id: string;
  resident_id: string;
  reported_by: string;
  incident_datetime: string;
  description: string;
  witness_statement: string;
  injury_details: string;
  action_taken: string;
  state: string;
}

export interface AuditTrailStep {
  step: string;
  status: string;
  timestamp: string;
  iteration?: number;
  route?: string;
  missing_fields?: string[];
}

export interface IncidentResponse {
  workflow_id: string;
  incident_id: string;
  status: "in_progress" | "completed" | "human_review_required";
  classification: {
    incident_type: string;
    confidence: number;
    reasoning: string;
  } | null;
  route: string | null;
  iterations: number;
  missing_fields: string[];
  audit_trail: AuditTrailStep[];
  can_retry: boolean;
}

export interface AuditEvent {
  id: string;
  workflow_type: string;
  workflow_id: string;
  status: string;
  step: string;
  timestamp: string;
  details: Record<string, unknown>;
}

export interface AuditListResponse {
  events: AuditEvent[];
  total: number;
}
