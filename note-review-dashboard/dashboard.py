#!/usr/bin/env python3
"""小红书笔记效果复盘看板生成脚本。

数据来源为 data/ 下 5 份已审核 CSV：
- monthly_trend.csv  月度趋势（笔记数、曝光、阅读率、进店、加购）
- creators.csv       创作者全期汇总
- hooks.csv          标题钩子词效果（笔记数>=10）
- patterns.csv       标题句式胜率
- top_notes.csv      进店量 TOP20 爆款笔记

生成产物：index.html（内联 ECharts 与运行时）与 dashboard_data.json。
时间过滤仅作用于月度数据集（month 字段锚定每月 1 日）；
创作者/句式/钩子词/TOP 笔记为全期汇总，不受时间过滤影响。
"""

from __future__ import annotations

import csv
import html
import json
from datetime import date, datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
ECHARTS_JS = ROOT / "echarts.min.js"
DASHBOARD_RUNTIME_JS = ROOT / "dashboard_runtime.js"
DASHBOARD_HTML = ROOT / "index.html"
DASHBOARD_DATA = ROOT / "dashboard_data.json"

DASHBOARD_TITLE = "小红书笔记效果复盘看板"
DASHBOARD_SUBTITLE = "笔记规模、内容效率、创作者、句式与钩子词表现监测（2025-11 至 2026-08）"
TIMEZONE_LABEL = "Asia/Shanghai"
DEFAULT_RANGE = "ALL"


def fmt_num(value: float) -> str:
    return f"{value:,.0f}"


def read_csv_rows(name: str) -> list[dict]:
    with (DATA_DIR / name).open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_sources() -> dict[str, list[dict]]:
    return {
        "monthly": read_csv_rows("monthly_trend.csv"),
        "creators": read_csv_rows("creators.csv"),
        "hooks": read_csv_rows("hooks.csv"),
        "patterns": read_csv_rows("patterns.csv"),
        "top_notes": read_csv_rows("top_notes.csv"),
    }


def normalize_sources(sources: dict[str, list[dict]]) -> dict[str, list[dict]]:
    monthly = [
        {
            "date": row["月份"].strip() + "-01",
            "month": row["月份"].strip(),
            "notes": int(float(row["笔记数"])),
            "impressions": int(float(row["总曝光"])),
            "read_rate": float(row["阅读率"]),
            "visits": int(float(row["总进店"])),
            "visits_per_note": float(row["单篇进店"]),
            "carts": int(float(row["总加购"])),
        }
        for row in sources["monthly"]
    ]
    monthly.sort(key=lambda item: item["date"])

    creators = [
        {
            "creator": row["创作者"].strip(),
            "notes": int(float(row["笔记数"])),
            "read_rate": float(row["阅读率"]),
            "visits": int(float(row["总进店"])),
            "visits_per_note": float(row["单篇进店"]),
            "carts_per_note": float(row["单篇加购"]),
        }
        for row in sources["creators"]
    ]
    creators.sort(key=lambda item: item["visits_per_note"], reverse=True)

    hooks = [
        {
            "hook": row["钩子词"].strip(),
            "notes": int(float(row["笔记数"])),
            "read_rate": float(row["阅读率"]),
            "visits_per_note": float(row["单篇进店"]),
            "carts_per_note": float(row["单篇加购"]),
        }
        for row in sources["hooks"]
    ]
    hooks.sort(key=lambda item: item["visits_per_note"], reverse=True)

    patterns = [
        {
            "pattern": row["句式"].strip(),
            "notes": int(float(row["笔记数"])),
            "read_rate": float(row["阅读率"]),
            "visits_per_note": float(row["单篇进店"]),
            "carts_per_note": float(row["单篇加购"]),
        }
        for row in sources["patterns"]
    ]
    patterns.sort(key=lambda item: item["visits_per_note"], reverse=True)

    top_notes = [
        {
            "title": row["标题"].strip(),
            "creator": row["创作者"].strip(),
            "type": row["类型"].strip(),
            "impressions": int(float(row["曝光量"])),
            "read_rate": float(row["阅读率"]),
            "read_rate_label": f"{float(row['阅读率']):.2f}%",
            "visits": int(float(row["进店量"])),
            "carts": int(float(row["加购量"])),
        }
        for row in sources["top_notes"]
    ]
    top_notes.sort(key=lambda item: item["visits"], reverse=True)

    return {
        "monthly": monthly,
        "creators": creators,
        "hooks": hooks,
        "patterns": patterns,
        "topNotes": top_notes,
    }


