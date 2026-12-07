# 出差申请与审批流接口契约草案 v0.1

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
| 5000 | 500 | 服务内部错误 |

## 1. 提交出差申请 POST /api/application

请求参数：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| employee | string | 是 | 申请人姓名 |
| dept | string | 是 | 部门 |
| dest_city | string | 是 | 目的地城市 |
| start_date | string | 是 | 出发日期 `YYYY-MM-DD` |
| end_date | string | 是 | 返回日期，不早于 start_date |
| purpose | string | 是 | 出差事由 |
| budget | int | 否 | 预算（元），缺省按差标计算 |

响应 data：`{application_id, status: "PENDING", total_days, std_budget, need_higher_approval}`

`std_budget` 为按城市差标计算的总额；`budget` 超过 `std_budget` 时 `need_higher_approval=true` ❓ 超标判定基准。

## 2. 审批 POST /api/application/{application_id}/approve

请求参数：`{approver, result: "APPROVE/REJECT", comment}`

规则：`PENDING` 可审批；`need_higher_approval=true` 的单据普通审批会被拦截（4002，需 force）❓ 升级审批机制。

响应 data：`{application_id, status: "APPROVED/REJECTED"}`

## 3. 申请单详情 GET /api/application/{application_id}

响应 data：`{application_id, employee, dept, dest_city, start_date, end_date, purpose, budget, status, need_higher_approval, approve_logs}`

`status` 枚举：`PENDING / APPROVED / REJECTED`

## 待确认清单

- ❓ 超标判定基准（拟按城市差标 × 天数）
- ❓ 升级审批机制（拟一级升级，超出后需部门总监审批）
