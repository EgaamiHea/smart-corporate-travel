# -*- coding: utf-8 -*-
"""测试装配层：夹具与全局配置注入（分层依赖注入，用例层零环境搭建）。

依赖方向单向：用例 → conftest fixtures → apis/config 封装层，不反向引用被测代码。
"""
import pytest
from playwright.sync_api import sync_playwright

from apis.base_api import ApiClient
from apis.business_api import AdminApi, AiApi, ApplicationApi, BookingApi, \
    PolicyApi, SettlementApi
from config.settings import settings


@pytest.fixture(scope="session")
def _playwright():
    """会话级 playwright 实例，所有 request context 共享（Sync API 不允许多个实例）。"""
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def api_context(_playwright):
    """会话级 API 请求上下文（复用 Playwright APIRequestContext）。"""
    if not settings.ready:
        pytest.skip("BASE_URL/API_TOKEN 未配置（检查 .env）")
    context = _playwright.request.new_context(
        base_url=settings.BASE_URL,
        extra_http_headers={"Authorization": "Bearer " + settings.API_TOKEN},
    )
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def api_client(api_context):
    return ApiClient(api_context)


@pytest.fixture(scope="session")
def application_api(api_client):
    """申请与审批共用（approve 挂在 ApplicationApi）。"""
    return ApplicationApi(api_client)


@pytest.fixture(scope="session")
def policy_api(api_client):
    return PolicyApi(api_client)


@pytest.fixture(scope="session")
def booking_api(api_client):
    return BookingApi(api_client)


@pytest.fixture(scope="session")
def settlement_api(api_client):
    return SettlementApi(api_client)


@pytest.fixture(scope="session")
def ai_api(api_client):
    return AiApi(api_client)


@pytest.fixture(scope="session")
def admin_api(api_client):
    """测试造数入口（幂等 reset）。"""
    return AdminApi(api_client)
