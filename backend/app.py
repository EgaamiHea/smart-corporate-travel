# -*- coding: utf-8 -*-
"""企业商旅 Mock 后端入口（按 docs/ 三份契约实现）。

启动：python -m backend.app（默认 127.0.0.1:8001，MOCK_PORT 可覆盖）
"""
import functools
import json
import os
from datetime import datetime

import requests
from flask import Flask, jsonify, request

from .resources import create_resources_blueprint
from .store import daily_limit, store

API_TOKEN = os.environ.get("API_TOKEN", "dev-token")
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")


# ---------- 信封与鉴权 ----------
def ok(data=None, message="success"):
    return jsonify({"code": 0, "message": message, "data": data}), 200


def err(code, message, http=400):
    return jsonify({"code": code, "message": message, "data": None}), http


def require_token(view):
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer ") or auth[7:] != API_TOKEN:
            return jsonify({"code": 401, "message": "unauthorized", "data": None}), 401
        return view(*args, **kwargs)

    return wrapper


def get_body():
    try:
        return request.get_json(force=True) or {}
    except Exception:
        return None


def valid_date(value):
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except (TypeError, ValueError):
        return False


app = Flask(__name__)
app.register_blueprint(create_resources_blueprint(require_token, ok, err))


@app.after_request
def allow_cors(resp):
    """Flutter Web 跨端口访问 Mock 后端所需（开发/测试环境放行）。"""
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization"
    return resp


@app.route("/api/<path:path>", methods=["OPTIONS"])
@app.route("/<path:path>", methods=["OPTIONS"])
def preflight(path):
    return ok({"message": "preflight ok"})


# ---------- 健康检查与造数 ----------
@app.route("/healthz")
def healthz():
    return ok({"status": "UP"})


@app.route("/api/admin/reset", methods=["POST"])
def reset():
    store.seed()
    return ok({"message": "reset done"})


# ---------- 出差申请与审批 ----------
@app.route("/api/application", methods=["POST"])
@require_token
def create_application():
    body = get_body()
    if body is None:
        return err(1001, "invalid json")
    employee = body.get("employee")
    dept = body.get("dept")
    dest_city = body.get("dest_city")
    start_date = body.get("start_date")
    end_date = body.get("end_date")
    purpose = body.get("purpose")
    if not all([employee, dept, dest_city, start_date, end_date, purpose]):
        return err(1001, "employee/dept/dest_city/start_date/end_date/purpose 必填")
    if not valid_date(start_date) or not valid_date(end_date) or end_date < start_date:
        return err(1001, "日期格式错误或 end_date 早于 start_date")

    days = (datetime.strptime(end_date, "%Y-%m-%d") - datetime.strptime(start_date, "%Y-%m-%d")).days + 1
    std_budget = daily_limit(dest_city) * days
    budget = body.get("budget") or std_budget
    if not isinstance(budget, int) or budget <= 0:
        return err(1001, "budget 应为正整数")

    application_id = store.next_id("AP")
    store.applications[application_id] = {
        "application_id": application_id, "employee": employee, "dept": dept,
        "dest_city": dest_city, "start_date": start_date, "end_date": end_date,
        "purpose": purpose, "budget": budget, "std_budget": std_budget,
        "total_days": days, "status": "PENDING",
        "need_higher_approval": budget > std_budget,
        "approve_logs": [], "created_at": datetime.now().isoformat(),
    }
    return ok({
        "application_id": application_id, "status": "PENDING",
        "total_days": days, "std_budget": std_budget,
        "need_higher_approval": store.applications[application_id]["need_higher_approval"],
    })


@app.route("/api/application/<application_id>/approve", methods=["POST"])
@require_token
def approve(application_id):
    app_ = store.applications.get(application_id)
    if app_ is None:
        return err(4001, "申请单不存在", http=404)
    if app_["status"] != "PENDING":
        return err(4002, "申请单状态不允许审批", http=409)
    body = get_body() or {}
    approver = body.get("approver")
    result = body.get("result")
    comment = body.get("comment", "")
    if not approver or result not in ("APPROVE", "REJECT"):
        return err(1001, "approver/result 必填且 result 取 APPROVE/REJECT")
    # 超标单据普通审批拦截，需 force 特批（升级审批）
    if app_["need_higher_approval"] and result == "APPROVE" and not body.get("force"):
        return err(4002, "超出差标，需升级审批（force=true）", http=409)

    app_["status"] = "APPROVED" if result == "APPROVE" else "REJECTED"
    app_["approve_logs"].append({
        "approver": approver, "result": result,
        "comment": comment, "at": datetime.now().isoformat(),
    })
    return ok({"application_id": application_id, "status": app_["status"]})


@app.route("/api/application/<application_id>", methods=["GET"])
@require_token
def application_detail(application_id):
    app_ = store.applications.get(application_id)
    if app_ is None:
        return err(4001, "申请单不存在", http=404)
    return ok(app_)


# ---------- 差标校验与预订 ----------
@app.route("/api/policy/check", methods=["POST"])
@require_token
def policy_check():
    body = get_body() or {}
    application_id = body.get("application_id")
    product_type = body.get("product_type")
    amount = body.get("amount")
    if not application_id or product_type not in ("FLIGHT", "HOTEL", "TRAIN", "CAR"):
        return err(1001, "application_id/product_type 必填且 product_type 枚举合法")
    if not isinstance(amount, int) or amount <= 0:
        return err(1001, "amount 应为正整数")
    app_ = store.applications.get(application_id)
    if app_ is None:
        return err(4001, "申请单不存在", http=404)
    limit = daily_limit(app_["dest_city"])
    within = amount <= limit
    return ok({
        "within_policy": within, "daily_limit": limit,
        "exceed_amount": 0 if within else amount - limit,
    })


