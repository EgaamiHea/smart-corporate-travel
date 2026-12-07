# -*- coding: utf-8 -*-
"""出差申请审批接口用例（契约：docs/api_application_contract.md）。"""
import pytest

pytestmark = pytest.mark.domain("corporate-travel")

FIELDS = dict(
    employee="张三", dept="研发部", dest_city="北京",
    start_date="2026-12-20", end_date="2026-12-22", purpose="参加技术峰会",
)


@pytest.fixture(autouse=True)
def _reset(admin_api):
    status, body = admin_api.reset()
    assert status == 200 and body["code"] == 0, "环境重置失败: {}".format(body)
    yield


def _create(application_api, budget=None):
    status, body = application_api.create(**FIELDS, budget=budget)
    assert status == 200 and body["code"] == 0, "造数失败: {}".format(body)
    return body["data"]["application_id"]


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2005")
def test_approve_normal_application_success(application_api):
    """TC-2005 审批_差标内申请_通过成功 (P0)。

    断言：状态流转 PENDING → APPROVED，审批日志落一条。
    """
    app_id = _create(application_api)
    status, body = application_api.approve(app_id, "李经理", "APPROVE", "同意")
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    assert body["data"]["status"] == "APPROVED", "审批后状态应为 APPROVED，实际 {}".format(body["data"])

    _, detail = application_api.detail(app_id)
    assert detail["data"]["status"] == "APPROVED"
    assert len(detail["data"]["approve_logs"]) == 1, "审批日志应 1 条，实际 {}".format(len(detail["data"]["approve_logs"]))


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2006")
def test_approve_reject_application(application_api):
    """TC-2006 审批_驳回申请_状态流转 (P0)。

    断言：状态流转 PENDING → REJECTED。
    """
    app_id = _create(application_api)
    status, body = application_api.approve(app_id, "李经理", "REJECT", "预算不足")
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    assert body["data"]["status"] == "REJECTED", "驳回后状态应为 REJECTED，实际 {}".format(body["data"])


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2007")
def test_approve_over_budget_without_force_blocked(application_api):
    """TC-2007 审批_超差标单普通审批_拦截升级 (P0)。

    断言：HTTP 409 + code 4002，状态保持 PENDING。
    """
    app_id = _create(application_api, budget=3000)
    status, body = application_api.approve(app_id, "李经理", "APPROVE", "同意")
    assert status == 409, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 4002, "业务码应为 4002，实际 {}".format(body["code"])

    _, detail = application_api.detail(app_id)
    assert detail["data"]["status"] == "PENDING", "被拦截后状态应保持 PENDING"


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2008")
def test_approve_over_budget_with_force_success(application_api):
    """TC-2008 审批_超差标单特批_通过成功 (P1)。

    断言：force=true 时通过，状态 APPROVED。
    """
    app_id = _create(application_api, budget=3000)
    status, body = application_api.approve(app_id, "王总监", "APPROVE", "特批", force=True)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    assert body["data"]["status"] == "APPROVED", "特批后状态应为 APPROVED"


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2009")
def test_approve_twice_conflict(application_api):
    """TC-2009 审批_重复审批_状态冲突 (P1)。

    断言：第二次审批 HTTP 409 + code 4002。
    """
    app_id = _create(application_api)
    ok_status, _ = application_api.approve(app_id, "李经理", "APPROVE")
    assert ok_status == 200
    status, body = application_api.approve(app_id, "李经理", "APPROVE")
    assert status == 409, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 4002, "业务码应为 4002，实际 {}".format(body["code"])
