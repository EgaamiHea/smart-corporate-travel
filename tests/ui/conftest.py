# -*- coding: utf-8 -*-
"""UI 用例装配：前置幂等重置 + 审批/预订造数（API 层作为 UI 数据准备工具）。

依赖方向：UI 用例 → 本文件 fixtures → apis 封装层（与接口用例共用），
不反向引用被测代码。
"""
import pytest

FIELDS = dict(
    employee="张三", dept="研发部", dest_city="北京",
    start_date="2026-12-20", end_date="2026-12-22", purpose="参加技术峰会",
)


@pytest.fixture(autouse=True)
def _reset_before_ui(admin_api):
    """每条 UI 用例前幂等重建 Mock 数据（保证单号/账单金额确定性）。"""
    status, body = admin_api.reset()
    assert status == 200 and body["code"] == 0, "环境重置失败: {}".format(body)


@pytest.fixture
def approved_app(application_api):
    """造数：默认字段申请 + 李经理审批通过，返回申请单号（reset 后必为 AP0001）。"""
    status, body = application_api.create(**FIELDS)
    assert status == 200 and body["code"] == 0, "申请造数失败: {}".format(body)
    app_id = body["data"]["application_id"]
    status, body = application_api.approve(app_id, "李经理", "APPROVE")
    assert status == 200 and body["code"] == 0, "审批造数失败: {}".format(body)
    return app_id


@pytest.fixture
def booked_app(approved_app, booking_api):
    """造数：已审批申请 + 600 元机票预订（结算页前置数据），返回申请单号。"""
    status, body = booking_api.create(approved_app, "FLIGHT", "CA1831 经济舱", 600)
    assert status == 200 and body["code"] == 0, "预订造数失败: {}".format(body)
    return approved_app
