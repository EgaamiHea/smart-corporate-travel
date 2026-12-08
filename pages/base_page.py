# -*- coding: utf-8 -*-
"""页面对象基类：封装 Flutter Web 语义树加载等待与公共导航动作。

被测对象是 Flutter Web（Wasm 渲染）。Flutter 通过 SemanticsBinding.ensureSemantics()
将语义树输出为 DOM 节点（flt-semantics），节点文本以 aria-label 或元素内容输出，
因此 Playwright 用 _sem()（get_by_text + get_by_label 合并）统一兼容两类节点。
渲染完成前页面只有 "Enable accessibility" 按钮，必须等 flt-semantics 挂载且
NavigationBar 可见后才可交互。
"""
import re
import sys

from playwright.sync_api import Page, expect

from config.settings import settings

# Flutter 语义树挂载等待上限（首次加载含 wasm 下载，实测 10~20 秒）
_SEMANTICS_TIMEOUT_MS = 60_000


class BasePage(object):
    # 全选快捷键随平台变化：macOS 为 Meta+a，Linux（GitHub Actions CI）为 Control+a
    _SELECT_ALL = "Meta+a" if sys.platform == "darwin" else "Control+a"

    def __init__(self, page: Page):
        self.page = page

    def goto(self):
        """打开被测应用并等待 Flutter 语义树就绪（NavigationBar 可交互）。"""
        self.page.goto(settings.UI_BASE_URL)
        # 语义树为嵌套 flt-semantics 节点，.first 避免 strict mode 多匹配
        expect(self.page.locator("flt-semantics").first).to_be_attached(
            timeout=_SEMANTICS_TIMEOUT_MS)
        # NavigationBar 出现才代表首帧业务内容渲染完成（默认落在「申请」Tab）
        expect(self.page.get_by_role("tab", name="申请")).to_be_visible(
            timeout=_SEMANTICS_TIMEOUT_MS)

    def switch_tab(self, name: str):
        """切换到指定业务 Tab（申请/审批/预订/结算/AI 助手）。"""
        tab = self.page.get_by_role("tab", name=name)
        expect(tab).to_be_visible(timeout=_SEMANTICS_TIMEOUT_MS)
        tab.click()

    def _sem(self, text: str):
        """按语义文本匹配节点，兼容两类 Flutter 语义 DOM：

        - Text 型节点：文本在元素内容（如状态行、结果提示）→ get_by_text；
        - 组合型节点：文本在 aria-label（如卡片 group、tab）→ get_by_label。

        传入文本按正则解析（get_by_text 字符串默认子串匹配不支持正则，
        故两侧均用 re.compile；断言文本中的中文标点均非正则元字符，安全）。
        """
        return self.page.get_by_text(re.compile(text)).or_(
            self.page.get_by_label(re.compile(text)))

    def expect_message(self, text: str, timeout_ms: int = 15_000):
        """断言结果提示区出现指定文本（各页操作反馈均为页面内 Text）。"""
        expect(self._sem(text).first).to_be_visible(timeout=timeout_ms)

    def expect_error(self, text: str, timeout_ms: int = 15_000):
        """断言出现指定错误提示（参数校验/状态机拦截反馈）。"""
        expect(self._sem(text).first).to_be_visible(timeout=timeout_ms)

    def label_text(self, text: str) -> str:
        """返回匹配语义节点的可见文本（aria-label 或元素内容），供用例断言实际值。"""
        el = self._sem(text).first
        return (el.get_attribute("aria-label") or el.inner_text() or "").strip()

    def _clear_field(self, locator):
        """清空 Flutter 语义输入框：fill("") 不生效，用键盘全选删除模拟真实清空。"""
        self._focus_field(locator)
        self.page.keyboard.press(self._SELECT_ALL)
        self.page.keyboard.press("Backspace")

    def _focus_field(self, locator):
        """点击并等到语义输入框真实聚焦。

        CI 慢环境实测：click 返回时 Flutter 框架尚未把焦点交给内部输入框，
        紧随的全选/键入会丢给页面（提交仍是默认值），故必须显式等 focused。
        """
        locator.click()
        expect(locator).to_be_focused(timeout=5_000)

    def _set_field(self, locator, value: str):
        """向 Flutter 语义输入框写入值：fill() 对语义树输入框不生效
        （实测 fill 后 value 属性恒为 None、提交仍是旧值），
        必须聚焦 → 全选删除 → 键盘逐字输入。
        type 每键间隔 30ms：慢环境下连发按键会被 Flutter 丢键造成输入不完整。"""
        self._focus_field(locator)
        self.page.keyboard.press(self._SELECT_ALL)
        self.page.keyboard.press("Backspace")
        self.page.keyboard.type(value, delay=30)
