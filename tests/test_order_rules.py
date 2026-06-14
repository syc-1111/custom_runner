import pytest

from custom_runner.order_rules import next_runner_status, validate_order_payload


def valid_payload():
    return {
        "title": "送资料",
        "description": "送到教学楼",
        "pickup_address": "信息学部",
        "delivery_address": "文理学部",
        "reward": "8.50",
        "deadline": "2026-06-14T18:00",
    }


def test_valid_order_payload():
    validate_order_payload(valid_payload())


def test_missing_required_field():
    payload = valid_payload()
    payload["title"] = ""
    with pytest.raises(ValueError, match="任务标题"):
        validate_order_payload(payload)


def test_reward_range():
    payload = valid_payload()
    payload["reward"] = "-1"
    with pytest.raises(ValueError, match="跑腿费"):
        validate_order_payload(payload)


def test_runner_status_flow():
    assert next_runner_status("accepted") == "in_progress"
    assert next_runner_status("in_progress") == "completed"
    with pytest.raises(ValueError):
        next_runner_status("completed")

