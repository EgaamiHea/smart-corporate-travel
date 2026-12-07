# -*- coding: utf-8 -*-
"""结算页 Page Object：月结账单查询、企业开票。

定位器全部基于 Flutter 语义树（见 base_page 说明），用例层禁止接触 locator。
"""
from playwright.sync_api import Page

from pages.base_page import BasePage


class SettlementPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self._month = page.get_by_role("textbox", name="账单月份")
        self._title = page.get_by_role("textbox", name="发票抬头")
        self._tax_no = page.get_by_role("textbox", name="税号")
        self._query_btn = page.get_by_role("button", name="查询账单")
        self._invoice_btn = page.get_by_role("button", name="申请开票")

    def open(self):
        self.goto()
        self.switch_tab("结算")

    def fill_month(self, month: str):
        """改写账单月份（YYYY-MM，默认 2026-12 为静态占位；键盘方案，fill 不生效）。"""
        self._set_field(self._month, month)

    def query(self):
        """查询月结账单。"""
        self._query_btn.click()

    def invoice(self):
        """申请企业开票。"""
        self._invoice_btn.click()
