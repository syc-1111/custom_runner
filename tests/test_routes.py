from custom_runner import create_app


def test_index_page_renders_without_orders(monkeypatch):
    monkeypatch.setattr("custom_runner.orders.fetch_all", lambda *_args, **_kwargs: [])
    app = create_app({"TESTING": True})

    response = app.test_client().get("/")

    assert response.status_code == 200
    assert "订单大厅".encode() in response.data
    assert "目前没有符合条件的订单".encode() in response.data


def test_new_order_page_renders():
    app = create_app({"TESTING": True})

    response = app.test_client().get("/orders/new")

    assert response.status_code == 200
    assert "发布自定义跑腿需求".encode() in response.data
