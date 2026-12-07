# -*- coding: utf-8 -*-
"""差标校验与企业预订接口用例（契约：docs/api_policy_contract.md）。"""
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


def _create_approved(application_api, budget=None):
    app_id = _create(application_api, budget=budget)
    status, body = application_api.approve(app_id, "李经理", "APPROVE")
    assert status == 200 and body["code"] == 0, "审批造数失败: {}".format(body)
    return app_id


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2010")
def test_policy_check_within_limit(policy_api, application_api):
    """TC-2010 差标校验_金额在差标内_通过 (P0)。

    断言：within_policy=True，exceed_amount=0，日限 800。
    """
    app_id = _create(application_api)
    status, body = policy_api.check(app_id, "FLIGHT", 600)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    assert body["data"]["within_policy"] is True, "600 应在差标内"
    assert body["data"]["daily_limit"] == 800, "北京日限应为 800，实际 {}".format(body["data"]["daily_limit"])
    assert body["data"]["exceed_amount"] == 0


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2011")
def test_policy_check_exceed_limit(policy_api, application_api):
    """TC-2011 差标校验_金额超差标_返回超额信息 (P1)。

    断言：within_policy=False，exceed_amount=200。
    """
    app_id = _create(application_api)
    status, body = policy_api.check(app_id, "HOTEL", 1000)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    assert body["data"]["within_policy"] is False, "1000 应超差标"
    assert body["data"]["exceed_amount"] == 200, "超额应为 200，实际 {}".format(body["data"]["exceed_amount"])


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2012")
def test_booking_after_approved_success(booking_api, application_api):
    """TC-2012 预订_已审批+差标内_预订成功 (P0)。

    断言：booking_no 生成、charge=COMPANY、金额一致。
    """
    app_id = _create_approved(application_api)
    status, body = booking_api.create(app_id, "FLIGHT", "CA1831 经济舱", 600)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    data = body["data"]
    assert data["booking_no"].startswith("BK"), "预订号格式错误: {}".format(data)
    assert data["status"] == "ISSUED", "出票状态应为 ISSUED，实际 {}".format(data["status"])
    assert data["charge"] == "COMPANY", "企业月结，实际 {}".format(data["charge"])
    assert data["amount"] == 600


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2013")
def test_booking_pending_application_blocked(booking_api, application_api):
    """TC-2013 预订_申请未审批_拦截 (P0)。

    断言：HTTP 409 + code 4002。
    """
    app_id = _create(application_api)
    status, body = booking_api.create(app_id, "FLIGHT", "CA1831 经济舱", 600)
    assert status == 409, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 4002, "业务码应为 4002，实际 {}".format(body["code"])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2014")
def test_booking_exceed_policy_blocked(booking_api, application_api):
    """TC-2014 预订_金额超差标_拦截 (P1)。

    断言：HTTP 409 + code 4101。
    """
    app_id = _create_approved(application_api)
    status, body = booking_api.create(app_id, "HOTEL", "外滩悦居豪华房", 1000)
    assert status == 409, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 4101, "业务码应为 4101，实际 {}".format(body["code"])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2015")
def test_booking_invalid_product_type_fails(booking_api, application_api):
    """TC-2015 预订_产品类型枚举非法_参数校验失败 (P1)。

    断言：HTTP 400 + code 1001。
    """
    app_id = _create_approved(application_api)
    status, body = booking_api.create(app_id, "SHIP", "游轮票", 600)
    assert status == 400, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 1001, "业务码应为 1001，实际 {}".format(body["code"])