@app.route("/api/booking", methods=["POST"])
@require_token
def booking():
    body = get_body() or {}
    application_id = body.get("application_id")
    product_type = body.get("product_type")
    product_name = body.get("product_name")
    amount = body.get("amount")
    if not application_id or not product_name:
        return err(1001, "application_id/product_name 必填")
    if product_type not in ("FLIGHT", "HOTEL", "TRAIN", "CAR"):
        return err(1001, "product_type 枚举非法")
    if not isinstance(amount, int) or amount <= 0:
        return err(1001, "amount 应为正整数")
    app_ = store.applications.get(application_id)
    if app_ is None:
        return err(4001, "申请单不存在", http=404)
    if app_["status"] != "APPROVED":
        return err(4002, "申请单未审批通过，不能预订", http=409)
    if amount > daily_limit(app_["dest_city"]):
        return err(4101, "超出差标", http=409)

    booking_no = store.next_id("BK")
    store.bookings[booking_no] = {
        "booking_no": booking_no, "application_id": application_id,
        "product_type": product_type, "product_name": product_name,
        "amount": amount, "detail": body.get("detail", ""),
        "employee": app_["employee"], "status": "ISSUED",
        "charge": "COMPANY", "created_at": datetime.now().isoformat(),
    }
    return ok({"booking_no": booking_no, "status": "ISSUED", "amount": amount, "charge": "COMPANY"})


@app.route("/api/booking/<booking_no>", methods=["GET"])
@require_token
def booking_detail(booking_no):
    b = store.bookings.get(booking_no)
    if b is None:
        return err(4001, "预订不存在", http=404)
    return ok(b)


# ---------- 月结与开票 ----------
def _settlement(month):
    items = []
    for b in store.bookings.values():
        if b["created_at"][:7] == month:
            items.append(b)
    total = sum(i["amount"] for i in items)
    return {
        "company": "示例科技有限公司", "month": month,
        "total_amount": total, "booking_count": len(items), "items": items,
        "status": store.invoices.get(month, {}).get("status", "PENDING"),
    }


@app.route("/api/settlement/<month>", methods=["GET"])
@require_token
def settlement(month):
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return err(1001, "month 格式应为 YYYY-MM")
    return ok(_settlement(month))


@app.route("/api/settlement/<month>/invoice", methods=["POST"])
@require_token
def invoice(month):
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return err(1001, "month 格式应为 YYYY-MM")
    body = get_body() or {}
    invoice_title = body.get("invoice_title")
    tax_no = body.get("tax_no")
    if not invoice_title or not tax_no:
        return err(1001, "invoice_title/tax_no 必填")
    current = _settlement(month)
    if current["status"] == "INVOICED":
        return err(4002, "账单已开票", http=409)
    if current["booking_count"] == 0:
        return err(4001, "账单不存在（该月无预订）", http=404)
    invoice_no = "INV-{}-{}".format(month, store.next_id(""))
    store.invoices[month] = {
        "invoice_no": invoice_no, "month": month,
        "invoice_title": invoice_title, "tax_no": tax_no,
        "total_amount": current["total_amount"], "status": "INVOICED",
    }
    return ok({"invoice_no": invoice_no, "month": month,
               "total_amount": current["total_amount"], "status": "INVOICED"})


# ---------- AI 差旅助手（DeepSeek 代理 / mock 规则模板） ----------
_MOCK_QA = {
    "差标": "本企业每日差标：北京/上海 800 元，深圳 600 元，其他城市 500 元；超标需升级审批。",
    "报销": "企业月结模式下无需个人报销，差旅费用由公司统一结算并开具发票。",
    "审批": "出差申请由部门经理审批；预算超差标时需升级审批（总监特批）。",
}


@app.route("/api/ai/assistant", methods=["POST"])
@require_token
def assistant():
    body = get_body() or {}
    query = body.get("query", "")
    if not query:
        return err(1001, "query 必填")
    for keyword, answer in _MOCK_QA.items():
        if keyword in query:
            return ok({"mode": "mock", "answer": answer})
    if DEEPSEEK_API_KEY:
        try:
            resp = requests.post(
                DEEPSEEK_BASE_URL.rstrip("/") + "/chat/completions",
                headers={"Authorization": "Bearer " + DEEPSEEK_API_KEY,
                         "Content-Type": "application/json"},
                json={"model": "deepseek-chat",
                      "messages": [
                          {"role": "system", "content": "你是企业差旅助手，回答差旅政策相关问题。"},
                          {"role": "user", "content": query},
                      ]},
                timeout=30,
            )
            resp.raise_for_status()
            answer = resp.json()["choices"][0]["message"]["content"]
            return ok({"mode": "llm", "answer": answer})
        except Exception:
            pass
    return ok({"mode": "mock", "answer": "请咨询差旅顾问获取帮助（可用关键词：差标/报销/审批）。"})


if __name__ == "__main__":
    port = int(os.environ.get("MOCK_PORT", "8001"))
    # debug 默认关闭：避免 Flask reloader 长驻时 master 持 socket 不应答。
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)
