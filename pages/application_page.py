# -*- coding: utf-8 -*-
"""出差申请页 Page Object：提交申请（差标内 / 超差标升级审批）。

定位器全部基于 Flutter 语义树（见 base_page 说明），用例层禁止接触 locator。
"""
from playwright.sync_api import Page

from pages.base_page import BasePage


class ApplicationPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self._employee = page.get_by_role("textbox", name="出差人")
        self._dept = page.get_by_role("textbox", name="部门")
        self._dest = page.get_by_role("textbox", name="目的地城市")
        self._start = page.get_by_role("textbox", name="开始日期")
        self._end = page.get_by_role("textbox", name="结束日期")
        self._purpose = page.get_by_role("textbox", name="出差事由")
        self._budget = page.get_by_role("textbox", name="预算（留空按差标）")
        self._submit_btn = page.get_by_role("button", name="提交申请")

    def open(self):
        """打开应用（默认落在「申请」Tab，无需切换）。"""
        self.goto()

    def submit(self):
        """按当前表单内容提交申请（断言由用例层完成）。"""
        self._submit_btn.click()

    def fill_budget(self, value: str):
        """覆盖预算输入（留空时后端按差标计算；键盘方案，fill 对语义框不生效）。"""
        self._set_field(self._budget, value)

    def clear_dest(self):
        """清空目的地城市（参数校验异常用例，Meta+a 全选删除）。"""
        self._clear_field(self._dest)
