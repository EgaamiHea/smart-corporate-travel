# -*- coding: utf-8 -*-
"""测试装配层：夹具与全局配置注入（分层依赖注入，用例层零环境搭建）。

依赖方向单向：用例 → conftest fixtures → apis/config 封装层，不反向引用被测代码。
"""
import pytest
from playwright.sync_api import sync_playwright

from apis.base_api import ApiClient
from apis.business_api import AdminApi, AiApi, ApplicationApi, BookingApi, \
    PolicyApi, ResourcesApi, SettlementApi
from config.settings import settings


def pytest_addoption(parser):
    """注册 --tier 选项：按用例等级（smoke/core/full）过滤收集。"""
    parser.addoption(
        "--tier", action="store", default=None,
        help="只运行指定等级用例：smoke / core / full",
    )


def pytest_collection_modifyitems(config, items):
    """按 @pytest.mark.tier(等级) 过滤用例（如 --tier smoke 只留冒烟）。"""
    tier = config.getoption("--tier")
    if not tier:
        return
    selected = [
        item for item in items
        if any(m.name == "tier" and tier in m.args
               for m in item.iter_markers())
    ]
    deselected = [item for item in items if item not in selected]
    if deselected:
        config.hook.pytest_deselected(items=deselected)
    items[:] = selected


@pytest.fixture(scope="session")
def _playwright():
    """会话级 playwright 实例，所有 request context 共享（Sync API 不允许多个实 例）。"""
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(_playwright):
    """会话级 Chromium 实例（进程复用，页面在 function 级隔离）。"""
    if not settings.ui_ready:
        pytest.skip("UI_BASE_URL 未配置（检查 .env）")
    browser = _playwright.chromium.launch(headless=True)
    yield browser
    browser.close()


@pytest.fixture(scope="function")
def page(browser):
    """函数级页面：用例间上下文隔离（每次重新加载 Flutter 语义树）。"""
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    yield page
    context.close()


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
def resources_api(api_client):
    """C 端资源代理（互通：依赖 C 端 8000 在线，用例层自行 skip 探测）。"""
    return ResourcesApi(api_client)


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
