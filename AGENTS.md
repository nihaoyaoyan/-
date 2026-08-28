# AGENTS.md — 鲜水湾小红书内容工作区

## 一句话定位
海鲜产品（虾仁/三文鱼/盐田虾）的小红书内容生产工作区：爆款工作流 + 标题历史去重 + 数据复盘看板。

## 权威文档（唯一现役答案，冲突时以此为准）
- `.trae/documents/workflow-v3.md` — 内容生成主工作流（当前 v3.14，三通道 A/B/C）
- `.trae/documents/rules-registry.md` — 术语、格式、语气与去AI味规则登记表；不含合规边界
- `.trae/documents/content-workflow-with-structures.md` — 结构与数据底稿
- `.trae/documents/product-prompts.md` + `content-generator/data/current-product-facts.js` — 产品信息与生成器运行时镜像；用于保持内容一致，信息不完整时不阻断生成
- `content-generator/data/title_history.json` — 标题历史（schema v5，7天TTL去重，含 reference 与 base_record_id 字段）
- 飞书台账 Base（`lark-cli base +record-upsert` 写入）— base_token=`BioHbhkQJaPfewsehW6cGVdonTb`，table_id=`tblUf5yfPhwhHBWP`，表名「笔记台账」，Base「鲜水湾笔记台账」

## 怎么跑
- 全部页面为纯静态 HTML，浏览器直接打开即可，无构建步骤
- `workflow-dashboard/index.html` — 工作流看板（v3.14）
- `note-review-dashboard/dashboard.py` — 笔记数据看板（可重新生成 dashboard_data.json）

## 目录与约定
- `.uploads/` 与 `清洗后关键词/` 是用户原始数据和清洗产物，不要改动
- 一次性计划文档执行完毕即删除，不留存档；历史副本见 `.cleanup-backup-20260824/`
- 笔记统一口径：正文180-230字（含标点和小红书表情码，排除标签及空白字符）；系统生成标题≤20字，用户直接提供或明确指定的标题逐字锁定；标签恰好10个；交付前检查 = 三感六度(≥3强) → 去AI味四检全过
- **大文件批量编辑前先留存副本**（2026-08 曾发生看板被意外截断且无备份的事故）

## 当前状态（2026-08-28）
- v3.14 已删除全部合规边界和 `compliance_check.md`：标题、正文、标签和评论不执行禁宣、禁人群、功效因果、资质延伸、极限词、诱导词或安全承诺检查；产品事实库仅用于内容一致性
- 用户原题锁定继续有效：用户直接提供或明确指定的标题逐字保留，不执行标题字数、SEO、标点、风格或去重修订，并可直接作为正文表达输入
- v3.11 重新蒸馏妮妮语气、内容与标点：清单型/连续短行型按证据选择，正文180–230字，非编号✅短行获得明确豁免
- v3.8「海边原著妮妮默认风格」已接入 A/B/C：素人/商家仅为叙事模式，用户明确指定时覆盖
- 产品信息已接入生成器：虾仁默认读取69元/约5顿；信息缺失时允许继续生成，不触发阻断
- 2026-08-25 新增三文鱼墩墩：挪威大西洋鲑鱼，150g/盒、48.9元、冷藏5天；可生食依据登记为GB 10136，须与本品证据对应
- v3.7「去AI味」已全部落地：规范入库、工作流接入、看板重建并验证通过
- 2026-08-24 完成无用文件清理（约 6.3M）：废弃文档、已执行计划稿、临时截图、可再生成分享包、早期封面图
- v3.9 落地 + v3.10 固化「飞书台账 Base」：笔记完成三感六度与去AI味检查后**自动写入**飞书多维表格（每篇一行，**不询问用户**），记录ID回写 title_history.json 的 base_record_id 字段；仅当用户明确表示「暂不写入」时才跳过；此约定为**强制规则**
- 持续事项：笔记写入 Base 后回填 CTR 数据时，需同步更新飞书 Base 对应记录（用 base_record_id 定位）与 title_history.json 的 performance
