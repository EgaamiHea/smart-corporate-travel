# -*- coding: utf-8 -*-
"""月结账单与开票接口用例（契约：docs/api_settlement_contract.md）。"""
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


def _seed_booking(application_api, booking_api):
    """造数：一条已审批并预订的北京差旅（600 元机票）。"""
    status, body = application_api.create(**FIELDS)
    assert status == 200 and body["code"] == 0
    app_id = body["data"]["application_id"]
    status, body = application_api.approve(app_id, "李经理", "APPROVE")
    assert status == 200 and body["code"] == 0
    status, body = booking_api.create(app_id, "FLIGHT", "CA1831 经济舱", 600)
    assert status == 200 and body["code"] == 0, "预订造数失败: {}".format(body)
    return body["data"]["booking_no"]


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2016")
def test_settlement_bill_aggregates_bookings(settlement_api, application_api, booking_api):
    """TC-2016 月结账单_有预订_汇总正确 (P0)。

    断言：笔数 1、总额 600、状态 PENDING。
    """
    _seed_booking(application_api, booking_api)
    status, body = settlement_api.bill("2026-12")
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    data = body["data"]
    assert data["booking_count"] == 1, "预订笔数应为 1，实际 {}".format(data["booking_count"])
    assert data["total_amount"] == 600, "总额应为 600，实际 {}".format(data["total_amount"])
    assert data["status"] == "PENDING", "开票状态应为 PENDING，实际 {}".format(data["status"])


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2017")
def test_settlement_invoice_success(settlement_api, application_api, booking_api):
    """TC-2017 开票_账单存在_开票成功 (P0)。

    断言：invoice_no 生成、状态 INVOICED、金额与账单一致。
    """
    _seed_booking(application_api, booking_api)
    status, body = settlement_api.invoice("2026-12", "示例科技有限公司", "91310000MA1K000000")
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    data = body["data"]
    assert data["invoice_no"].startswith("INV-"), "发票号格式错误: {}".format(data)
    assert data["status"] == "INVOICED"
    assert data["total_amount"] == 600, "发票金额应为 600，实际 {}".format(data["total_amount"])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2018")
def test_settlement_invoice_twice_conflict(settlement_api, application_api, booking_api):
    """TC-2018 开票_重复开票_状态冲突 (P1)。

    断言：第二次 HTTP 409 + code 4002。
    """
    _seed_booking(application_api, booking_api)
    ok_status, _ = settlement_api.invoice("2026-12", "示例科技有限公司", "91310000MA1K000000")
    assert ok_status == 200
    status, body = settlement_api.invoice("2026-12", "示例科技有限公司", "91310000MA1K000000")
    assert status == 409, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 4002, "业务码应为 4002，实际 {}".format(body["code"])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2019")
def test_settlement_invoice_empty_month_not_found(settlement_api):
    """TC-2019 开票_该月无预订_账单不存在 (P1)。

    断言：HTTP 404 + code 4001。
    """
    status, body = settlement_api.invoice("2026-11", "示例科技有限公司", "91310000MA1K000000")
    assert status == 404, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 4001, "业务码应为 4001，实际 {}".format(body["code"])
