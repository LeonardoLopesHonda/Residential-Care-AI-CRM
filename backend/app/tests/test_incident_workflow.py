import pytest

from app.harness.llm_harness import LLMHarness
from app.harness.mock_llm_client import MockLLMClient
from app.models.incident_models import IncidentRequest
from app.workflows.incident import resume_incident_workflow, run_incident_reporting_workflow
from app.services.incident import ROUTE_RULES


def _sample_incident(**overrides) -> IncidentRequest:
    data = {
        "incident_id": "INC-1001",
        "resident_id": "R-1001",
        "reported_by": "staff-22",
        "incident_datetime": "2026-06-24T10:30:00Z",
        "description": "Resident slipped while walking to the dining room.",
        "witness_statement": "Staff observed the slip.",
        "injury_details": "No visible injury.",
        "action_taken": "Resident was assisted and monitored.",
        "state": "California",
    }
    data.update(overrides)
    return IncidentRequest(**data)


@pytest.mark.asyncio
async def test_incident_classification_succeeds(db):
    harness = LLMHarness(client=MockLLMClient())
    result = await run_incident_reporting_workflow(db, _sample_incident(), harness=harness)
    assert result.classification is not None
    assert result.classification.incident_type == "fall"


@pytest.mark.asyncio
async def test_route_selected_from_classification(db):
    harness = LLMHarness(client=MockLLMClient())
    result = await run_incident_reporting_workflow(db, _sample_incident(), harness=harness)
    assert result.route == ROUTE_RULES["fall"]


@pytest.mark.asyncio
async def test_missing_fields_detected_on_first_pass(db):
    harness = LLMHarness(client=MockLLMClient())
    result = await run_incident_reporting_workflow(
        db,
        _sample_incident(witness_statement=""),
        harness=harness,
    )
    assert "witness_statement" in result.missing_fields
    assert result.status == "in_progress"
    assert result.can_retry is True
    assert result.iterations == 1


@pytest.mark.asyncio
async def test_second_pass_completes_after_fields_added(db):
    harness = LLMHarness(client=MockLLMClient())
    first = await run_incident_reporting_workflow(
        db,
        _sample_incident(witness_statement=""),
        harness=harness,
    )
    second = await resume_incident_workflow(
        db,
        first.workflow_id,
        _sample_incident(witness_statement="Staff observed the slip."),
        harness=harness,
    )
    assert second.status == "completed"
    assert second.iterations == 2
    assert second.missing_fields == []


@pytest.mark.asyncio
async def test_loop_stops_at_max_iterations(db):
    harness = LLMHarness(client=MockLLMClient())
    first = await run_incident_reporting_workflow(
        db,
        _sample_incident(witness_statement=""),
        harness=harness,
    )
    second = await resume_incident_workflow(
        db,
        first.workflow_id,
        _sample_incident(witness_statement=""),
        harness=harness,
    )
    third = await resume_incident_workflow(
        db,
        first.workflow_id,
        _sample_incident(witness_statement=""),
        harness=harness,
    )
    assert third.iterations == 3
    assert third.status == "human_review_required"
    assert third.can_retry is False


@pytest.mark.asyncio
async def test_human_review_triggered(db):
    harness = LLMHarness(client=MockLLMClient())
    workflow = await run_incident_reporting_workflow(
        db,
        _sample_incident(witness_statement=""),
        harness=harness,
    )
    for _ in range(2):
        workflow = await resume_incident_workflow(
            db,
            workflow.workflow_id,
            _sample_incident(witness_statement=""),
            harness=harness,
        )
    assert workflow.status == "human_review_required"


@pytest.mark.asyncio
async def test_audit_trail_contains_expected_steps(db):
    harness = LLMHarness(client=MockLLMClient())
    workflow = await run_incident_reporting_workflow(
        db,
        _sample_incident(witness_statement=""),
        harness=harness,
    )
    for _ in range(2):
        workflow = await resume_incident_workflow(
            db,
            workflow.workflow_id,
            _sample_incident(witness_statement=""),
            harness=harness,
        )
    steps = [entry.step for entry in workflow.audit_trail]
    assert "classification" in steps
    assert "routing" in steps
    assert "validation" in steps
    assert "escalation" in steps
    validation_entries = [e for e in workflow.audit_trail if e.step == "validation"]
    assert len(validation_entries) == 3
