import json
from uuid import uuid4

from sqlalchemy.orm import Session

from app.core.audit_store import add_audit_event
from app.core.config import get_settings
from app.core.errors import AppError
from app.db.models import IncidentAuditStepRecord, IncidentWorkflowRecord, _utcnow
from app.harness.llm_harness import LLMHarness
from app.models.incident_models import (
    AuditTrailStep,
    IncidentClassificationOutput,
    IncidentRequest,
    IncidentWorkflowResponse,
    RegulatoryRouteOutput,
)

ROUTE_RULES: dict[str, str] = {
    "fall": "family_notification_and_internal_review",
    "medication_error": "clinical_review_and_family_notification",
    "abuse_allegation": "immediate_human_escalation_and_regulatory_review",
    "elopement": "urgent_internal_review_and_family_notification",
    "injury": "family_notification_and_care_plan_review",
    "behavioral_event": "internal_review",
    "other": "internal_review",
}

ROUTE_REQUIRED_FIELDS: dict[str, list[str]] = {
    "family_notification_and_internal_review": [
        "incident_datetime",
        "resident_id",
        "description",
        "witness_statement",
        "injury_details",
        "action_taken",
    ],
    "clinical_review_and_family_notification": [
        "incident_datetime",
        "resident_id",
        "description",
        "injury_details",
        "action_taken",
    ],
    "immediate_human_escalation_and_regulatory_review": [
        "incident_datetime",
        "resident_id",
        "description",
        "witness_statement",
        "action_taken",
    ],
    "urgent_internal_review_and_family_notification": [
        "incident_datetime",
        "resident_id",
        "description",
        "witness_statement",
        "action_taken",
    ],
    "family_notification_and_care_plan_review": [
        "incident_datetime",
        "resident_id",
        "description",
        "injury_details",
        "action_taken",
    ],
    "internal_review": [
        "incident_datetime",
        "resident_id",
        "description",
        "action_taken",
    ],
}

CLASSIFICATION_SYSTEM_PROMPT = """You are an incident classification assistant for residential care facilities.
Classify the incident into one of: fall, medication_error, abuse_allegation, elopement, injury, behavioral_event, other.
Respond ONLY with valid JSON:
{
  "incident_type": "fall|medication_error|abuse_allegation|elopement|injury|behavioral_event|other",
  "confidence": 0.0-1.0,
  "reasoning": "string"
}"""


def _classification_fallback() -> IncidentClassificationOutput:
    return IncidentClassificationOutput(
        incident_type="other",
        confidence=0.5,
        reasoning="Classification unavailable; defaulting to other.",
    )


def _get_missing_fields(request: IncidentRequest, required_fields: list[str]) -> list[str]:
    data = request.model_dump()
    missing = []
    for field in required_fields:
        value = data.get(field, "")
        if value is None or (isinstance(value, str) and not value.strip()):
            missing.append(field)
    return missing


async def _classify_incident(
    request: IncidentRequest,
    harness: LLMHarness,
) -> IncidentClassificationOutput:
    user_prompt = json.dumps(
        {
            "description": request.description,
            "injury_details": request.injury_details,
            "action_taken": request.action_taken,
        }
    )
    result = await harness.run(
        task_name="incident_classification",
        agent_name="incident_classifier",
        input_data=request,
        output_schema=IncidentClassificationOutput,
        system_prompt=CLASSIFICATION_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        fallback_output=_classification_fallback(),
    )
    if result.data is None:
        return _classification_fallback()
    return IncidentClassificationOutput.model_validate(result.data)


def _select_route(classification: IncidentClassificationOutput) -> RegulatoryRouteOutput:
    route = ROUTE_RULES.get(classification.incident_type, "internal_review")
    required_fields = ROUTE_REQUIRED_FIELDS.get(route, ROUTE_REQUIRED_FIELDS["internal_review"])
    return RegulatoryRouteOutput(route=route, required_fields=required_fields)


def _audit_steps_from_db(record: IncidentWorkflowRecord) -> list[AuditTrailStep]:
    return [
        AuditTrailStep(
            step=step.step,
            status=step.status,
            timestamp=step.created_at.isoformat(),
            iteration=step.iteration,
            route=step.route,
            missing_fields=json.loads(step.missing_fields_json) if step.missing_fields_json else None,
        )
        for step in record.audit_steps
    ]


def _append_audit_step(
    db: Session,
    record: IncidentWorkflowRecord,
    step: str,
    status: str,
    *,
    iteration: int | None = None,
    route: str | None = None,
    missing_fields: list[str] | None = None,
) -> None:
    db.add(
        IncidentAuditStepRecord(
            id=str(uuid4()),
            workflow_id=record.id,
            step=step,
            status=status,
            iteration=iteration,
            route=route,
            missing_fields_json=json.dumps(missing_fields) if missing_fields else None,
            created_at=_utcnow(),
        )
    )


