# -*- coding: utf-8 -*-
"""AI 差旅助手页 Page Object：企业差旅政策问答（DeepSeek 代理 / mock 双模式）。

定位器全部基于 Flutter 语义树（见 base_page 说明），用例层禁止接触 locator。
"""
from playwright.sync_api import Page

from pages.base_page import BasePage


class AiPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self._query_box = page.get_by_role("textbox", name="差旅政策问题")
        self._ask_btn = page.get_by_role("button", name="提问")

    def open(self):
        self.goto()
        self.switch_tab("AI 助手")

    def ask(self):
        """按默认问题（差标）提问并等待答案卡片出现。"""
        self._ask_btn.click()

    def ask_with_query(self, query: str):
        """改写问题后提问（提交后输入框会被页面清空；键盘方案，fill 不生效）。"""
        self._set_field(self._query_box, query)
        self._ask_btn.click()
