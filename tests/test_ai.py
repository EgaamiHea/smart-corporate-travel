# -*- coding: utf-8 -*-
"""AI 差旅助手接口用例（DeepSeek 代理 / mock 双模式，契约见 docs/README.md）。"""
import pytest

pytestmark = pytest.mark.domain("corporate-travel")


@pytest.fixture(autouse=True)
def _reset(admin_api):
    status, body = admin_api.reset()
    assert status == 200 and body["code"] == 0, "环境重置失败: {}".format(body)
    yield


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2020")
def test_ai_assistant_keyword_hits_mock_answer(ai_api):
    """TC-2020 AI助手_关键词差标_命中规则模板 (P0)。

    断言：mock 模式（未配 key 时确定性回答），回答包含"差标"关键词。
    """
    status, body = ai_api.assistant("我们公司的差标是多少？")
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    assert body["data"]["mode"] == "mock", "未配 DEEPSEEK_API_KEY 时应为 mock 模式"
    assert "差标" in body["data"]["answer"], "回答应包含差标内容，实际 {}".format(body["data"]["answer"])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="corporate-v0.1", req="TC-2021")
def test_ai_assistant_empty_query_fails(ai_api):
    """TC-2021 AI助手_query为空_参数校验失败 (P1)。

    断言：HTTP 400 + code 1001。
    """
    status, body = ai_api.assistant("")
    assert status == 400, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 1001, "业务码应为 1001，实际 {}".format(body["code"])
