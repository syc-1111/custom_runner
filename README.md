# 校园跑腿 - 自定义跑腿模块

基于 Python、Flask 和 MySQL 的独立自定义跑腿模块，实现个性化需求发布、订单大厅、抢单、任务推进、取消与完成闭环。

## 运行

1. 创建虚拟环境并安装依赖：

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. 在 MySQL 中执行 `schema.sql`。
3. 将 `.env.example` 复制为 `.env`，填写 MySQL 连接配置。
4. 启动：

   ```powershell
   python run.py
   ```

访问 `http://127.0.0.1:5000`。

## 统一整合约定

- 表名：`custom_orders`，仅保存用户模块提供的 `publisher_id` 和 `runner_id`。
- 开发演示默认发布者 ID 为 `1`、跑腿员 ID 为 `2`，可在 `.env` 调整。
- 联调时，统一登录模块可通过请求头 `X-User-ID` 传递当前用户 ID。
- 页面调试也可使用 `?user_id=数字`；正式整合时建议改为读取统一登录 Session。

## API

| 方法 | 地址 | 作用 |
|---|---|---|
| GET | `/api/custom-orders` | 查询订单 |
| POST | `/api/custom-orders` | 发布订单 |
| POST | `/api/custom-orders/<id>/accept` | 接单 |
| POST | `/api/custom-orders/<id>/advance` | 开始或完成任务 |
| POST | `/api/custom-orders/<id>/cancel` | 取消订单 |

发布订单 JSON 示例：

```json
{
  "title": "帮忙送资料",
  "description": "请送到教学楼门口并电话联系",
  "pickup_address": "信息学部一教",
  "delivery_address": "文理学部教五",
  "contact_phone": "13800000000",
  "reward": 8.5,
  "deadline": "2026-06-14T18:00"
}
```

## 测试

```powershell
pytest
```
