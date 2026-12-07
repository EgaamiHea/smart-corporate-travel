# -*- coding: utf-8 -*-
"""结算页 UI 用例（契约：docs/api_settlement_contract.md）。

月结账单按「当月 created_at」聚合；开票后不可重复开票。
"""
from datetime import datetime

import pytest

from pages.settlement_page import SettlementPage

pytestmark = pytest.mark.domain("corporate-travel")

# 账单月份与造数预订的 created_at 对齐（同月），按当前系统月份动态取
_MONTH = datetime.now().strftime("%Y-%m")


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2111")
def test_settlement_bill_query_shows_bookings(page, booked_app):
    """TC-2111 P0 结算_月结账单查询_展示预订汇总。

    前置：API 造数已审批申请 + 600 元机票预订（booked_app）。
    步骤：切结算 Tab → 填当前月份 → 查询账单。
    预期：账单「{当月} 账单：共 1 笔预订，总额 600 元，开票状态 PENDING」。
    """
    settle = SettlementPage(page)
    settle.open()
    settle.fill_month(_MONTH)
    settle.query()
    settle.expect_message(
        "{} 账单：共 1 笔预订，总额 600 元，开票状态 PENDING".format(_MONTH))


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2112")
def test_settlement_invoice_without_bookings_rejected(page):
    """TC-2112 P1 结算_无预订月份开票_拦截。

    前置：仅幂等重置（无任何预订）。
    步骤：切结算 Tab → 填当前月份 → 直接申请开票。
    预期：错误提示「账单不存在（该月无预订）」。
    """
    settle = SettlementPage(page)
    settle.open()
    settle.fill_month(_MONTH)
    settle.invoice()
    settle.expect_error("账单不存在（该月无预订）")


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2113")
def test_settlement_invoice_success_then_duplicate_rejected(page, booked_app):
    """TC-2113 P1 结算_开票成功后重复开票_状态机拦截。

    前置：API 造数已审批申请 + 600 元机票预订（booked_app）。
    步骤：切结算 Tab → 填当前月份 → 申请开票 → 再次申请开票。
    预期：先「开票成功：INV-{月}-{序号}」，后「账单已开票」。
    """
    settle = SettlementPage(page)
    settle.open()
    settle.fill_month(_MONTH)
    settle.invoice()
    settle.expect_message(r"开票成功：INV-\d{4}-\d{2}-\d+")
    settle.invoice()
    settle.expect_error("账单已开票")