def _to_response(record: IncidentWorkflowRecord) -> IncidentWorkflowResponse:
    classification = None
    if record.classification_json:
        classification = IncidentClassificationOutput.model_validate(json.loads(record.classification_json))
    missing_fields = json.loads(record.missing_fields_json or "[]")
    status = record.status
    return IncidentWorkflowResponse(
        workflow_id=record.id,
        incident_id=record.incident_id,
        status=status,  # type: ignore[arg-type]
        classification=classification,
        route=record.route,
        iterations=record.iteration_count,
        missing_fields=missing_fields,
        audit_trail=_audit_steps_from_db(record),
        can_retry=status == "in_progress",
    )


def _run_validation_pass(
    db: Session,
    record: IncidentWorkflowRecord,
    request: IncidentRequest,
    required_fields: list[str],
) -> IncidentWorkflowResponse:
    settings = get_settings()
    record.iteration_count += 1
    record.incident_json = json.dumps(request.model_dump())
    record.updated_at = _utcnow()

    missing_fields = _get_missing_fields(request, required_fields)
    iteration = record.iteration_count

    if not missing_fields:
        record.status = "completed"
        record.missing_fields_json = "[]"
        _append_audit_step(db, record, "validation", "success", iteration=iteration)
        add_audit_event(db, "incident", record.id, "completed", "validation", {"iteration": iteration})
        db.commit()
        db.refresh(record)
        response = _to_response(record)
        add_audit_event(db, "incident", record.id, "completed", "orchestrator", response.model_dump())
        return response

    record.missing_fields_json = json.dumps(missing_fields)
    _append_audit_step(
        db,
        record,
        "validation",
        "missing_required_fields",
        iteration=iteration,
        missing_fields=missing_fields,
    )
    add_audit_event(
        db,
        "incident",
        record.id,
        "missing_required_fields",
        "validation",
        {"iteration": iteration, "missing_fields": missing_fields},
    )

    if iteration >= settings.incident_max_iterations:
        record.status = "human_review_required"
        _append_audit_step(db, record, "escalation", "human_review_required")
        add_audit_event(
            db,
            "incident",
            record.id,
            "human_review_required",
            "escalation",
            {"missing_fields": missing_fields, "iterations": iteration},
        )
        db.commit()
        db.refresh(record)
        response = _to_response(record)
        add_audit_event(db, "incident", record.id, "human_review_required", "orchestrator", response.model_dump())
        return response

    record.status = "in_progress"
    db.commit()
    db.refresh(record)
    return _to_response(record)


async def start_incident_workflow(
    db: Session,
    request: IncidentRequest,
    harness: LLMHarness | None = None,
) -> IncidentWorkflowResponse:
    harness = harness or LLMHarness()
    workflow_id = f"wf_inc_{uuid4().hex[:8]}"
    now = _utcnow()

    record = IncidentWorkflowRecord(
        id=workflow_id,
        incident_id=request.incident_id,
        status="in_progress",
        incident_json=json.dumps(request.model_dump()),
        required_fields_json="[]",
        iteration_count=0,
        missing_fields_json="[]",
        created_at=now,
        updated_at=now,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    classification = await _classify_incident(request, harness)
    record.classification_json = json.dumps(classification.model_dump())
    _append_audit_step(db, record, "classification", "success")
    add_audit_event(db, "incident", workflow_id, "success", "classification", classification.model_dump())

    route_output = _select_route(classification)
    record.route = route_output.route
    record.required_fields_json = json.dumps(route_output.required_fields)
    _append_audit_step(db, record, "routing", "success", route=route_output.route)
    add_audit_event(
        db,
        "incident",
        workflow_id,
        "success",
        "routing",
        {"route": route_output.route, "required_fields": route_output.required_fields},
    )
    db.commit()
    db.refresh(record)

    return _run_validation_pass(db, record, request, route_output.required_fields)


async def continue_incident_workflow(
    db: Session,
    workflow_id: str,
    request: IncidentRequest,
    harness: LLMHarness | None = None,
) -> IncidentWorkflowResponse:
    record = db.get(IncidentWorkflowRecord, workflow_id)
    if record is None:
        raise AppError(f"Workflow {workflow_id} not found", status_code=404)
    if record.status != "in_progress":
        raise AppError(
            f"Workflow {workflow_id} is {record.status} and cannot be updated",
            status_code=409,
        )

    required_fields = json.loads(record.required_fields_json or "[]")
    return _run_validation_pass(db, record, request, required_fields)


def get_incident_workflow(db: Session, workflow_id: str) -> IncidentWorkflowResponse:
    record = db.get(IncidentWorkflowRecord, workflow_id)
    if record is None:
        raise AppError(f"Workflow {workflow_id} not found", status_code=404)
    return _to_response(record)
