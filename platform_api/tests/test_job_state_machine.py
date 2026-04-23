from __future__ import annotations

import pytest

from app.runtime.job_state_machine import (
    JOB_STATUS_COMPLETED,
    JOB_STATUS_PENDING,
    JOB_STATUS_QUEUED,
    JOB_STATUS_RUNNING,
    transition_job_status,
)


def test_job_state_machine_allows_canonical_transitions():
    assert transition_job_status(JOB_STATUS_PENDING, JOB_STATUS_QUEUED) == JOB_STATUS_QUEUED
    assert transition_job_status(JOB_STATUS_QUEUED, JOB_STATUS_RUNNING) == JOB_STATUS_RUNNING
    assert transition_job_status(JOB_STATUS_RUNNING, JOB_STATUS_COMPLETED) == JOB_STATUS_COMPLETED


def test_job_state_machine_rejects_invalid_transition():
    with pytest.raises(ValueError):
        transition_job_status(JOB_STATUS_PENDING, JOB_STATUS_COMPLETED)
