# 出海合规比价（compliance-price-index）

中立、逐条标注来源与核对日期的出海合规服务报价与法规规则数据库。

- 站点：https://yushun667.github.io/compliance-price-index/
- 数据：`data/offers.json`（服务报价）、`data/tools.json`（合规软件与免费工具）、`data/rules.json`（法规与平台规则要点）
- 构建：`python3 build.py`，输出到 `docs/`，由 GitHub Pages 发布

## 数据口径

- **一手来源**：厂商官网价目表或官方页面。
- **二手来源**：第三方文章、竞品对比表或机构汇总，可能过时或口径不同。
- 每条记录都带 `source_url`、`source_type`、`verified_at`（本站核对日期）。
- 规则条目另带 `source_date`（来源页面日期）。

## 边界

本站只做信息整理：不提供代办服务，不构成法律、税务或合规建议，不承诺任何审批结果。涉及责任人、授权代表、税务代表、持牌申请人、认可实验室与认证机构的环节，境外企业无法自行完成。

## 更新方式

修改 `data/*.json` 后运行 `python3 build.py`，提交并推送即可发布。
