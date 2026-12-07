# -*- coding: utf-8 -*-
"""预订页 UI 用例（契约：docs/api_policy_contract.md、docs/api_booking_contract.md）。

差标基线：北京 800 元/天；企业预订月结（charge=COMPANY）。
"""
import pytest

from pages.booking_page import BookingPage

pytestmark = pytest.mark.domain("corporate-travel")


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2108")
def test_booking_policy_check_within_limit(page, approved_app):
    """TC-2108 P0 预订_差标校验_金额在差标内通过。

    前置：API 造数已审批通过的申请（approved_app）。
    步骤：切预订 Tab → 填申请单号 → 差标校验（默认金额 600）。
    预期：消息「差标校验通过（日限 800 元）」。
    """
    booking = BookingPage(page)
    booking.open()
    booking.fill_app_id(approved_app)
    booking.check()
    booking.expect_message("差标校验通过（日限 800 元）")


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2109")
def test_booking_policy_check_over_daily_limit_rejected(page, approved_app):
    """TC-2109 P1 预订_差标校验_金额超日限拦截。

    步骤：金额填 2000（> 日限 800）→ 差标校验。
    预期：消息「超出差标 1200 元（日限 800 元），无法预订」。
    """
    booking = BookingPage(page)
    booking.open()
    booking.fill_app_id(approved_app)
    booking.fill_amount("2000")
    booking.check()
    booking.expect_message("超出差标 1200 元（日限 800 元），无法预订")


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2110")
def test_booking_submit_success_company_charge(page, approved_app):
    """TC-2110 P0 预订_企业预订_月结成功。

    前置：API 造数已审批通过的申请（approved_app）。
    步骤：切预订 Tab → 填申请单号 → 企业预订（默认 600 元）。
    预期：消息「预订成功：BK0002（COMPANY 支付）」（单号按幂等造数序列）。
    """
    booking = BookingPage(page)
    booking.open()
    booking.fill_app_id(approved_app)
    booking.book()
    booking.expect_message(r"预订成功：BK\d+（COMPANY 支付）")
