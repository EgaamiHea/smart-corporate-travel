# -*- coding: utf-8 -*-
"""预订页 Page Object：差标校验、企业月结预订（超标拦截）。

定位器全部基于 Flutter 语义树（见 base_page 说明），用例层禁止接触 locator。
"""
from playwright.sync_api import Page

from pages.base_page import BasePage


class BookingPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self._app_id = page.get_by_role("textbox", name="申请单号")
        self._type = page.get_by_role("textbox", name="产品类型")
        self._product = page.get_by_role("textbox", name="产品名称")
        self._amount = page.get_by_role("textbox", name="金额（元）")
        self._check_btn = page.get_by_role("button", name="差标校验")
        self._book_btn = page.get_by_role("button", name="企业预订")

    def open(self):
        self.goto()
        self.switch_tab("预订")

    def fill_app_id(self, app_id: str):
        """改写申请单号（默认值 AP-1000 为造数前占位；键盘方案，fill 不生效）。"""
        self._set_field(self._app_id, app_id)

    def fill_amount(self, value: str):
        """覆盖预订金额（默认 600 元在差标内，超标用例填 2000；键盘方案）。"""
        self._set_field(self._amount, value)

    def check(self):
        """差标校验（policy/check）。"""
        self._check_btn.click()

    def book(self):
        """企业预订（月结，charge=COMPANY）。"""
        self._book_btn.click()
