from datetime import datetime

from flask import (
    Blueprint,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from .db import fetch_all, fetch_one, get_db
from .order_rules import STATUS_LABELS, next_runner_status, validate_order_payload

bp = Blueprint("orders", __name__)


def current_user_id(role="publisher"):
    default_key = "DEFAULT_RUNNER_ID" if role == "runner" else "DEFAULT_USER_ID"
    value = request.headers.get("X-User-ID") or request.args.get("user_id")
    return int(value or current_app.config[default_key])


def order_or_404(order_id):
    order = fetch_one("SELECT * FROM custom_orders WHERE id = %s", (order_id,))
    if order is None:
        return None, (jsonify({"ok": False, "message": "订单不存在"}), 404)
    return order, None


def api_error(message, status=400):
    return jsonify({"ok": False, "message": message}), status


@bp.app_context_processor
def inject_status_labels():
    return {"status_labels": STATUS_LABELS}


@bp.get("/")
def index():
    status = request.args.get("status", "")
    params = []
    where = ""
    if status in STATUS_LABELS:
        where = "WHERE status = %s"
        params.append(status)
    orders = fetch_all(
        f"SELECT * FROM custom_orders {where} ORDER BY created_at DESC LIMIT 100",
        tuple(params),
    )
    return render_template("index.html", orders=orders, active_status=status)


@bp.route("/orders/new", methods=("GET", "POST"))
def create_order_page():
    if request.method == "GET":
        return render_template("create_order.html")

    data = request.form.to_dict()
    try:
        order_id = create_order(data, current_user_id())
    except ValueError as exc:
        flash(str(exc), "error")
        return render_template("create_order.html", form=data), 400
    flash("自定义跑腿订单发布成功", "success")
    return redirect(url_for("orders.order_detail", order_id=order_id))


@bp.get("/orders/<int:order_id>")
def order_detail(order_id):
    order, error = order_or_404(order_id)
    if error:
        return error
    return render_template(
        "order_detail.html",
        order=order,
        publisher_id=current_user_id(),
        runner_id=current_user_id("runner"),
    )


@bp.post("/orders/<int:order_id>/accept")
def accept_order_page(order_id):
    response, status = accept_order(order_id, current_user_id("runner"))
    flash(response["message"], "success" if status == 200 else "error")
    return redirect(url_for("orders.order_detail", order_id=order_id))


@bp.post("/orders/<int:order_id>/advance")
def advance_order_page(order_id):
    response, status = advance_order(order_id, current_user_id("runner"))
    flash(response["message"], "success" if status == 200 else "error")
    return redirect(url_for("orders.order_detail", order_id=order_id))


@bp.post("/orders/<int:order_id>/cancel")
def cancel_order_page(order_id):
    response, status = cancel_order(order_id, current_user_id())
    flash(response["message"], "success" if status == 200 else "error")
    return redirect(url_for("orders.order_detail", order_id=order_id))


@bp.get("/api/custom-orders")
def list_orders_api():
    orders = fetch_all("SELECT * FROM custom_orders ORDER BY created_at DESC LIMIT 100")
    return jsonify({"ok": True, "data": orders})


@bp.post("/api/custom-orders")
def create_order_api():
    data = request.get_json(silent=True) or {}
    try:
        order_id = create_order(data, current_user_id())
    except ValueError as exc:
        return api_error(str(exc))
    return jsonify({"ok": True, "message": "订单发布成功", "order_id": order_id}), 201


@bp.post("/api/custom-orders/<int:order_id>/accept")
def accept_order_api(order_id):
    response, status = accept_order(order_id, current_user_id("runner"))
    return jsonify(response), status


@bp.post("/api/custom-orders/<int:order_id>/advance")
def advance_order_api(order_id):
    response, status = advance_order(order_id, current_user_id("runner"))
    return jsonify(response), status


@bp.post("/api/custom-orders/<int:order_id>/cancel")
def cancel_order_api(order_id):
    response, status = cancel_order(order_id, current_user_id())
    return jsonify(response), status


def create_order(data, publisher_id):
    validate_order_payload(data)
    try:
        deadline = datetime.fromisoformat(data["deadline"])
    except (TypeError, ValueError) as exc:
        raise ValueError("期望完成时间格式不正确") from exc

    db = get_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO custom_orders
                    (publisher_id, title, description, pickup_address,
                     delivery_address, contact_phone, reward, deadline)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    publisher_id,
                    data["title"].strip(),
                    data["description"].strip(),
                    data["pickup_address"].strip(),
                    data["delivery_address"].strip(),
                    str(data.get("contact_phone", "")).strip(),
                    float(data["reward"]),
                    deadline,
                ),
            )
            order_id = cursor.lastrowid
        db.commit()
        return order_id
    except Exception:
        db.rollback()
        raise


def accept_order(order_id, runner_id):
    db = get_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                UPDATE custom_orders
                SET runner_id = %s, status = 'accepted', accepted_at = NOW()
                WHERE id = %s AND status = 'pending' AND publisher_id <> %s
                """,
                (runner_id, order_id, runner_id),
            )
            changed = cursor.rowcount
        db.commit()
    except Exception:
        db.rollback()
        raise
    if not changed:
        return {"ok": False, "message": "接单失败：订单已被接走，或不能接自己的订单"}, 409
    return {"ok": True, "message": "接单成功"}, 200


def advance_order(order_id, runner_id):
    order, error = order_or_404(order_id)
    if error:
        return error[0].get_json(), error[1]
    if order["runner_id"] != runner_id:
        return {"ok": False, "message": "只有接单跑腿员可以推进订单"}, 403
    try:
        target = next_runner_status(order["status"])
    except ValueError as exc:
        return {"ok": False, "message": str(exc)}, 409

    completion_sql = ", completed_at = NOW()" if target == "completed" else ""
    db = get_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(
                f"""
                UPDATE custom_orders SET status = %s {completion_sql}
                WHERE id = %s AND runner_id = %s AND status = %s
                """,
                (target, order_id, runner_id, order["status"]),
            )
            changed = cursor.rowcount
        db.commit()
    except Exception:
        db.rollback()
        raise
    if not changed:
        return {"ok": False, "message": "订单状态已变化，请刷新后重试"}, 409
    return {"ok": True, "message": f"订单已更新为{STATUS_LABELS[target]}"}, 200


def cancel_order(order_id, publisher_id):
    db = get_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                UPDATE custom_orders SET status = 'cancelled', cancelled_at = NOW()
                WHERE id = %s AND publisher_id = %s
                  AND status IN ('pending', 'accepted')
                """,
                (order_id, publisher_id),
            )
            changed = cursor.rowcount
        db.commit()
    except Exception:
        db.rollback()
        raise
    if not changed:
        return {"ok": False, "message": "只有发布者可在任务开始前取消订单"}, 409
    return {"ok": True, "message": "订单已取消"}, 200

