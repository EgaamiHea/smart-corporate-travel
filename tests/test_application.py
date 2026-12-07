# -*- coding: utf-8 -*-
"""出差申请接口用例（契约：docs/api_application_contract.md）。"""
import pytest

pytestmark = pytest.mark.domain("corporate-travel")

FIELDS = dict(
    employee="张三", dept="研发部", dest_city="北京",
    start_date="2026-12-20", end_date="2026-12-22", purpose="参加技术峰会",
)


@pytest.fixture(autouse=True)
def _reset(admin_api):
    """每条用例前幂等重建环境。"""
    status, body = admin_api.reset()
    assert status == 200 and body["code"] == 0, "环境重置失败: {}".format(body)
    yield


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2001")
def test_application_create_within_policy_success(application_api):
    """TC-2001 出差申请_差标内创建_成功 (P0)。

    断言：HTTP 200 + code 0 + 申请单号/状态/差标/天数/升级审批标记完整。
    """
    status, body = application_api.create(**FIELDS)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    data = body["data"]
    assert data["application_id"].startswith("AP"), "申请单号格式错误: {}".format(data)
    assert data["status"] == "PENDING", "初始状态应为 PENDING，实际 {}".format(data["status"])
    assert data["total_days"] == 3, "天数应为 3，实际 {}".format(data["total_days"])
    assert data["std_budget"] == 2400, "北京差标 800*3=2400，实际 {}".format(data["std_budget"])
    assert data["need_higher_approval"] is False, "差标内不应升级审批"


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2002")
def test_application_create_over_budget_needs_higher_approval(application_api):
    """TC-2002 出差申请_预算超差标_标记升级审批 (P0)。

    断言：need_higher_approval=True，预算原样保留。
    """
    status, body = application_api.create(**FIELDS, budget=3000)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    data = body["data"]
    assert data["need_higher_approval"] is True, "超差标应标记升级审批"
    detail_status, detail = application_api.detail(data["application_id"])
    assert detail_status == 200 and detail["code"] == 0
    assert detail["data"]["budget"] == 3000, "预算应保留 3000，实际 {}".format(detail["data"]["budget"])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2003")
def test_application_create_missing_required_field_fails(application_api):
    """TC-2003 出差申请_缺必填字段_参数校验失败 (P1)。

    断言：HTTP 400 + code 1001。
    """
    fields = dict(FIELDS)
    fields["purpose"] = None  # 必填字段置空，交由后端参数校验拦截
    status, body = application_api.create(**fields)
    assert status == 400, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 1001, "业务码应为 1001，实际 {}".format(body["code"])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2004")
def test_application_create_invalid_date_range_fails(application_api):
    """TC-2004 出差申请_结束日期早于开始_参数校验失败 (P1)。

    断言：HTTP 400 + code 1001。
    """
    fields = dict(FIELDS)
    fields["end_date"] = "2026-12-18"
    status, body = application_api.create(**fields)
    assert status == 400, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 1001, "业务码应为 1001，实际 {}".format(body["code"])
