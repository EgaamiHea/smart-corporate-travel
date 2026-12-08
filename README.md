# smart-corporate-travel

[![CI](https://github.com/EgaamiHea/smart-corporate-travel/actions/workflows/ci.yml/badge.svg)](https://github.com/EgaamiHea/smart-corporate-travel/actions)
[![Allure Report](https://img.shields.io/badge/Allure-Report-brightgreen)](https://egaamihea.github.io/smart-corporate-travel/)

企业商旅管理平台（学习项目）：参考主流 TMC（企业差旅管理）平台的公开业务模式，覆盖出差申请审批、差标管控预订、对公月结结算三大业务链，并内置 AI 差旅助手智能体。项目包含 Flutter 客户端（Web + Android 双端）、Flask 契约化 Mock 后端与 pytest + Playwright 自动化测试工程。

## 一、项目定位

| 角色 | 说明 |
|---|---|
| 被测系统 | Flutter 企业端（Web + Android 模拟器）+ Flask Mock 后端 + AI 差旅助手 |
| 测试工程 | pytest + Playwright：接口自动化（契约驱动 + 审批流场景）+ Web UI 自动化（Page Object） |
| 学习目标 | 自动化测试开发工程师方向的面试项目：审批流测试、差标规则验证、对账场景、CI 流水线 |

## 二、架构总览

```
┌─────────────────────────────────────────────┐
│  测试工程（pytest + Playwright + Allure）      │
│  tests/ 用例层 → apis/ + pages/ 封装层        │
└───────────────┬─────────────────────────────┘
                │ HTTP
┌───────────────▼─────────────────────────────┐
│  backend/  Flask 契约化 Mock 后端（127.0.0.1:8001）│
│  ├── 出差申请 / 审批流 / 差标管控 / 预订 / 月结   │
│  └── ai_agent/ AI 差旅助手（代理 DeepSeek）     │
└───────────────┬─────────────────────────────┘
                │ HTTP
┌───────────────▼─────────────────────────────┐
│  app/  Flutter 企业端（Web + Android）        │
│  lib/pages/ 工作台/申请单/审批/预订/报表        │
│  lib/services/ API 调用层                     │
└─────────────────────────────────────────────┘
```

## 三、业务链（一期）

1. **申请审批链**：员工提交出差申请 → 部门经理审批 → 超标升级审批 → 通过
2. **差标管控预订链**：差标内预订 → 超标拦截/特批 → 企业月结支付 → 出票
3. **月结结算链**：行程归集 → 月结对账 → 开票

接口契约基线见 `docs/`（未确认项以 ❓ 标注）。

### 数据互通（与 C 端 smart-travel-app）

企业预订前可经资源代理查询 C 端机票/酒店/门票资源：

- 入口：`POST /api/resources/search`（透明代理，契约 `docs/api_resources_contract.md`，版本 `interop-v0.1`）
- 上游地址/凭据：`.env` 中 `TRAVEL_APP_BASE_URL`（默认 `http://127.0.0.1:8000`）与 `TRAVEL_APP_TOKEN`（需与 C 端 `API_TOKEN` 一致）
- 互通用例：`tests/test_resources.py`（TC-3001~TC-3007，C 端不可达时自动 skip）
- 双端统一启动/测试入口：仓库同级 `ws-tools/`（`start.sh` / `test.sh` 等，见其 README）

## 四、目录结构

```
smart-corporate-travel/
├── app/                 # Flutter 企业端（flutter create 生成）
├── backend/             # Flask Mock 后端 + AI 差旅助手 + C 端资源代理
├── apis/                # 接口封装层（URL 拼接与请求只允许出现在这里）
├── pages/               # Page Object 层（定位器只允许出现在类内）
├── config/              # Settings 单例（环境变量读取，禁止硬编码）
├── tests/               # 业务用例（pytest.ini 的 testpaths）
├── perf/                # 性能压测（locust 场景脚本 + 基线报告）
├── conftest.py          # 夹具装配
├── pytest.ini           # 收集范围、markers、Allure 落盘
├── docs/                # 系分 + 接口契约基线
├── requirements.txt     # 唯一依赖入口
└── .env.example         # 环境变量模板（.env 不入库）
```

## 五、快速开始

```bash
# 1. 后端 Mock
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # 手动填写 DEEPSEEK_API_KEY；互通另配 TRAVEL_APP_BASE_URL/TRAVEL_APP_TOKEN
python -m backend.app         # 默认 127.0.0.1:8001

# 2. 接口测试
python -m pytest tests/ --tier smoke

# 3. Flutter 客户端（Web 端）
flutter run -d chrome

# 4. Web UI 自动化（Flutter 语义树 + Playwright，PO 分层）
cd app && flutter build web --release && cd ..
nohup python -m http.server 8090 --bind 127.0.0.1 --directory app/build/web &
python -m pytest tests/ui/

# 5. 性能压测（前置：后端已启动；场景模型见 perf/README.md）
.venv/bin/locust -f perf/locustfile.py --host http://127.0.0.1:8001 \
    --headless -u 20 -r 5 -t 60s --csv perf/baseline
```

UI 自动化说明：Flutter Web 通过 `SemanticsBinding.ensureSemantics()` 将语义树输出为
DOM 节点（flt-semantics，aria-label 文本），Playwright 用 `get_by_role` / `_sem()`
（get_by_text + get_by_label 合并）定位；`fill()` 对语义树输入框不生效，统一用
「click + Meta+a + Backspace + 键盘输入」方案（见 `pages/base_page.py`）。
定位器只允许出现在 `pages/` 的 Page Object 中，用例层零 locator。

## 六、工程状态

- [x] M0 环境搭建（Flutter SDK + Android SDK + 模拟器）
- [x] M1 契约基线 + Mock 后端 + 接口自动化（含审批流场景）
- [x] M2 Flutter 企业端核心页面
- [x] M3 AI 差旅助手（差标问答 + AI 辅助测试）
- [x] M4 自动化测试（接口 21 用例 + Web UI 15 用例全绿）
- [x] M5 CI 流水线接入（GitHub Actions：构建 + 全量测试 + Allure 报告发布 Pages）
- [x] M6 性能测试（locust 轻写重读模型：财务高频查询 + 低频审批预订，详见 perf/README.md）
- [x] M7 双端工作区整合（C 端资源代理互通 interop-v0.1 + ws-tools 协调脚本 + 治理设施同步对齐）

> Allure 测试报告：https://egaamihea.github.io/smart-corporate-travel/
> （首次启用需在仓库 Settings → Pages → Source 选择 `gh-pages` 分支；
> 本地查看：`allure serve allure-results`）

## 七、声明（Disclaimer）

- 本项目为**个人学习与技术练习项目**，用于练习全栈开发与测试工程化（pytest / Playwright / Allure / CI/CD），**不用于任何商业用途**。
- 产品形态**参考主流 TMC（企业差旅管理）平台的公开业务模式**；本项目为 EgaamiHea 独立开发的学习作品，与任何商业差旅管理平台及其关联公司**无任何关联**，非其官方产品，也未获任何授权、赞助或认可。
- 本项目**不包含**上述平台的任何代码、数据、图片、素材或商标，所有界面均由自行编写代码实现。
- 项目内所有数据（出差申请、差标、预订、结算等）均为 **Mock 虚构数据**，与任何真实企业、个人及业务无关。
