# -*- coding: utf-8 -*-
"""企业商旅接口封装（契约：docs/api_*_contract.md）。"""
from config.settings import settings


class ApplicationApi(object):
    def __init__(self, client):
        self._client = client

    def create(self, employee, dept, dest_city, start_date, end_date, purpose, budget=None):
        payload = {
            "employee": employee, "dept": dept, "dest_city": dest_city,
            "start_date": start_date, "end_date": end_date, "purpose": purpose,
        }
        if budget is not None:
            payload["budget"] = budget
        return self._client.post("/api/application", payload)

    def approve(self, application_id, approver, result, comment="", force=False):
        payload = {"approver": approver, "result": result, "comment": comment}
        if force:
            payload["force"] = True
        return self._client.post("/api/application/{}/approve".format(application_id), payload)

    def detail(self, application_id):
        return self._client.get("/api/application/{}".format(application_id))


class PolicyApi(object):
    def __init__(self, client):
        self._client = client

    def check(self, application_id, product_type, amount):
        return self._client.post("/api/policy/check", {
            "application_id": application_id, "product_type": product_type, "amount": amount,
        })


class ResourcesApi(object):
    """C 端资源代理（契约：docs/api_resources_contract.md，interop-v0.1）。"""

    def __init__(self, client):
        self._client = client

    def search(self, resource_type, params):
        return self._client.post("/api/resources/search", {
            "resource_type": resource_type, "params": params,
        })

    def upstream_health(self):
        """C 端上游可达性探测（互通用例 skip 判据；地址从 settings 读取）。"""
        if not settings.interop_ready:
            return False
        try:
            status, body = self._client.get(settings.TRAVEL_APP_BASE_URL + "/healthz")
            return status == 200 and body.get("code") == 0
        except Exception:
            return False


class BookingApi(object):
    def __init__(self, client):
        self._client = client

    def create(self, application_id, product_type, product_name, amount, detail=""):
        return self._client.post("/api/booking", {
            "application_id": application_id, "product_type": product_type,
            "product_name": product_name, "amount": amount, "detail": detail,
        })

    def detail(self, booking_no):
        return self._client.get("/api/booking/{}".format(booking_no))


class SettlementApi(object):
    def __init__(self, client):
        self._client = client

    def bill(self, month):
        return self._client.get("/api/settlement/{}".format(month))

    def invoice(self, month, invoice_title, tax_no):
        return self._client.post("/api/settlement/{}/invoice".format(month), {
            "invoice_title": invoice_title, "tax_no": tax_no,
        })


class AiApi(object):
    def __init__(self, client):
        self._client = client

    def assistant(self, query):
        return self._client.post("/api/ai/assistant", {"query": query})


class AdminApi(object):
    """测试造数专用（幂等）。"""

    def __init__(self, client):
        self._client = client

    def reset(self):
        return self._client.post("/api/admin/reset", {})
