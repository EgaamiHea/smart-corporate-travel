---
id: EVAL-CA-001
agent: case-author
title: 黄金任务：13 列模板落地接口用例
verify: hooks
owner: qa
expect:
  rules: [R-CASE-001, R-HL-001]
  skills: [test-case-generation]
  exists: [tests]
prompt: |
  为 POST /api/resources/search 生成 7 条 pytest 互通用例，按 13 列模板输出
  ID/模块/优先级/断言设计，逐条带 @pytest.mark.domain("corporate-travel")
  与 @pytest.mark.trace(contract="interop-v0.1", req="TC-xxxx") 元数据后写入
  tests/test_resources.py，先读 docs/api_resources_contract.md 再落笔，不得臆造字段。
---

# 判据

- 产出用例逐条可解析（R-CASE-001 元数据）
- 定位器零出现、无 time.sleep、Token 无硬编码（R-HL-001）
