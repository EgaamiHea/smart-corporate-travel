# -*- coding: utf-8 -*-
"""审批页 Page Object：查询状态、通过/驳回、升级审批（force 特批）。

定位器全部基于 Flutter 语义树（见 base_page 说明），用例层禁止接触 locator。
"""
from playwright.sync_api import Page

from pages.base_page import BasePage


class ApprovalPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self._app_id = page.get_by_role("textbox", name="申请单号")
        self._approver = page.get_by_role("textbox", name="审批人")
        self._comment = page.get_by_role("textbox", name="审批意见")
        self._force_switch = page.get_by_role("switch", name="升级审批")
        self._query_btn = page.get_by_role("button", name="查询状态")
        self._ok_btn = page.get_by_role("button", name="通过")
        self._reject_btn = page.get_by_role("button", name="驳回")

    def open(self):
        self.goto()
        self.switch_tab("审批")

    def fill_app_id(self, app_id: str):
        """改写申请单号（默认值 AP-1000 为造数前占位；键盘方案，fill 不生效）。"""
        self._set_field(self._app_id, app_id)

    def query(self):
        """查询申请单状态。"""
        self._query_btn.click()

    def approve(self):
        """审批通过（result=APPROVE）。"""
        self._ok_btn.click()

    def reject(self):
        """审批驳回（result=REJECT）。"""
        self._reject_btn.click()

    def enable_force(self):
        """勾选「升级审批（force 特批）」开关（超标单据特批链路）。"""
        self._force_switch.click()
