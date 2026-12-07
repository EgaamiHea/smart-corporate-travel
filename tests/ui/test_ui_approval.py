# -*- coding: utf-8 -*-
"""审批页 UI 用例（契约：docs/api_application_contract.md）。

状态机：PENDING →(通过/驳回)→ APPROVED/REJECTED；超标单据需 force 特批。
"""
import pytest

from pages.application_page import ApplicationPage
from pages.approval_page import ApprovalPage

pytestmark = pytest.mark.domain("corporate-travel")


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2104")
def test_approval_query_and_approve_flow(page):
    """TC-2104 P0 审批_查询状态后通过_全链路。

    前置：UI 提交默认申请（AP0001，PENDING）。
    步骤：切审批 Tab → 填 AP0001 → 查询状态 → 通过。
    预期：状态行「申请单 AP0001：张三 → 北京，状态 PENDING，正常审批流」，
          消息「审批完成：APPROVED」。
    """
    app_page = ApplicationPage(page)
    app_page.open()
    app_page.submit()
    app_page.expect_message("申请提交成功：AP0001")

    approval = ApprovalPage(page)
    approval.switch_tab("审批")
    approval.fill_app_id("AP0001")
    approval.query()
    approval.expect_message("申请单 AP0001：张三 → 北京，状态 PENDING，正常审批流")
    approval.approve()
    approval.expect_message("审批完成：APPROVED")


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2105")
def test_approval_query_missing_application_shows_error(page):
    """TC-2105 P1 审批_查询不存在单号_错误提示。

    步骤：切审批 Tab → 查询默认占位单号 AP-1000（reset 后不存在）。
    预期：错误提示「申请单不存在」。
    """
    approval = ApprovalPage(page)
    approval.open()
    approval.query()
    approval.expect_error("申请单不存在")


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2106")
def test_approval_duplicate_approve_rejected(page, approved_app):
    """TC-2106 P1 审批_已审批单据再次审批_状态机拦截。

    前置：API 造数已审批通过的申请（approved_app）。
    步骤：切审批 Tab → 填该单号 → 再点通过。
    预期：错误提示「申请单状态不允许审批」。
    """
    approval = ApprovalPage(page)
    approval.open()
    approval.fill_app_id(approved_app)
    approval.approve()
    approval.expect_error("申请单状态不允许审批")


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2107")
def test_approval_over_budget_force_upgrade_then_success(page):
    """TC-2107 P1 审批_超标单据_未勾 force 拦截后特批成功。

    步骤：UI 申请预算 5000（超标）→ 审批页直接通过 → 被拦截；
          勾选「升级审批」开关 → 再次通过。
    预期：先「超出差标，需升级审批（force=true）」，后「审批完成：APPROVED」。
    """
    app_page = ApplicationPage(page)
    app_page.open()
    app_page.fill_budget("5000")
    app_page.submit()
    app_page.expect_message("申请提交成功：AP0001，差标 2400 元，预算超差标需升级审批")

    approval = ApprovalPage(page)
    approval.switch_tab("审批")
    approval.fill_app_id("AP0001")
    approval.approve()
    approval.expect_error("超出差标，需升级审批（force=true）")
    approval.enable_force()
    approval.approve()
    approval.expect_message("审批完成：APPROVED")
