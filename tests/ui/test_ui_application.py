# -*- coding: utf-8 -*-
"""出差申请页 UI 用例（契约：docs/api_application_contract.md）。

差标基线：北京 800 元/天；默认行程 3 天 → 差标 2400 元。
"""
import pytest

from pages.application_page import ApplicationPage

pytestmark = pytest.mark.domain("corporate-travel")


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2101")
def test_application_submit_default_success(page):
    """TC-2101 P0 出差申请_默认信息提交_成功。

    前置：Mock 环境幂等重置（autouse）。
    步骤：打开申请页（默认表单）→ 提交申请。
    预期：消息「申请提交成功：AP0001，差标 2400 元，正常审批流」。
    """
    app_page = ApplicationPage(page)
    app_page.open()
    app_page.submit()
    app_page.expect_message("申请提交成功：AP0001，差标 2400 元，正常审批流")


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2102")
def test_application_budget_over_std_requires_higher_approval(page):
    """TC-2102 P1 出差申请_预算超差标_标记升级审批。

    步骤：预算填 5000（> 差标 2400）→ 提交申请。
    预期：消息「申请提交成功：AP0001，差标 2400 元，预算超差标需升级审批」。
    """
    app_page = ApplicationPage(page)
    app_page.open()
    app_page.fill_budget("5000")
    app_page.submit()
    app_page.expect_message("申请提交成功：AP0001，差标 2400 元，预算超差标需升级审批")


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2103")
def test_application_empty_dest_city_rejected(page):
    """TC-2103 P1 出差申请_目的地清空提交_参数校验拦截。

    步骤：清空目的地城市 → 提交申请。
    预期：错误提示「employee/dept/dest_city/start_date/end_date/purpose 必填」。
    """
    app_page = ApplicationPage(page)
    app_page.open()
    app_page.clear_dest()
    app_page.submit()
    app_page.expect_error("employee/dept/dest_city/start_date/end_date/purpose 必填")
