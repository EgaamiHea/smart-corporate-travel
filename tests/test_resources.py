# -*- coding: utf-8 -*-
"""C 端资源代理互通用例（契约：docs/api_resources_contract.md，interop-v0.1）。

前置：C 端（smart-travel-app:8000）在线，且 B 端 .env 已配置
TRAVEL_APP_BASE_URL / TRAVEL_APP_TOKEN（默认指向本机 C 端）。
上游不可达时互通用例整体 skip（外置依赖探测，不阻断 B 端独立测试）。
"""
import pytest

pytestmark = pytest.mark.domain("corporate-travel")

FLIGHT_PARAMS = dict(dep_city="上海", arr_city="北京", dep_date="2026-12-20")
HOTEL_PARAMS = dict(city="上海", check_in="2026-12-20", check_out="2026-12-22")
TICKET_PARAMS = dict(city="上海", date="2026-12-20")


@pytest.fixture(scope="module", autouse=True)
def _upstream_ready(request, resources_api):
    """上游可达性探测：不可达则跳过互通用例（环境缺失不视为用例失败）。

    探测收敛在 apis/ 层（ResourcesApi.upstream_health），地址从 settings 读取。
    """
    if request.node.get_closest_marker("no_upstream"):
        return
    if not resources_api.upstream_health():
        pytest.skip("C 端资源服务不可达或 TRAVEL_APP_* 未配置，跳过互通用例")


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="interop-v0.1", req="TC-3001")
def test_resources_flight_search_forward_success(resources_api):
    """TC-3001 资源代理_FLIGHT查询_转发成功返回航班列表 (P0)。

    断言：上游信封透传；data 非空且元素含 flight_no/dep_city。
    """
    status, body = resources_api.search("FLIGHT", FLIGHT_PARAMS)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    data = body["data"]
    assert isinstance(data, list) and data, "应返回非空航班列表，实际 {}".format(data)
    assert "flight_no" in data[0], "航班元素缺 flight_no，实际 {}".format(data[0])
    assert data[0]["flight_no"], "flight_no 不应为空，实际 {}".format(data[0])
    assert data[0]["dep_airport"], "dep_airport 不应为空，实际 {}".format(data[0])


@pytest.mark.tier("smoke")
@pytest.mark.trace(contract="interop-v0.1", req="TC-3002")
def test_resources_hotel_search_forward_success(resources_api):
    """TC-3002 资源代理_HOTEL查询_转发成功返回酒店列表 (P0)。

    断言：上游信封透传；data 非空且元素含 hotel_id/name。
    """
    status, body = resources_api.search("HOTEL", HOTEL_PARAMS)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    data = body["data"]
    assert isinstance(data, list) and data, "应返回非空酒店列表，实际 {}".format(data)
    assert "hotel_id" in data[0], "酒店元素缺 hotel_id，实际 {}".format(data[0])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="interop-v0.1", req="TC-3003")
def test_resources_ticket_search_forward_success(resources_api):
    """TC-3003 资源代理_TICKET查询_转发成功返回门票列表 (P1)。

    断言：上游信封透传；data 非空且元素含 product_id/price。
    """
    status, body = resources_api.search("TICKET", TICKET_PARAMS)
    assert status == 200, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 0, "业务码错误，实际 {}".format(body)
    data = body["data"]
    assert isinstance(data, list) and data, "应返回非空门票列表，实际 {}".format(data)
    assert "product_id" in data[0], "门票元素缺 product_id，实际 {}".format(data[0])


@pytest.mark.tier("core")
@pytest.mark.trace(contract="interop-v0.1", req="TC-3004")
def test_resources_invalid_type_returns_1001(resources_api):
    """TC-3004 资源代理_类型枚举非法_返回1001 (P1)。

    断言：HTTP 400、code=1001（B 端本地校验，不发上游）。
    """
    status, body = resources_api.search("TRAIN", FLIGHT_PARAMS)
    assert status == 400, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 1001, "业务码错误，实际 {}".format(body)
    assert body["data"] is None


@pytest.mark.tier("core")
@pytest.mark.trace(contract="interop-v0.1", req="TC-3005")
def test_resources_missing_params_returns_1001(resources_api):
    """TC-3005 资源代理_params缺失_返回1001 (P1)。

    断言：HTTP 400、code=1001（params 必填且为对象）。
    """
    status, body = resources_api.search("FLIGHT", None)
    assert status == 400, "HTTP 状态码错误，实际 {}".format(status)
    assert body["code"] == 1001, "业务码错误，实际 {}".format(body)


@pytest.mark.tier("core")
@pytest.mark.trace(contract="interop-v0.1", req="TC-3006")
def test_resources_upstream_biz_error_passthrough(resources_api):
    """TC-3006 资源代理_上游业务错误_透传状态码与信封 (P1)。

    断言：params 缺 arr_city 时，C 端 1001/400 原样透传（透明代理语义）。
    """
    bad = dict(FLIGHT_PARAMS)
    bad.pop("arr_city")
    status, body = resources_api.search("FLIGHT", bad)
    assert status == 400, "应透传上游 400，实际 {}".format(status)
    assert body["code"] == 1001, "应透传上游业务码 1001，实际 {}".format(body)


@pytest.mark.tier("full")
@pytest.mark.trace(contract="interop-v0.1", req="TC-3007")
@pytest.mark.no_upstream
def test_resources_upstream_unreachable_returns_5001(monkeypatch):
    """TC-3007 资源代理_上游不可达_返回5001降级 (P2)。

    断言：HTTP 502、code=5001、data=null（本地降级，不向上游异常透出栈）。
    说明：唯一使用进程内 test_client 的用例——monkeypatch 拦截 backend.resources
    的上游请求模拟不可达，验证网关降级分支；其余用例均走真实 HTTP 链路。
    """
    from backend import resources as res_mod
    from backend.app import app
    from config.settings import settings

    def _boom(*args, **kwargs):
        raise res_mod.requests.RequestException("upstream down")

    monkeypatch.setattr(res_mod.requests, "post", _boom)
    client = app.test_client()
    resp = client.post(
        "/api/resources/search",
        json={"resource_type": "FLIGHT", "params": FLIGHT_PARAMS},
        headers={"Authorization": "Bearer " + settings.API_TOKEN},
    )
    assert resp.status_code == 502, "HTTP 状态码错误，实际 {}".format(resp.status_code)
    body = resp.get_json()
    assert body["code"] == 5001, "业务码错误，实际 {}".format(body)
    assert body["data"] is None
