# 月结结算与开票接口契约草案 v0.1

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
| 4001 | 404 | 账单不存在 |
| 4002 | 409 | 账单状态不允许该操作 |
| 5000 | 500 | 服务内部错误 |

## 1. 月结账单 GET /api/settlement/{month}

`month` 格式 `YYYY-MM`。

响应 data：

```
{company: "示例科技有限公司", month, total_amount, booking_count,
 items: [{booking_no, product_type, product_name, amount, employee}],
 status: "PENDING/INVOICED"}
```

## 2. 开票 POST /api/settlement/{month}/invoice

请求参数：`{invoice_title, tax_no}`（发票抬头与税号）

规则：仅 `PENDING` 可开票；开票后 `status=INVOICED` 并生成发票号。

响应 data：`{invoice_no, month, total_amount, status: "INVOICED"}`

## 待确认清单

- ❓ 月结账期归属（拟按预订日期归集）
- ❓ 开票后是否允许冲红（拟不支持，❓ 待确认）
