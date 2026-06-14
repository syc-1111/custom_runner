STATUSES = ("pending", "accepted", "in_progress", "completed", "cancelled")

STATUS_LABELS = {
    "pending": "待接单",
    "accepted": "已接单",
    "in_progress": "进行中",
    "completed": "已完成",
    "cancelled": "已取消",
}

RUNNER_TRANSITIONS = {
    "accepted": "in_progress",
    "in_progress": "completed",
}


def validate_order_payload(data):
    required = {
        "title": "任务标题",
        "description": "任务描述",
        "pickup_address": "取件地址",
        "delivery_address": "送达地址",
        "reward": "跑腿费",
        "deadline": "期望完成时间",
    }
    missing = [label for field, label in required.items() if not str(data.get(field, "")).strip()]
    if missing:
        raise ValueError(f"请填写：{'、'.join(missing)}")

    try:
        reward = float(data["reward"])
    except (TypeError, ValueError) as exc:
        raise ValueError("跑腿费必须是数字") from exc
    if reward <= 0 or reward > 9999.99:
        raise ValueError("跑腿费必须在 0 到 9999.99 元之间")


def next_runner_status(current_status):
    if current_status not in RUNNER_TRANSITIONS:
        raise ValueError("当前订单状态不能继续推进")
    return RUNNER_TRANSITIONS[current_status]

