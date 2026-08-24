# 工作区无用文件清理计划（2026-08-24）

## 摘要
删除工作区中已确认无用的 17 个文件 + 2 个目录（合计约 6.3MB），同步修订 `workflow-v3.md` 文件地图三处与 `AGENTS.md` 约定两处。删除前先建一次性备份目录（工作区无 git，这是唯一回滚手段）。

## 现状分析
- 截图所示列表即工作区顶层。经全量盘点与引用扫描：
  - `content-generator/index.html` 的提示词为**内嵌实现**，运行时不加载 prompts/ 下任何文件 → 删 `prompts/workflow.md` 安全
  - 三个看板/brief 页面无指向待删文件的外链
  - 全工作区对 `.screenshots`、`.trae-html-share-packages`、zip 均无代码引用
  - `盐田虾笔记文案.md` L26 提及封面图，但属交付存档记录，**不改写**
- 工作区无版本控制（git 不可用），必须先备份再删——与 AGENTS.md「批量编辑前先留存副本」约定一致

## 删除清单

### 前置：备份（必做，先于一切删除）
```
mkdir -p /workspace/.cleanup-backup-20260824/{废弃文档,计划稿,临时资产}
```
按下方分组将全部待删文件**复制**进对应子目录，并写入一行 README（清理日期 + 对应 workflow-v3 v3.7 文件地图）。同时将 `workflow-v3.md` 编辑前副本也存入备份目录。

### A 组：废弃文档（6 个）
1. `/workspace/content-generator-workflow.md`（根目录旧版快照，8K）
2. `/workspace/content-generator/prompts/workflow.md`（带废弃横幅，8K）
3. `/workspace/.trae/documents/workflow-optimization-directions.md`（v3.0 已落地）
4. `/workspace/.trae/documents/title-dedup-seo-optimization-plan.md`（v3.0 第8/9节已落地）
5. `/workspace/.trae/documents/搜索词整合计划.md`（已落地为 精准长尾词TOP100.xlsx）
6. `/workspace/.trae/documents/爆款笔记分析.md`（结论已吸收进结构库与规则登记表）

### B 组：已执行计划稿（5 个）
7-11. `/workspace/.trae/documents/` 下 `plan-san-gan-liu-du.md`、`plan-workflow-dashboard.md`、`plan-workflow-v3.5-remove-cover.md`、`plan-workflow-v3.6-channel-c.md`、`plan-workflow-v3.7-deai.md`

### C 组：临时与可再生资产（2 目录 + 1 文件）
12. `/workspace/.screenshots/` 整目录（9 张调试截图，3.1M）
13. `/workspace/.trae-html-share-packages/` 整目录（4 个 zip，1.1M，可由现行页面随时重新打包）
14. `/workspace/盐田虾封面图.png`（2.0M 早期生图；v3.5 起默认不出封面，已确认删除）

### 红线（一律不动）
6 个现行提示词（topic_title_generation / title_generation / content_generation / tag_generation / image_generation / compliance_check.md）、`title_history.json`、workflow-dashboard / note-review-dashboard / note-review-brief 三目录、`清洗后关键词/`、`.uploads/`（用户规则禁动）、`盐田虾笔记文案.md`、`整条三文鱼笔记-以为结果体.md`（仿写参考素材）、`AGENTS.md`、4 份权威文档（workflow-v3 / rules-registry / content-workflow-with-structures / product-prompts）、`.cleanup-backup-20260824/` 本身。

## 文档同步修订

### workflow-v3.md（三处 + 一处注记）
1. **L62 提示词表**：`workflow.md` 行改为 `| workflow.md | 已删除（2026-08-24） | 旧流程定义已由本文档整体取代，无需索引 |`
2. **L76 资产表**：`盐田虾封面图.png` 行改为 `| ~~盐田虾封面图.png~~ | 早期封面图，2026-08-24 清理（v3.5 起纯文案交付，不再生图） |`
3. **L79-87 废弃清单节**：整节替换为一句结论——所列文件已于 2026-08-24 清理删除，删除前副本见 `.cleanup-backup-20260824/`，历史结论均已吸收进本文档与 rules-registry.md
4. **L28 注记**：文件地图「索引重建日期」旁补注「2026-08-24 完成无用文件清理」；**不升版本号**（清理不改工作流逻辑），在第 13 节版本记录表 v3.7 行末尾追加清理记录即可

### AGENTS.md（两处）
1. 约定行 `- .trae/documents/plan-*.md 为一次性计划文档，执行完毕后仅作存档` 改为：`- 一次性计划文档执行完毕即删除，不留存档；历史副本见 .cleanup-backup-20260824/`
2. 「当前状态」追加：`- 2026-08-24 完成无用文件清理（约 6.3M）：废弃文档、已执行计划稿、临时截图、可再生成分享包、早期封面图`

## 已定决策
- **不升 workflow 版本号**：清理属文件管理，不改生成逻辑；仅注记
- **备份目录保留观察期**：`.cleanup-backup-20260824/` 留到下次大版本更新时再决定是否清掉
- **盐田虾笔记文案.md 不改**：L26 对封面图的提及是历史交付记录，非活引用
- **执行顺序 A → B → C**，每组删完即验证，通过再删下一组

## 验证步骤
1. **引用完整性扫描**：全局 grep 各待删文件名，命中点应仅剩 workflow-v3.md 新写的「已删除」标注行、备份目录内副本、盐田虾笔记文案.md L26（存档记录，允许）
2. **保留项清点**：`content-generator/prompts/` 恰剩 6 个 md；4 份权威文档 + title_history.json + 三看板目录 + 清洗后关键词/ + .uploads/ 逐项 ls 确认
3. **数据完好**：`python3 -m json.tool` 校验 title_history.json
4. **体积核对**：删除前后各记一次 `du -sh /workspace`，预期减少约 6.2-6.3M
5. **workflow-v3.md diff 核对**：编辑后与备份副本 diff，确认仅四处变更生效（防编辑事故复发）

## 回滚
任何文件误删或删后需要历史内容：从 `.cleanup-backup-20260824/` 对应子目录拷回即还原。
