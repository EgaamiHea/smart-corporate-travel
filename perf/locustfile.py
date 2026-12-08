# -*- coding: utf-8 -*-
"""B 端 Mock 后端性能压测（locust）。

流量模型：
- 只读查询（权重 5）：健康检查 + 月度结算单轮询（财务高频场景）
- 写闭环（权重 2）：出差申请→审批→差标校验→预订→结算核对

运行方式：
    GUI 调试：  locust -f perf/locustfile.py --host http://127.0.0.1:8001
    无头压测：  locust -f perf/locustfile.py --host http://127.0.0.1:8001 \
                    --headless -u 20 -r 5 -t 60s --csv perf/baseline

环境变量：
    API_TOKEN  Mock 后端鉴权 token（默认 dev-token，与 backend 一致）
"""
import os

import requests
from locust import HttpUser, between, events, task

API_TOKEN = os.environ.get("API_TOKEN", "dev-token")
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

_APPLICATION_BODY = {
    "employee": "压测员工",
    "dept": "研发部",
    "dest_city": "上海",
    "start_date": "2026-12-20",
    "end_date": "2026-12-21",
    "purpose": "客户拜访",
}
_BOOKING_AMOUNT = 88  # 小额预订，低于各城市差标，避免触发超差拦截


def _check(resp, name: str):
    """Mock 信封断言：HTTP 200 且 code==0 才算成功，返回 data。"""
    body = {}
    if resp.status_code == 200:
        try:
            body = resp.json()
        except ValueError:
            pass
    if resp.status_code == 200 and body.get("code") == 0:
        resp.success()
        return body.get("data")
    resp.failure(f"{name} 业务失败: HTTP {resp.status_code} code={body.get('code')}")
    return None


@events.test_start.add_listener
def _prepare(environment, **_kwargs):
    """压测前重置数据（幂等造数，保证可重复跑）。"""
    host = environment.host or "http://127.0.0.1:8001"
    requests.post(f"{host}/api/admin/reset", headers=HEADERS, timeout=5)


class CorporateUser(HttpUser):
    wait_time = between(0.2, 0.8)

    @task(5)
    def query_settlement(self):
        """只读：健康检查 + 月度结算单轮询。"""
        with self.client.get(
            "/healthz", catch_response=True, name="GET /healthz",
        ) as r:
            if r.status_code == 200:
                r.success()
            else:
                r.failure(f"healthz HTTP {r.status_code}")
        for month in ("2026-12", "2026-11"):
            with self.client.get(
                f"/api/settlement/{month}", headers=HEADERS,
                catch_response=True, name="GET /api/settlement/{month}",
            ) as r:
                _check(r, f"结算查询 {month}")

    @task(2)
    def application_flow(self):
        """写闭环：申请→审批→差标校验→预订→结算核对。"""
        # 创建出差申请
        with self.client.post(
            "/api/application", json=_APPLICATION_BODY, headers=HEADERS,
            catch_response=True, name="POST /api/application",
        ) as r:
            data = _check(r, "出差申请")
        app_id = (data or {}).get("application_id")
        if not app_id:
            return
        # 审批通过（force 兜底超差场景）
        with self.client.post(
            f"/api/application/{app_id}/approve",
            json={"approver": "压测主管", "result": "APPROVE", "force": True},
            headers=HEADERS, catch_response=True,
            name="POST /api/application/{id}/approve",
        ) as r:
            _check(r, "审批")
        # 预订前差标校验
        with self.client.post(
            "/api/policy/check",
            json={"application_id": app_id, "product_type": "FLIGHT", "amount": _BOOKING_AMOUNT},
            headers=HEADERS, catch_response=True, name="POST /api/policy/check",
        ) as r:
            _check(r, "差标校验")
        # 机酒预订
        with self.client.post(
            "/api/booking",
            json={
                "application_id": app_id, "product_type": "FLIGHT",
                "product_name": "MU5101 经济舱", "amount": _BOOKING_AMOUNT,
            },
            headers=HEADERS, catch_response=True, name="POST /api/booking",
        ) as r:
            _check(r, "预订")
        # 结算核对
        with self.client.get(
            "/api/settlement/2026-12", headers=HEADERS,
            catch_response=True, name="GET /api/settlement/2026-12 (核对)",
        ) as r:
            _check(r, "结算核对")
