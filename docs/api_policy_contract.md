# 差标管控与预订接口契约草案 v0.1

> 测试侧起草的接口约定，作为 Mock 后端实现与用例断言的唯一基准。
> 未确认项以 ❓ 标注，确认后升版回填。

## 通用约定

- URL 前缀：`BASE_URL`（默认 `http://127.0.0.1:8001`）
- Content-Type：`application/json; charset=utf-8`
- Authorization：`Bearer {API_TOKEN}`
- 统一响应信封：`{code, message, data}`；`code=0` 业务成功

## 错误码表

| code | HTTP | 含义 |
|---|---|---|
| 0 | 200 | 成功 |
| 1001 | 400 | 参数缺失/格式错误 |
| 4001 | 404 | 申请单不存在 |
| 4002 | 409 | 申请单状态不允许该操作 |
| 4101 | 409 | 超出差标 |
| 4102 | 404 | 预订商品不存在 |
| 5000 | 500 | 服务内部错误 |

## 差标基线（Mock 数据）

| 城市 | 每日差标（元） |
|---|---|
| 北京 | 800 |
| 上海 | 800 |
| 深圳 | 600 |
| 其他 | 500 |

## 1. 差标校验 POST /api/policy/check

请求参数：`{application_id, product_type, amount}`

`product_type` 枚举：`FLIGHT/HOTEL/TRAIN/CAR`

响应 data：`{within_policy: bool, daily_limit, exceed_amount}`

## 2. 企业预订 POST /api/booking

请求参数：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| application_id | string | 是 | 出差申请单号 |
| product_type | string | 是 | `FLIGHT/HOTEL/TRAIN/CAR` |
| product_name | string | 是 | 商品名称 |
| amount | int | 是 | 金额（元） |
| detail | string | 否 | 明细说明 |

规则：申请单须 `APPROVED`（否则 4002）；金额超差标返回 4101；通过则企业月结记账并出票。

响应 data：`{booking_no, status: "ISSUED", amount, charge: "COMPANY"}`

## 3. 预订详情 GET /api/booking/{booking_no}

`status` 枚举：`ISSUED / CANCELLED`

## 待确认清单

- ❓ 差标是否按产品类型分别设限（拟统一按日差标）
- ❓ 超标特批入口（拟走申请单 force 审批后放行）
