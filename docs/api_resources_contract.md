# C 端资源代理接口契约草案 v0.1（interop-v0.1）

> 企业预订前查询 C 端（smart-travel-app）机票/酒店/门票资源的透明代理约定，
> 作为 B 端 Mock 后端实现与用例断言的唯一基准。
> 上游语义以 `smart-travel-app/docs/api_{flight,hotel,ticket}_contract.md` 为准。
> 未确认项以 ❓ 标注并集中列于文末「待确认清单」。

## 通用约定

- URL 前缀：`BASE_URL`（默认 `http://127.0.0.1:8001`，B 端）
- Authorization：`Bearer {API_TOKEN}`（B 端自身鉴权；未携带/错误返回 HTTP 401）
- 上游地址/凭据：环境变量 `TRAVEL_APP_BASE_URL`（默认 `http://127.0.0.1:8000`）、
  `TRAVEL_APP_TOKEN`（默认取 B 端 `API_TOKEN`），禁止写死在代码里
- 响应信封：`{code, message, data}`；本接口为**透明代理**，
  业务成功/失败直接透传上游信封与 HTTP 状态码，仅在本地校验失败或上游不可达时返回本地错误

## 错误码表

| code | HTTP | 含义 |
|---|---|---|
| 0 | 200 | 成功（上游透传） |
| 1001 | 400 | 参数缺失/格式错误（B 端本地校验） |
| 5001 | 502 | 上游不可达 / 上游返回非 JSON（本地降级） |
| 其余 | 上游状态码 | 透传 C 端业务错误码（1001/1102/1103/…/5000 等） |

## 1. 资源查询 POST /api/resources/search

请求参数：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| resource_type | string | 是 | `FLIGHT` / `HOTEL` / `TICKET` |
| params | object | 是 | 与 C 端同源搜索接口请求体一致 |

`params` 与上游接口的映射：

| resource_type | 上游接口 | params 必填字段 |
|---|---|---|
| FLIGHT | `POST /api/flight/search` | `dep_city` / `arr_city` / `dep_date` |
| HOTEL | `POST /api/hotel/search` | `city` / `check_in` / `check_out` |
| TICKET | `POST /api/ticket/search` | `city` |

响应 data：上游信封透传，例如：

```
FLIGHT → [{flight_no, dep_city, arr_city, dep_time, price, cabin, ...}]
HOTEL  → [{hotel_id, name, star, address, rating, min_price, tags}]
TICKET → [{product_id, name, category, city, price, stock, rating}]
```

## 待确认清单

- ❓ 预订成功后是否回写 C 端下单（当前仅查询，C 端下单仍由 C 端完成）
- ❓ 是否需要按差标在上游查询前注入价格过滤（price_min/price_max）