def make_dashboard_payload(data: dict[str, list[dict]]) -> dict:
    monthly = data["monthly"]
    creators = data["creators"]
    total_notes = sum(item["notes"] for item in monthly)
    total_impressions = sum(item["impressions"] for item in monthly)
    total_visits = sum(item["visits"] for item in monthly)
    total_carts = sum(item["carts"] for item in monthly)
    overall_read_rate = (
        sum(item["impressions"] * item["read_rate"] for item in monthly) / total_impressions
        if total_impressions
        else 0.0
    )

    current_month = date.today().strftime("%Y-%m")
    incomplete = monthly[-1] if monthly and monthly[-1]["month"] == current_month else None
    full_months = [item for item in monthly if item is not incomplete]
    last_full, prev_full = full_months[-1], full_months[-2]

    def mom_pct(field: str) -> float:
        previous, latest = prev_full[field], last_full[field]
        return (latest - previous) / previous * 100 if previous else 0.0

    best_vpn = max(monthly, key=lambda item: item["visits_per_note"])

    source_snippets = {
        "monthlyScale": (
            "来源: data/monthly_trend.csv\n"
            "变换: x轴=月份, 柱状=笔记数(左轴), 折线=总曝光(右轴)\n"
            "过滤: 顶部时间范围作用于月份字段(锚定每月1日)"
        ),
        "monthlyEfficiency": (
            "来源: data/monthly_trend.csv\n"
            "变换: 阅读率(左轴%)与单篇进店(右轴)双指标月度趋势\n"
            "过滤: 顶部时间范围作用于月份字段(锚定每月1日)"
        ),
        "creatorCompare": (
            "来源: data/creators.csv\n"
            "变换: 按创作者汇总全期笔记数、阅读率、进店、加购\n"
            "说明: 全期汇总统计, 不受时间过滤影响"
        ),
        "patternWin": (
            "来源: data/patterns.csv\n"
            "变换: 按标题句式统计单篇进店(降序), 标签显示数值\n"
            "说明: 全期汇总统计, 不受时间过滤影响"
        ),
        "hookRank": (
            "来源: data/hooks.csv\n"
            "变换: 按标题钩子词统计单篇进店(横向条形, 仅笔记数>=10的词)\n"
            "说明: 全期汇总统计, 不受时间过滤影响"
        ),
        "topNotes": (
            "来源: data/top_notes.csv\n"
            "变换: 按进店量取 Top20, 展示曝光、阅读率、进店、加购\n"
            "说明: 全期汇总统计, 不受时间过滤影响"
        ),
    }

    return {
        "title": DASHBOARD_TITLE,
        "subtitle": DASHBOARD_SUBTITLE,
        "timezone": TIMEZONE_LABEL,
        "generatedAt": datetime.now().astimezone().isoformat(),
        "freshness": {
            "latestDataDate": monthly[-1]["month"] + ("（未满月）" if incomplete else ""),
            "latestCapturedAt": date.today().isoformat(),
            "source": "小红书笔记数据导出（data/*.csv）",
        },
        "availableDates": [item["date"] for item in monthly],
        "defaultRange": DEFAULT_RANGE,
        "kpis": [
            {
                "id": "kpi-notes",
                "label": "笔记总数",
                "value": fmt_num(total_notes),
                "delta": f"{monthly[-1]['month']} 新增 {monthly[-1]['notes']} 篇"
                + ("·未满月" if incomplete else ""),
                "detail": f"{monthly[0]['month']} 至 {monthly[-1]['month']} · {len(creators)} 个账号",
            },
            {
                "id": "kpi-impressions",
                "label": "总曝光",
                "value": fmt_num(total_impressions),
                "delta": f"{last_full['month']} 环比 {mom_pct('impressions'):+.1f}%",
                "detail": f"{last_full['month']} {fmt_num(last_full['impressions'])} vs {prev_full['month']} {fmt_num(prev_full['impressions'])}",
            },
            {
                "id": "kpi-read-rate",
                "label": "整体阅读率",
                "value": f"{overall_read_rate:.2f}%",
                "delta": f"{last_full['month']} {last_full['read_rate']:.2f}% vs {prev_full['month']} {prev_full['read_rate']:.2f}%",
                "detail": "曝光加权平均 = 总阅读 ÷ 总曝光",
            },
            {
                "id": "kpi-visits",
                "label": "总进店",
                "value": fmt_num(total_visits),
                "delta": f"{last_full['month']} 环比 {mom_pct('visits'):+.1f}%",
                "detail": f"{last_full['month']} {fmt_num(last_full['visits'])} vs {prev_full['month']} {fmt_num(prev_full['visits'])}",
            },
            {
                "id": "kpi-visits-per-note",
                "label": "单篇进店",
                "value": f"{total_visits / total_notes:.2f}",
                "delta": f"峰值 {best_vpn['month']} {best_vpn['visits_per_note']:.2f}",
                "detail": "总进店 ÷ 总笔记数",
            },
            {
                "id": "kpi-carts",
                "label": "总加购",
                "value": fmt_num(total_carts),
                "delta": f"{last_full['month']} 环比 {mom_pct('carts'):+.1f}%",
                "detail": f"{last_full['month']} {fmt_num(last_full['carts'])} vs {prev_full['month']} {fmt_num(prev_full['carts'])}",
            },
        ],
        "datasets": data,
        "sourceSnippets": source_snippets,
    }


