# -*- coding: utf-8 -*-
"""AI 差旅助手页 UI 用例（契约：docs/api_ai_contract.md）。

模式断言策略（与接口用例一致）：自动化测试环境 backend 以 mock 模式启动
（不注入 DEEPSEEK_API_KEY），断言确定性模板输出；llm 模式仅演示用。
"""
import pytest

from pages.ai_page import AiPage

pytestmark = pytest.mark.domain("corporate-travel")


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2114")
def test_ai_policy_question_returns_mock_answer(page):
    """TC-2114 P0 AI助手_差标政策问答_mock 模式确定性答案。

    步骤：切 AI 助手 Tab → 按默认问题「我们公司的差标是多少？」提问。
    预期：答案卡片含「北京/上海 800 元」，且「模式：mock」。
    """
    ai = AiPage(page)
    ai.open()
    ai.ask()
    ai.expect_message("北京/上海 800 元")
    ai.expect_message("模式：mock")


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2115")
def test_ai_unknown_question_falls_back_to_guide(page):
    """TC-2115 P1 AI助手_未命中关键词问答_兜底指引。

    步骤：改写问题「今天天气如何」（无差标/报销/审批关键词）→ 提问。
    预期：答案卡片含兜底文案「请咨询差旅顾问获取帮助」，且「模式：mock」。
    """
    ai = AiPage(page)
    ai.open()
    ai.ask_with_query("今天天气如何")
    ai.expect_message("请咨询差旅顾问获取帮助")
    ai.expect_message("模式：mock")
