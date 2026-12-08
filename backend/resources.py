# -*- coding: utf-8 -*-
"""C 端资源代理：企业预订前查询 C 端（smart-travel-app）机票/酒店/门票资源。

契约：docs/api_resources_contract.md（interop-v0.1）
设计：透明代理——透传上游（C 端）状态码与统一信封；仅在上游不可达/非 JSON 时
降级为 5001/502。上游地址与凭据每次请求时从环境变量读取
（TRAVEL_APP_BASE_URL / TRAVEL_APP_TOKEN，禁止写死在代码里），
便于测试注入与双端独立部署。
"""
import os

import requests
from flask import Blueprint, request

# 资源类型 → C 端搜索接口路径（与 C 端契约锚定，不随上游实现漂移）
RESOURCE_ROUTES = {
    "FLIGHT": "/api/flight/search",
    "HOTEL": "/api/hotel/search",
    "TICKET": "/api/ticket/search",
}

UPSTREAM_TIMEOUT = 10  # 上游查询超时保护（秒）


def _get_body():
    try:
        return request.get_json(force=True) or {}
    except Exception:
        return None


def create_resources_blueprint(require_token, ok, err):
    """依赖注入装配：鉴权与信封工具由 app.py 提供，避免循环导入。"""

    bp = Blueprint("resources", __name__, url_prefix="/api/resources")

    @bp.route("/search", methods=["POST"])
    @require_token
    def search():
        body = _get_body() or {}
        resource_type = body.get("resource_type")
        params = body.get("params")
        if resource_type not in RESOURCE_ROUTES:
            return err(1001, "resource_type 枚举非法（FLIGHT/HOTEL/TICKET）")
        if not isinstance(params, dict) or not params:
            return err(1001, "params 必填且为对象")

        base_url = os.environ.get(
            "TRAVEL_APP_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
        token = os.environ.get(
            "TRAVEL_APP_TOKEN", os.environ.get("API_TOKEN", "dev-token"))
        try:
            upstream = requests.post(
                base_url + RESOURCE_ROUTES[resource_type],
                json=params,
                headers={"Authorization": "Bearer " + token},
                timeout=UPSTREAM_TIMEOUT,
            )
        except requests.RequestException:
            return err(5001, "上游资源服务不可达", http=502)
        try:
            return upstream.json(), upstream.status_code
        except ValueError:
            return err(5001, "上游返回非 JSON 响应", http=502)

    return bp