def js_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def json_script(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render_kpi_block(block: dict) -> str:
    return f"""
    <section class="kpi-tile" id="{html.escape(block["id"])}">
      <p>{html.escape(block["label"])}</p>
      <strong>{html.escape(block["value"])}</strong>
      <span>{html.escape(block["delta"])}</span>
      <small>{html.escape(block["detail"])}</small>
    </section>
    """


def render_panel_actions(block: dict) -> str:
    edit = ""
    edit_command = ""
    if len(block.get("allowed_types", [])) > 1:
        options = "\n".join(
            f'<option value="{html.escape(kind)}"{" selected" if kind == block.get("initial_type") else ""}>{html.escape(kind)}</option>'
            for kind in block["allowed_types"]
        )
        edit_command = f"""<button onclick="toggleEdit('{html.escape(block["chart_id"])}')">Edit</button>"""
        edit = f"""
        <div class="edit-panel" id="edit-{html.escape(block["chart_id"])}">
          <label for="select-{html.escape(block["chart_id"])}">Type</label>
          <select id="select-{html.escape(block["chart_id"])}" onchange="setChartType('{html.escape(block["chart_id"])}', this.value)">
            {options}
          </select>
        </div>
        """
    return f"""
    <div class="chart-actions">
      {edit}
      <div class="toolbox">
        <button class="tool-button" aria-label="Panel actions" onclick="toggleMenu('{html.escape(block["chart_id"])}')"><span class="dot"></span><span class="dot"></span><span class="dot"></span></button>
        <div class="menu" id="menu-{html.escape(block["chart_id"])}">
          {edit_command}
          <button onclick="viewSource('{html.escape(block["source_key"])}')">View Data Source</button>
        </div>
      </div>
    </div>
    """


def infer_panel_span(block: dict) -> int:
    if block.get("span") is not None:
        span = int(block["span"])
        return span if span in (4, 6, 12) else 6
    if block["kind"] == "table":
        columns = block.get("columns", [])
        has_long_text = any(col.get("long_text") for col in columns)
        return 12 if len(columns) >= 6 or has_long_text else 6
    if block["kind"] == "chart":
        chart_type = str(block.get("initial_type") or "")
        dense_chart = chart_type in {"heatmap", "scatter"} or block.get("dense")
        many_categories = int(block.get("category_count") or 0) > 8
        return 12 if dense_chart or many_categories else 6
    if block["kind"] == "note":
        return 4 if block.get("compact") else 6
    return 6


def panel_span_attr(block: dict) -> str:
    span = infer_panel_span(block)
    return f'data-span="{span}"'


def render_chart_block(block: dict) -> str:
    height = int(block.get("chart_height") or 276)
    style = f' style="height:{height}px;min-height:{height}px"' if height != 276 else ""
    return f"""
    <section class="dashboard-panel chart-panel" {panel_span_attr(block)} id="{html.escape(block["id"])}">
      <header>
        <div>
          <h2>{html.escape(block["title"])}</h2>
          <p>{html.escape(block["subtitle"])}</p>
        </div>
        {render_panel_actions(block)}
      </header>
      <div class="chart" id="{html.escape(block["chart_id"])}"{style} role="img" aria-label="{html.escape(block["title"])}"></div>
      <footer>{html.escape(block["unit"])} | {html.escape(block["source_context"])}</footer>
    </section>
    """


def render_table_block(block: dict) -> str:
    columns = block["columns"]
    head = "".join(f"<th>{html.escape(col['label'])}</th>" for col in columns)
    return f"""
    <section class="dashboard-panel table-panel" {panel_span_attr(block)} id="{html.escape(block["id"])}">
      <header>
        <div>
          <h2>{html.escape(block["title"])}</h2>
          <p>{html.escape(block["subtitle"])}</p>
        </div>
        <div class="toolbox">
          <button class="tool-button" aria-label="Panel actions" onclick="toggleMenu('{html.escape(block["source_key"])}')"><span class="dot"></span><span class="dot"></span><span class="dot"></span></button>
          <div class="menu" id="menu-{html.escape(block["source_key"])}">
            <button onclick="viewSource('{html.escape(block["source_key"])}')">View Data Source</button>
          </div>
        </div>
      </header>
      <div class="table-scroll">
        <table id="{html.escape(block["table_id"])}">
          <thead><tr>{head}</tr></thead>
          <tbody></tbody>
        </table>
      </div>
      <footer>{html.escape(block["source_context"])}</footer>
    </section>
    """


def render_note_block(block: dict) -> str:
    return f"""
    <section class="dashboard-note" {panel_span_attr(block)} id="{html.escape(block["id"])}">
      <strong>{html.escape(block["title"])}</strong>
      <span>{html.escape(block["body"])}</span>
    </section>
    """


def build_dashboard_blocks(payload: dict) -> list[dict]:
    blocks = []
    blocks.extend({"kind": "kpi", **kpi} for kpi in payload["kpis"])
    blocks.extend(
        [
            {
                "kind": "chart",
                "id": "panel-monthly-scale",
                "chart_id": "monthlyScale",
                "source_key": "monthlyScale",
                "title": "月度内容规模",
                "subtitle": "笔记数与总曝光月度趋势（双轴）",
                "unit": "篇 / 次",
                "source_context": "来源: data/monthly_trend.csv",
                "allowed_types": ["bar", "line"],
                "initial_type": "bar",
            },
            {
                "kind": "chart",
                "id": "panel-monthly-efficiency",
                "chart_id": "monthlyEfficiency",
                "source_key": "monthlyEfficiency",
                "title": "月度内容效率",
                "subtitle": "阅读率与单篇进店月度趋势（双轴）",
                "unit": "% / 次每篇",
                "source_context": "来源: data/monthly_trend.csv",
                "allowed_types": ["line", "bar"],
                "initial_type": "line",
            },
            {
                "kind": "chart",
                "id": "panel-creator-compare",
                "chart_id": "creatorCompare",
                "source_key": "creatorCompare",
                "title": "创作者效率对比",
                "subtitle": "各账号单篇进店、单篇加购与阅读率（全期）",
                "unit": "次每篇 / %",
                "source_context": "来源: data/creators.csv",
                "allowed_types": ["bar", "line"],
                "initial_type": "bar",
            },
            {
                "kind": "chart",
                "id": "panel-pattern-win",
                "chart_id": "patternWin",
                "source_key": "patternWin",
                "title": "标题句式胜率",
                "subtitle": "各句式单篇进店（全期，降序）",
                "unit": "次每篇",
                "source_context": "来源: data/patterns.csv",
                "allowed_types": ["bar", "line"],
                "initial_type": "bar",
            },
            {
                "kind": "chart",
                "id": "panel-hook-rank",
                "chart_id": "hookRank",
                "source_key": "hookRank",
                "title": "钩子词进店榜",
                "subtitle": "标题钩子词单篇进店（笔记数≥10，全期）",
                "unit": "次每篇",
                "source_context": "来源: data/hooks.csv",
                "allowed_types": ["bar"],
                "initial_type": "bar",
                "category_count": 20,
                "chart_height": 430,
            },
            {
                "kind": "table",
                "id": "panel-top-notes",
                "table_id": "topNotesTable",
                "source_key": "topNotes",
                "title": "爆款笔记 TOP20",
                "subtitle": "按进店量排序（全期）",
                "source_context": "来源: data/top_notes.csv",
                "columns": [
                    {"field": "title", "label": "标题", "long_text": True},
                    {"field": "creator", "label": "创作者"},
                    {"field": "type", "label": "类型"},
                    {"field": "impressions", "label": "曝光", "numeric": True},
                    {"field": "read_rate_label", "label": "阅读率"},
                    {"field": "visits", "label": "进店", "numeric": True},
                    {"field": "carts", "label": "加购", "numeric": True},
                ],
            },
            {
                "kind": "note",
                "id": "definitions-note",
                "title": "数据口径与提示",
                "body": "阅读率=阅读/曝光；单篇进店=进店/笔记数。2026-08 为截至 14 日的不满月数据，环比按最近两个完整月（07 vs 06）计算。因缺少支付数据，转化以进店与加购近似。创作者、句式、钩子词、TOP 笔记为全期汇总，不受顶部时间筛选影响。",
            },
            {
                "kind": "note",
                "id": "findings-note",
                "title": "关键发现",
                "body": "视频笔记阅读率 33.16% vs 图文 6.98%（4.7 倍），是最大未开发杠杆；「以为结果体」单篇进店最高（7.37）；钩子词「整条」「三文鱼」「健身」进店效率领先；3 月起放量后单篇进店由 13.05 回落至 4 左右，量质失衡需关注。",
            },
        ]
    )
    return blocks


def render_dashboard_blocks(blocks: list[dict]) -> str:
    kpis = "\n".join(render_kpi_block(block) for block in blocks if block["kind"] == "kpi")
    panels = []
    for block in blocks:
        if block["kind"] == "chart":
            panels.append(render_chart_block(block))
        elif block["kind"] == "table":
            panels.append(render_table_block(block))
        elif block["kind"] == "note":
            panels.append(render_note_block(block))
    return f"""
    <section class="kpi-grid">{kpis}</section>
    <section class="panel-grid">{"".join(panels)}</section>
    """


ANALYSIS_LOGIC = """分析逻辑
- read_sources() 读取 data/ 下 5 份已审核 CSV：monthly_trend、creators、hooks、patterns、top_notes（均为 utf-8-sig 编码）。
- 指标口径：阅读率=阅读/曝光；单篇进店=进店/笔记数；单篇加购=加购/笔记数。
- 整体阅读率为曝光加权平均：Σ(月曝光×月阅读率)/总曝光。
- 环比基准为最近两个完整月（2026-07 vs 2026-06）；2026-08 为截至 14 日的不满月数据。
- 时间过滤仅作用于月度数据集（月份字段锚定每月 1 日）；创作者/句式/钩子词/TOP 笔记为全期汇总，不参与时间过滤。
- 因缺少支付数据，转化以进店访问量与商品加购量近似。
- 钩子词统计仅保留笔记数≥10 的词，避免小样本噪声。"""


CHART_RUNTIME_JS = r"""
function cssToken(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}
function chartTheme() {
  return {
    text: cssToken("--chart-text"),
    muted: cssToken("--chart-muted"),
    line: cssToken("--chart-line"),
    primary: cssToken("--chart-primary"),
    secondary: cssToken("--chart-secondary"),
    tertiary: cssToken("--chart-tertiary"),
    quaternary: cssToken("--chart-quaternary"),
    palette: [1, 2, 3, 4, 5, 6, 7].map(index => cssToken("--chart-" + index))
  };
}
const CJK_FONT = '"Noto Sans CJK SC", "WenQuanYi Micro Hei", -apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", Arial, sans-serif';
function axisStyle(extra) {
  const theme = chartTheme();
  const base = {
    axisLabel: { color: theme.muted, fontFamily: CJK_FONT },
    axisLine: { lineStyle: { color: theme.line } },
    axisTick: { lineStyle: { color: theme.line } },
    splitLine: { lineStyle: { color: theme.line } }
  };
  const merged = Object.assign({}, base, extra || {});
  merged.axisLabel = Object.assign({}, base.axisLabel, (extra || {}).axisLabel || {});
  return merged;
}
function legendStyle(data) {
  const theme = chartTheme();
  return { data, top: 0, textStyle: { color: theme.muted, fontFamily: CJK_FONT, fontSize: 12 } };
}
function chartBase(...colorKeys) {
  const theme = chartTheme();
  return {
    textStyle: { color: theme.text, fontFamily: CJK_FONT },
    color: colorKeys.map(key => theme[key] || key)
  };
}
const categoryColorKeys = {
  "鲜水湾": "primary",
  "菲菲上班吃什么": "secondary",
  "鲜水湾甄选": "tertiary",
  "婉婉上班吃什么": "quaternary",
  "小宅减脂餐": "quaternary",
  "以为结果体": "primary",
  "购买力反差体": "secondary",
  "疑问互动体": "tertiary",
  "商量推出体": "quaternary",
  "其他": "#8A94A3",
  "Other": "#8A94A3"
};
function categoricalColor(name, index) {
  const key = String(name || "").trim();
  const theme = chartTheme();
  const tokenOrColor = categoryColorKeys[key];
  return theme[tokenOrColor] || tokenOrColor || theme.palette[index % theme.palette.length];
}
const chartFactories = {
  monthlyScale: function (type, filteredRows) {
    const rows = filteredRows("monthly");
    return {
      ...chartBase("primary", "tertiary"),
      tooltip: { trigger: "axis" },
      legend: legendStyle(["笔记数", "总曝光"]),
      grid: { left: 46, right: 56, top: 36, bottom: 28 },
      xAxis: axisStyle({ type: "category", data: rows.map(row => row.month) }),
      yAxis: [
        axisStyle({ type: "value" }),
        axisStyle({ type: "value", splitLine: { show: false }, axisLabel: { formatter: value => Math.round(value / 1000) + "k" } })
      ],
      series: [
        { name: "笔记数", type: type === "line" ? "line" : "bar", smooth: true, barMaxWidth: 26, data: rows.map(row => row.notes) },
        { name: "总曝光", type: "line", smooth: true, yAxisIndex: 1, data: rows.map(row => row.impressions) }
      ]
    };
  },
  monthlyEfficiency: function (type, filteredRows) {
    const rows = filteredRows("monthly");
    const kind = type === "bar" ? "bar" : "line";
    return {
      ...chartBase("secondary", "quaternary"),
      tooltip: { trigger: "axis" },
      legend: legendStyle(["阅读率%", "单篇进店"]),
      grid: { left: 46, right: 46, top: 36, bottom: 28 },
      xAxis: axisStyle({ type: "category", data: rows.map(row => row.month) }),
      yAxis: [
        axisStyle({ type: "value", axisLabel: { formatter: value => value + "%" } }),
        axisStyle({ type: "value", splitLine: { show: false } })
      ],
      series: [
        { name: "阅读率%", type: kind, smooth: true, barMaxWidth: 22, data: rows.map(row => row.read_rate) },
        { name: "单篇进店", type: kind, smooth: true, barMaxWidth: 22, yAxisIndex: 1, data: rows.map(row => row.visits_per_note) }
      ]
    };
  },
  creatorCompare: function (type, filteredRows) {
    const rows = filteredRows("creators");
    const kind = type === "line" ? "line" : "bar";
    return {
      ...chartBase("primary", "secondary", "tertiary"),
      tooltip: { trigger: "axis" },
      legend: legendStyle(["单篇进店", "单篇加购", "阅读率%"]),
      grid: { left: 40, right: 46, top: 36, bottom: 42 },
      xAxis: axisStyle({ type: "category", data: rows.map(row => row.creator), axisLabel: { interval: 0, fontSize: 11 } }),
      yAxis: [
        axisStyle({ type: "value" }),
        axisStyle({ type: "value", splitLine: { show: false }, axisLabel: { formatter: value => value + "%" } })
      ],
      series: [
        { name: "单篇进店", type: kind, smooth: true, barMaxWidth: 20, data: rows.map(row => row.visits_per_note) },
        { name: "单篇加购", type: kind, smooth: true, barMaxWidth: 20, data: rows.map(row => row.carts_per_note) },
        { name: "阅读率%", type: "line", smooth: true, yAxisIndex: 1, data: rows.map(row => row.read_rate) }
      ]
    };
  },
  patternWin: function (type, filteredRows) {
    const rows = filteredRows("patterns");
    const theme = chartTheme();
    return {
      ...chartBase(),
      color: rows.map((row, index) => categoricalColor(row.pattern, index)),
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        formatter: function (params) {
          const point = params[0];
          const row = rows[point.dataIndex] || {};
          return point.name + "<br/>单篇进店: " + point.value + "<br/>阅读率: " + row.read_rate + "%<br/>笔记数: " + row.notes;
        }
      },
      grid: { left: 40, right: 18, top: 30, bottom: 42 },
      xAxis: axisStyle({ type: "category", data: rows.map(row => row.pattern), axisLabel: { interval: 0, fontSize: 11 } }),
      yAxis: axisStyle({ type: "value" }),
      series: [{
        name: "单篇进店",
        type: type === "line" ? "line" : "bar",
        smooth: true,
        barMaxWidth: 36,
        data: rows.map(row => row.visits_per_note),
        label: { show: true, position: "top", color: theme.muted, fontSize: 11, fontFamily: CJK_FONT }
      }]
    };
  },
  hookRank: function (type, filteredRows) {
    const rows = filteredRows("hooks").slice().sort((a, b) => a.visits_per_note - b.visits_per_note);
    const theme = chartTheme();
    const byName = new Map(rows.map(row => [row.hook, row]));
    return {
      ...chartBase("primary"),
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        formatter: function (params) {
          const point = params[0];
          const row = byName.get(point.name) || {};
          return point.name + "<br/>单篇进店: " + point.value + "<br/>阅读率: " + (row.read_rate == null ? "-" : row.read_rate + "%") + "<br/>笔记数: " + (row.notes == null ? "-" : row.notes);
        }
      },
      grid: { left: 64, right: 44, top: 12, bottom: 28 },
      xAxis: axisStyle({ type: "value" }),
      yAxis: axisStyle({ type: "category", data: rows.map(row => row.hook), axisLabel: { fontSize: 11 } }),
      series: [{
        name: "单篇进店",
        type: "bar",
        barMaxWidth: 14,
        data: rows.map(row => row.visits_per_note),
        label: { show: true, position: "right", color: theme.muted, fontSize: 10, fontFamily: CJK_FONT }
      }]
    };
  }
};
"""


def build_html(payload: dict) -> str:
    echarts = ECHARTS_JS.read_text(encoding="utf-8")
    runtime = DASHBOARD_RUNTIME_JS.read_text(encoding="utf-8")
    blocks = build_dashboard_blocks(payload)
    content = render_dashboard_blocks(blocks)
    initial_charts = [
        {"id": block["chart_id"], "type": block["initial_type"]}
        for block in blocks
        if block["kind"] == "chart"
    ]
    table_config = {
        "topNotesTable": {
            "dataset": "topNotes",
            "sortField": "visits",
            "sortDirection": "desc",
            "limit": 20,
            "columns": [
                {"field": "title"},
                {"field": "creator"},
                {"field": "type"},
                {"field": "impressions", "numeric": True},
                {"field": "read_rate_label"},
                {"field": "visits", "numeric": True},
                {"field": "carts", "numeric": True},
            ],
        }
    }
    source_map = payload["sourceSnippets"]

    css = """
    :root {
      color-scheme: light;
      --ink: #2f3437;
      --muted: #68707a;
      --faint: #8b95a3;
      --line: #e1e5ea;
      --line-strong: #cbd3dc;
      --panel: #FAFAFA;
      --page: #ffffff;
      --surface: #FAFAFA;
      --soft: #f2f3f5;
      --soft-blue: #f3f6fb;
      --control-bg: rgba(255, 255, 255, 0.94);
      --topbar-bg: rgba(255, 255, 255, 0.96);
      --menu-bg: #ffffff;
      --modal-bg: #ffffff;
      --modal-backdrop: rgba(55, 53, 47, 0.34);
      --table-head: #FAFAFA;
      --table-hover: #f1f2ff;
      --chart-bg: #FAFAFA;
      --chart-text: #2f3437;
      --chart-muted: #68707a;
      --chart-line: #e1e5ea;
      --chart-primary: #2F6BFF;
      --chart-secondary: #00BFA6;
      --chart-tertiary: #FF7A3D;
      --chart-quaternary: #F45BB3;
      --chart-1: #F45BB3;
      --chart-2: #2F6BFF;
      --chart-3: #00BFA6;
      --chart-4: #FF7A3D;
      --chart-5: #9BD82E;
      --chart-6: #7C3AED;
      --chart-7: #FFD23F;
      --brand: #6979F8;
      --brand-hover: #9EA9FF;
      --brand-end: #CDD2FD;
      --brand-text: #ffffff;
      --accent: #2F6BFF;
      --accent-2: #00BFA6;
      --warn: #b7791f;
    }
    html[data-theme="trae-dark"] {
      color-scheme: dark;
      --ink: #f5f9fe;
      --muted: #9599a6;
      --faint: #666b75;
      --line: #2a2d31;
      --line-strong: #3a3f45;
      --panel: #1a1b1d;
      --page: #0c0c0d;
      --surface: #222427;
      --soft: #2a2d31;
      --soft-blue: #202123;
      --control-bg: #202123;
      --topbar-bg: rgba(12, 12, 13, 0.92);
      --menu-bg: #202123;
      --modal-bg: #1a1b1d;
      --modal-backdrop: rgba(0, 0, 0, 0.58);
      --table-head: #222427;
      --table-hover: #202123;
      --chart-bg: #222427;
      --chart-text: #d1d3db;
      --chart-muted: #9599a6;
      --chart-line: #2a2d31;
      --chart-primary: #28d9ff;
      --chart-secondary: #32f08c;
      --chart-tertiary: #f6c85f;
      --chart-quaternary: #ff6b9a;
      --chart-1: #32f08c;
      --chart-2: #28d9ff;
      --chart-3: #a78bfa;
      --chart-4: #f6c85f;
      --chart-5: #ff6b9a;
      --chart-6: #6ea8ff;
      --chart-7: #d1d3db;
      --brand: #32f08c;
      --brand-hover: #0fdc78;
      --brand-end: #32f08c;
      --brand-text: #0c0c0d;
      --accent: #32f08c;
      --accent-2: #0fdc78;
    }
    * { box-sizing: border-box; }
    html { background: var(--page); }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", "Noto Sans CJK SC", "WenQuanYi Micro Hei", Arial, sans-serif;
      background: var(--page);
      color: var(--ink);
      font-size: 1rem;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
      text-rendering: optimizeLegibility;
    }
    .topbar {
      position: sticky;
      top: 0;
      z-index: 20;
      border-bottom: 1px solid var(--line);
      background: var(--topbar-bg);
      backdrop-filter: blur(12px);
    }
    .topbar-inner {
      max-width: 1320px;
      margin: 0 auto;
      padding: 14px 22px;
      display: grid;
      grid-template-columns: minmax(260px, 1fr) auto;
      gap: 18px;
      align-items: center;
    }
    h1, h2, p { margin: 0; }
    h1 { font-size: 22px; font-weight: 500; letter-spacing: 0; }
    .subtitle, .freshness, .range-label, .dashboard-panel p, footer, small {
      color: var(--muted);
      font-size: 13px;
      line-height: 1.45;
      font-weight: 400;
    }
    .controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: flex-end;
      gap: 10px;
    }
    .range-label { display: none; }
    .segmented {
      display: inline-flex;
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      background: var(--control-bg);
    }
    .segmented button, .menu button, .edit-panel button {
      border: 0;
      background: transparent;
      color: var(--ink);
      font: inherit;
      cursor: pointer;
    }
    .segmented button {
      min-width: 44px;
      height: 34px;
      padding: 0 10px;
      border-right: 1px solid var(--line);
      font-size: 13px;
      font-weight: 400;
    }
    .segmented button:last-child { border-right: 0; }
    .segmented button.active { background: var(--brand); color: var(--brand-text); font-weight: 500; }
    .theme-switch button.active { background: var(--brand); color: var(--brand-text); }
    .theme-switch button {
      width: 38px;
      min-width: 38px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 0;
    }
    .theme-switch svg {
      width: 16px;
      height: 16px;
      stroke-width: 2;
    }
    .date-fields { display: inline-flex; align-items: center; gap: 6px; }
    input[type="date"] {
      height: 34px;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 0 8px;
      background: var(--control-bg);
      color: var(--ink);
      font: inherit;
      font-size: 13px;
      font-weight: 400;
    }
    .dashboard-shell {
      max-width: 1320px;
      margin: 0 auto;
      padding: 18px 22px 44px;
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }
    .kpi-tile {
      min-height: 126px;
      padding: 15px;
      display: grid;
      align-content: space-between;
      gap: 8px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 12px;
    }
    .kpi-tile:first-child {
      background: linear-gradient(135deg, var(--brand) 0%, var(--brand-hover) 58%, var(--brand-end) 100%);
      border-color: var(--brand);
    }
    .kpi-tile p { color: var(--muted); font-size: 13px; font-weight: 500; }
    .kpi-tile strong { font-size: 28px; font-weight: 500; letter-spacing: 0; }
    .kpi-tile span { color: var(--ink); font-size: 15px; font-weight: 500; line-height: 1.35; }
    .kpi-tile small { font-size: 13px; font-weight: 400; }
    .kpi-tile:first-child p,
    .kpi-tile:first-child strong,
    .kpi-tile:first-child span,
    .kpi-tile:first-child small { color: var(--brand-text); }
    .panel-grid {
      display: grid;
      grid-template-columns: repeat(12, minmax(0, 1fr));
      gap: 20px 16px;
    }
    .dashboard-panel {
      min-height: 360px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      background: transparent;
      border: 0;
      border-radius: 0;
      padding: 0;
    }
    [data-span="4"] { grid-column: span 4; }
    [data-span="6"] { grid-column: span 6; }
    [data-span="12"] { grid-column: 1 / -1; }
    .dashboard-note {
      min-height: 180px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      border: 1px solid var(--line);
      border-radius: 16px;
      background: transparent;
    }
    .dashboard-panel header {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
      min-height: 42px;
    }
    .dashboard-panel h2 { font-size: 17px; font-weight: 500; letter-spacing: 0; }
    .chart {
      width: 100%;
      height: 276px;
      min-height: 276px;
      padding: 8px 0 6px;
      border: 1px solid var(--line);
      border-radius: 16px;
      background: var(--chart-bg);
    }
    .chart-actions {
      display: flex;
      align-items: center;
      justify-content: flex-end;
      gap: 8px;
      flex: 0 0 auto;
      position: relative;
      z-index: 12;
    }
    .toolbox { position: relative; flex: 0 0 auto; }
    .tool-button {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 3px;
      width: 34px;
      height: 30px;
      border: 1px solid var(--line-strong);
      border-radius: 999px;
      background: var(--control-bg);
      color: var(--muted);
      cursor: pointer;
      font-size: 0;
      line-height: 0;
      padding: 0;
      opacity: 0;
      transition: opacity 140ms ease, background-color 140ms ease;
    }
    .tool-button .dot {
      display: block;
      width: 3px;
      height: 3px;
      border-radius: 50%;
      background: currentColor;
    }
    .dashboard-panel:hover .tool-button,
    .dashboard-panel:focus-within .tool-button,
    .dashboard-note:hover .tool-button,
    .dashboard-note:focus-within .tool-button { opacity: 1; }
    .menu {
      display: none;
      position: absolute;
      right: 0;
      top: 34px;
      z-index: 40;
      width: 188px;
      padding: 6px;
      border: 1px solid var(--line-strong);
      border-radius: 8px;
      background: var(--menu-bg);
      box-shadow: 0 8px 18px rgba(32, 33, 36, 0.12);
    }
    .menu.open { display: block; }
    .edit-panel {
      display: none;
      align-items: center;
      gap: 6px;
      height: 28px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--control-bg);
      color: var(--muted);
      font-size: 13px;
    }
    .edit-panel.open { display: flex; }
    .edit-panel label {
      padding-left: 8px;
      white-space: nowrap;
    }
    .edit-panel select {
      height: 26px;
      border: 0;
      border-left: 1px solid var(--line);
      border-radius: 0 5px 5px 0;
      padding: 0 24px 0 7px;
      background: transparent;
      color: var(--ink);
      font: inherit;
      font-size: 13px;
      outline: none;
      cursor: pointer;
    }
    .menu button {
      display: block;
      width: 100%;
      border: 0;
      background: transparent;
      padding: 8px 10px;
      border-radius: 6px;
      text-align: left;
      cursor: pointer;
      color: var(--ink);
      font: inherit;
      font-size: 13px;
    }
    .menu button:hover, .menu button:focus-visible {
      background: var(--soft-blue);
      outline: none;
    }
    .table-scroll {
      overflow: auto;
      border: 1px solid var(--line);
      border-radius: 16px;
      background: var(--surface);
    }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th, td { padding: 10px; border-bottom: 1px solid var(--line); text-align: left; white-space: nowrap; }
    th { color: var(--muted); font-weight: 500; background: var(--table-head); }
    td.num { text-align: right; font-variant-numeric: tabular-nums; }
    tbody tr:last-child td { border-bottom: 0; }
    tbody tr:hover td { background: var(--table-hover); }
    .modal-backdrop {
      position: fixed;
      inset: 0;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 24px;
      background: var(--modal-backdrop);
      z-index: 50;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      width: min(860px, 100%);
      max-height: min(780px, 92vh);
      overflow: auto;
      border-radius: 16px;
      background: var(--modal-bg);
      border: 1px solid var(--line-strong);
      box-shadow: 0 18px 48px rgba(55, 53, 47, 0.18);
    }
    .modal-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      padding: 18px 20px 14px;
      border-bottom: 1px solid var(--line);
    }
    .modal-head h3 {
      margin: 0;
      font-size: 16px;
      line-height: 1.4;
      font-weight: 600;
    }
    .modal-subtitle {
      margin: 4px 0 0;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.45;
    }
    .modal-body { padding: 18px 20px 20px; }
    .source-section + .source-section { margin-top: 16px; }
    .source-section h4 {
      margin: 0 0 8px;
      color: var(--ink);
      font-size: 14px;
      line-height: 1.4;
      font-weight: 600;
    }
    .code-wrap { position: relative; }
    pre {
      margin: 0;
      padding: 14px;
      overflow: auto;
      border-radius: 8px;
      border: 1px solid var(--line);
      background: var(--soft);
      color: var(--ink);
      font-size: 12px;
      line-height: 1.5;
    }
    .close {
      width: 32px;
      height: 32px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border: 0;
      border-radius: 999px;
      background: transparent;
      color: var(--muted);
      cursor: pointer;
      padding: 0;
    }
    .close svg { width: 18px; height: 18px; stroke-width: 2.1; }
    .close:hover, .close:focus-visible { background: var(--soft); outline: none; }
    .copy-button {
      position: absolute;
      right: 8px;
      top: 8px;
      width: 28px;
      height: 28px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--control-bg);
      color: var(--muted);
      cursor: pointer;
    }
    .copy-button svg { width: 15px; height: 15px; stroke-width: 2; }
    .copy-button:hover, .copy-button:focus-visible {
      background: var(--soft);
      color: var(--ink);
      outline: none;
    }
    @media (max-width: 900px) {
      .topbar-inner { grid-template-columns: 1fr; }
      .controls { justify-content: flex-start; }
      .kpi-grid { grid-template-columns: 1fr; }
      .dashboard-panel, .dashboard-note, [data-span] { grid-column: 1 / -1; }
    }
    @media (max-width: 620px) {
      .topbar-inner, .dashboard-shell { padding-left: 14px; padding-right: 14px; }
      .segmented { width: 100%; }
      .segmented button { flex: 1; min-width: 0; }
      .date-fields { width: 100%; }
      input[type="date"] { min-width: 0; width: 100%; }
      .chart { height: 240px; min-height: 240px; }
    }
    """

    chart_js = (
        "const dashboardPayload = " + json_script(payload) + ";\n"
        + CHART_RUNTIME_JS + "\n"
        + "const sourceMap = " + json_script(source_map) + ";\n"
        + "setupDashboardRuntime({\n"
        + "  datasets: dashboardPayload.datasets,\n"
        + "  availableDates: dashboardPayload.availableDates,\n"
        + "  defaultRange: dashboardPayload.defaultRange,\n"
        + "  initialCharts: " + json_script(initial_charts) + ",\n"
        + "  chartFactories,\n"
        + "  sourceMap,\n"
        + "  tables: " + json_script(table_config) + ",\n"
        + "  fullScript: " + js_string(ANALYSIS_LOGIC) + ",\n"
        + '  modalSubtitlePrefix: "看板面板数据变换："\n'
        + "});\n"
    )

    return f"""<!-- Generated by Trae Work -->
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(payload["title"])}</title>
  <style>{css}</style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div>
        <h1>{html.escape(payload["title"])}</h1>
        <p class="subtitle">{html.escape(payload["subtitle"])}</p>
        <p class="freshness" id="dataFreshness">最新数据: {html.escape(payload["freshness"]["latestDataDate"])} | 生成于: {html.escape(payload["freshness"]["latestCapturedAt"])} | {html.escape(payload["timezone"])}</p>
      </div>
      <div class="controls" aria-label="Dashboard time controls">
        <span class="range-label" id="activeRangeLabel"></span>
        <div class="segmented" aria-label="Time preset">
          <button data-range-preset="7D">7D</button>
          <button data-range-preset="30D">30D</button>
          <button data-range-preset="MTD">MTD</button>
          <button data-range-preset="QTD">QTD</button>
          <button data-range-preset="YTD">YTD</button>
          <button data-range-preset="ALL">All</button>
        </div>
        <div class="date-fields">
          <input id="rangeStart" data-range-input type="date" aria-label="Start date">
          <input id="rangeEnd" data-range-input type="date" aria-label="End date">
        </div>
        <div class="segmented theme-switch" aria-label="Theme">
          <button data-theme-choice="light" type="button" aria-label="Light theme" title="Light">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true">
              <circle cx="12" cy="12" r="4"></circle>
              <path d="M12 2v2"></path>
              <path d="M12 20v2"></path>
              <path d="m4.93 4.93 1.41 1.41"></path>
              <path d="m17.66 17.66 1.41 1.41"></path>
              <path d="M2 12h2"></path>
              <path d="M20 12h2"></path>
              <path d="m6.34 17.66-1.41 1.41"></path>
              <path d="m19.07 4.93-1.41 1.41"></path>
            </svg>
          </button>
          <button data-theme-choice="trae-dark" type="button" aria-label="Dark theme" title="Dark">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true">
              <path d="M20.99 13.53A8.5 8.5 0 1 1 10.47 3.01 7 7 0 0 0 20.99 13.53Z"></path>
            </svg>
          </button>
        </div>
      </div>
    </div>
  </header>
  <main class="dashboard-shell">
    {content}
  </main>
  <div id="modalBackdrop" class="modal-backdrop" role="dialog" aria-modal="true">
    <section class="modal">
      <div class="modal-head">
        <div>
          <h3 id="modalTitle">Data Source</h3>
          <p class="modal-subtitle" id="modalSubtitle"></p>
        </div>
        <button class="close" aria-label="Close" onclick="closeModal()">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true">
            <path d="M18 6 6 18"></path>
            <path d="m6 6 12 12"></path>
          </svg>
        </button>
      </div>
      <div class="modal-body">
        <section class="source-section">
          <h4>Panel transform</h4>
          <div class="code-wrap">
            <button class="copy-button" aria-label="Copy panel transform" onclick="copyCode('modalSnippet', this)">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true">
                <rect x="9" y="9" width="11" height="11" rx="2"></rect>
                <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
              </svg>
            </button>
            <pre><code id="modalSnippet"></code></pre>
          </div>
        </section>
        <section class="source-section">
          <h4>Analysis logic</h4>
          <div class="code-wrap">
            <button class="copy-button" aria-label="Copy analysis logic" onclick="copyCode('modalCode', this)">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true">
                <rect x="9" y="9" width="11" height="11" rx="2"></rect>
                <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
              </svg>
            </button>
            <pre><code id="modalCode"></code></pre>
          </div>
        </section>
      </div>
    </section>
  </div>
  <script>{echarts}</script>
  <script>{runtime}</script>
  <script>{chart_js}</script>
</body>
</html>
"""


def main() -> None:
    data = normalize_sources(read_sources())
    payload = make_dashboard_payload(data)
    DASHBOARD_DATA.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    DASHBOARD_HTML.write_text(build_html(payload), encoding="utf-8")
    print(f"Wrote {DASHBOARD_HTML}")
    print(f"Wrote {DASHBOARD_DATA}")


if __name__ == "__main__":
    main()
