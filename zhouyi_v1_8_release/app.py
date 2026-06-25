import json
import random
from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from yarrow_core import (
    cast_hexagram,
    auto_split_provider,
    one_change,
    get_hexagram,
    LineRecord,
    line_value_to_info,
    line_shape,
    line_symbol_from_binary,
    result_to_jsonable,
)


st.set_page_config(
    page_title="蓍草法起卦模拟器",
    page_icon="☯",
    layout="wide",
)


# ============================================================
# 页面样式
# ============================================================

def inject_hexagram_css():
    st.markdown(
        """
        <style>
        :root {
            --zy-border: rgba(49, 51, 63, 0.14);
            --zy-soft: rgba(127, 86, 217, 0.08);
            --zy-soft-2: rgba(14, 165, 233, 0.08);
            --zy-warm: rgba(245, 158, 11, 0.10);
            --zy-danger: rgba(239, 68, 68, 0.08);
            --zy-text-muted: rgba(49, 51, 63, 0.70);
        }

        h2, h3 {
            letter-spacing: 0.2px;
        }

        h3 {
            margin-top: 1.25rem !important;
            padding: 0.55rem 0.8rem 0.55rem 0.95rem;
            border-left: 5px solid rgba(127, 86, 217, 0.85);
            border-radius: 10px;
            background: linear-gradient(90deg, rgba(127, 86, 217, 0.10), rgba(127, 86, 217, 0.02));
        }

        h4 {
            margin-top: 1.05rem !important;
            padding-bottom: 0.28rem;
            border-bottom: 1px solid rgba(49, 51, 63, 0.12);
            color: rgba(25, 32, 56, 0.96);
        }

        div[data-testid="stMetric"] {
            border: 1px solid var(--zy-border);
            border-radius: 14px;
            padding: 13px 14px;
            background: linear-gradient(180deg, rgba(255,255,255,0.86), rgba(250,250,250,0.58));
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        }

        div[data-testid="stTabs"] button {
            font-size: 16px;
            font-weight: 650;
        }

        div[data-testid="stExpander"] {
            border: 1px solid var(--zy-border);
            border-radius: 12px;
            background: rgba(255,255,255,0.62);
        }

        .section-gap {
            height: 10px;
            border-top: 1px solid rgba(49, 51, 63, 0.10);
            margin: 18px 0 10px 0;
        }

        .panel-title {
            display: flex;
            align-items: center;
            gap: 10px;
            margin: 4px 0 14px 0;
            padding: 12px 14px;
            border-radius: 14px;
            border: 1px solid var(--zy-border);
            background: linear-gradient(90deg, rgba(14,165,233,0.10), rgba(127,86,217,0.08));
        }

        .panel-tag {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-width: 52px;
            padding: 4px 9px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: 700;
            color: rgb(76, 29, 149);
            background: rgba(127, 86, 217, 0.12);
        }

        .panel-main {
            font-size: 18px;
            font-weight: 800;
            color: rgb(17, 24, 39);
        }

        .panel-meta {
            margin-left: auto;
            font-size: 13px;
            color: var(--zy-text-muted);
        }

        .explain-block {
            margin: 10px 0 12px 0;
            padding: 13px 15px;
            border-radius: 14px;
            border: 1px solid var(--zy-border);
            background: rgba(255,255,255,0.72);
            box-shadow: 0 3px 12px rgba(15, 23, 42, 0.035);
        }

        .explain-block.primary { background: linear-gradient(90deg, rgba(14,165,233,0.10), rgba(255,255,255,0.70)); }
        .explain-block.meaning { background: linear-gradient(90deg, rgba(127,86,217,0.10), rgba(255,255,255,0.70)); }
        .explain-block.risk { background: linear-gradient(90deg, rgba(239,68,68,0.08), rgba(255,255,255,0.70)); }
        .explain-block.advice { background: linear-gradient(90deg, rgba(34,197,94,0.09), rgba(255,255,255,0.70)); }
        .explain-block.quote { background: linear-gradient(90deg, rgba(245,158,11,0.12), rgba(255,255,255,0.70)); }

        .block-label {
            font-size: 13px;
            font-weight: 800;
            letter-spacing: 0.4px;
            color: rgba(17, 24, 39, 0.72);
            margin-bottom: 6px;
        }

        .block-body {
            font-size: 16px;
            line-height: 1.85;
            color: rgba(17, 24, 39, 0.92);
        }

        .final-summary-box {
            padding: 12px 14px;
            border-radius: 14px;
            border: 1px solid rgba(127,86,217,0.22);
            background: linear-gradient(90deg, rgba(127,86,217,0.09), rgba(14,165,233,0.06));
            margin-bottom: 12px;
            font-size: 15px;
        }

        .hexagram-wrap {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 18px;
            margin-top: 8px;
            margin-bottom: 18px;
        }

        .hex-card {
            border: 1px solid rgba(49, 51, 63, 0.18);
            border-radius: 14px;
            padding: 18px 20px;
            background: rgba(250, 250, 250, 0.65);
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        }

        .hex-title {
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .hex-subtitle {
            font-size: 14px;
            opacity: 0.78;
            margin-bottom: 18px;
            line-height: 1.7;
        }

        .yao-row {
            display: grid;
            grid-template-columns: 56px 150px 36px;
            align-items: center;
            margin: 12px 0;
            font-family: "Microsoft YaHei", "SimHei", sans-serif;
        }

        .yao-pos {
            font-size: 14px;
            opacity: 0.75;
        }

        .yao-shape {
            width: 140px;
            height: 12px;
            display: flex;
            align-items: center;
        }

        .yang-line {
            width: 140px;
            height: 10px;
            background: currentColor;
            border-radius: 2px;
        }

        .yin-line {
            width: 140px;
            height: 10px;
            display: flex;
            justify-content: space-between;
        }

        .yin-part {
            width: 56px;
            height: 10px;
            background: currentColor;
            border-radius: 2px;
        }

        .moving-marker {
            font-size: 18px;
            font-weight: 700;
            text-align: center;
        }

        .hex-note {
            font-size: 13px;
            opacity: 0.75;
            margin-top: 10px;
        }


        .page-nav {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin: 14px 0 18px 0;
            padding: 10px 12px;
            border: 1px solid var(--zy-border);
            border-radius: 16px;
            background: linear-gradient(90deg, rgba(255,255,255,0.80), rgba(127,86,217,0.06));
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.035);
        }

        .page-nav a {
            text-decoration: none !important;
            color: rgba(17, 24, 39, 0.88) !important;
            font-size: 14px;
            font-weight: 750;
            padding: 7px 11px;
            border-radius: 999px;
            background: rgba(255,255,255,0.78);
            border: 1px solid rgba(49, 51, 63, 0.11);
        }

        .page-nav a:hover {
            background: rgba(127,86,217,0.12);
            border-color: rgba(127,86,217,0.26);
        }

        .nav-anchor {
            scroll-margin-top: 90px;
            height: 1px;
        }

        .subtle-divider {
            height: 1px;
            margin: 18px 0;
            background: linear-gradient(90deg, rgba(127,86,217,0.28), rgba(14,165,233,0.16), rgba(255,255,255,0));
        }

        @media (max-width: 800px) {
            .hexagram-wrap {
                grid-template-columns: 1fr;
            }
            .panel-title {
                display: block;
            }
            .panel-meta {
                display: block;
                margin-top: 6px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

inject_hexagram_css()


# ============================================================
# 通用工具函数
# ============================================================

def get_gua_data_path():
    """
    获取当前 app.py 同目录下的 gua_data.json 路径。
    """
    return Path(__file__).with_name("gua_data.json")


@st.cache_data
def load_gua_data_cached(path_str, file_mtime):
    """
    读取卦辞、爻辞数据库。

    file_mtime 作为缓存参数：
    只要 gua_data.json 被修改，缓存就会自动失效并重新读取。
    """
    path = Path(path_str)

    if not path.exists():
        return {}

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_gua_data():
    """
    读取当前文件同目录下的 gua_data.json。
    """
    path = get_gua_data_path()

    if not path.exists():
        return {}

    return load_gua_data_cached(str(path), path.stat().st_mtime)

def gua_data_progress():
    data = load_gua_data()
    total = 64
    collected = len(data)
    return collected, total



def get_gua_entry(hexagram_number):
    data = load_gua_data()
    return data.get(str(hexagram_number))


def get_gua_explain_path():
    """
    获取当前 app.py 同目录下的 gua_explain.json 路径。
    """
    return Path(__file__).with_name("gua_explain.json")


@st.cache_data
def load_gua_explain_cached(path_str, file_mtime):
    """
    读取 64 卦白话解释数据库。

    file_mtime 作为缓存参数：
    只要 gua_explain.json 被修改，缓存就会自动失效并重新读取。
    """
    path = Path(path_str)

    if not path.exists():
        return {}

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_gua_explain():
    """
    读取当前文件同目录下的 gua_explain.json。
    """
    path = get_gua_explain_path()

    if not path.exists():
        return {}

    return load_gua_explain_cached(str(path), path.stat().st_mtime)


def gua_explain_progress():
    data = load_gua_explain()
    total = 64
    collected = len(data)
    return collected, total


def get_gua_explain_entry(hexagram_number):
    data = load_gua_explain()
    return data.get(str(hexagram_number))


def get_gua_ci_explain_path():
    """
    获取当前 app.py 同目录下的 gua_ci_explain.json 路径。
    """
    return Path(__file__).with_name("gua_ci_explain.json")


@st.cache_data
def load_gua_ci_explain_cached(path_str, file_mtime):
    """
    读取 64 卦卦辞白话解释数据库。

    file_mtime 作为缓存参数：
    只要 gua_ci_explain.json 被修改，缓存就会自动失效并重新读取。
    """
    path = Path(path_str)

    if not path.exists():
        return {}

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_gua_ci_explain():
    """
    读取当前文件同目录下的 gua_ci_explain.json。
    """
    path = get_gua_ci_explain_path()

    if not path.exists():
        return {}

    return load_gua_ci_explain_cached(str(path), path.stat().st_mtime)


def gua_ci_explain_progress():
    data = load_gua_ci_explain()
    total = 64
    collected = len(data)
    return collected, total


def get_gua_ci_explain_entry(hexagram_number):
    data = load_gua_ci_explain()
    return data.get(str(hexagram_number))


def get_yao_explain_path():
    """
    获取当前 app.py 同目录下的 yao_explain.json 路径。
    """
    return Path(__file__).with_name("yao_explain.json")


@st.cache_data
def load_yao_explain_cached(path_str, file_mtime):
    """
    读取 384 爻白话解释数据库。

    file_mtime 作为缓存参数：
    只要 yao_explain.json 被修改，缓存就会自动失效并重新读取。
    """
    path = Path(path_str)

    if not path.exists():
        return {}

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_yao_explain():
    """
    读取当前文件同目录下的 yao_explain.json。
    """
    path = get_yao_explain_path()

    if not path.exists():
        return {}

    return load_yao_explain_cached(str(path), path.stat().st_mtime)


def yao_explain_progress():
    data = load_yao_explain()
    total_hexagrams = 64
    total_yao = 384
    collected_hexagrams = len(data)
    collected_yao = 0

    for item in data.values():
        yao_block = item.get("yao", {})
        if isinstance(yao_block, dict):
            collected_yao += len(yao_block)

    return collected_hexagrams, total_hexagrams, collected_yao, total_yao


def get_yao_explain_entry(hexagram_number, position):
    data = load_yao_explain()
    item = data.get(str(hexagram_number), {})
    yao_block = item.get("yao", {})
    return yao_block.get(str(position))


def html_text(value):
    """
    转义并保留换行，供 HTML 卡片安全显示。
    """
    return escape(str(value or "")).replace("\n", "<br>")


def render_panel_title(tag, title, meta=""):
    meta_html = f'<span class="panel-meta">{html_text(meta)}</span>' if meta else ""
    st.markdown(
        '<div class="panel-title">'
        f'<span class="panel-tag">{html_text(tag)}</span>'
        f'<span class="panel-main">{html_text(title)}</span>'
        f'{meta_html}'
        '</div>',
        unsafe_allow_html=True,
    )


def render_explain_block(label, text, kind="primary"):
    if text is None or str(text).strip() == "":
        return
    st.markdown(
        f'<div class="explain-block {kind}">'
        f'<div class="block-label">{html_text(label)}</div>'
        f'<div class="block-body">{html_text(text)}</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_section_gap():
    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)


def render_anchor(anchor_id):
    st.markdown(f'<div id="{anchor_id}" class="nav-anchor"></div>', unsafe_allow_html=True)


def show_page_nav():
    st.markdown(
        '''
        <div class="page-nav">
            <a href="#result-overview">起卦结果</a>
            <a href="#hexagram-view">最终卦象</a>
            <a href="#gua-text">卦辞爻辞</a>
            <a href="#reading-guide">读卦结构</a>
            <a href="#yao-position">爻位解释</a>
            <a href="#final-reading">综合解释</a>
            <a href="#change-process">十八变过程</a>
            <a href="#export-history">导出与历史</a>
        </div>
        ''',
        unsafe_allow_html=True,
    )


def show_gua_text(result):
    """
    集中显示本卦、动爻、变卦的原文与解释。
    """
    st.subheader("卦辞与爻辞")

    original = result["original_hexagram"]
    changed = result["changed_hexagram"]
    moving_positions = sorted(result["moving_positions"])

    original_entry = get_gua_entry(original["number"])
    changed_entry = get_gua_entry(changed["number"])
    original_ci_exp = get_gua_ci_explain_entry(original["number"])
    changed_ci_exp = get_gua_ci_explain_entry(changed["number"])
    original_exp = get_gua_explain_entry(original["number"])
    changed_exp = get_gua_explain_entry(changed["number"])

    tab1, tab2, tab3 = st.tabs(["本卦卦辞", "动爻爻辞", "变卦卦辞"])

    with tab1:
        render_panel_title(
            "本卦",
            f"第 {original['number']} 卦：{original['name']}",
            f"上卦 {original['upper']['name']}｜下卦 {original['lower']['name']}",
        )

        if original_entry:
            render_explain_block("卦辞原文", original_entry.get("gua_ci", "暂无卦辞。"), "quote")
        else:
            st.info(f"第 {original['number']} 卦「{original['name']}」暂未收录卦辞。")

        if original_ci_exp:
            render_explain_block("白话解释", original_ci_exp.get("plain", ""), "primary")
            render_explain_block("解释重点", original_ci_exp.get("core", ""), "meaning")
            render_explain_block("主要风险", original_ci_exp.get("risk", ""), "risk")
            render_explain_block("行动建议", original_ci_exp.get("advice", ""), "advice")
        else:
            st.info("本卦卦辞白话解释暂未收录。")

        if original_exp:
            with st.expander("本卦整体卦义", expanded=False):
                render_explain_block("关键词", format_keywords(original_exp), "meaning")
                render_explain_block("总体含义", original_exp.get("summary", ""), "primary")
                render_explain_block("当前处境", original_exp.get("situation", ""), "meaning")
                render_explain_block("整体建议", original_exp.get("advice", ""), "advice")

    with tab2:
        if not moving_positions:
            st.info("本次无动爻，重点回到本卦卦辞。")
        elif original_entry:
            yao_ci = original_entry.get("yao_ci", {})

            for pos in moving_positions:
                item = get_yao_explain_entry(original["number"], pos)
                title = item.get("title", f"第{pos}爻") if item else f"第{pos}爻"

                with st.expander(f"第{pos}爻｜{title}", expanded=True):
                    text = yao_ci.get(str(pos))
                    if text:
                        render_explain_block("爻辞原文", text, "quote")
                    else:
                        st.info(f"第{pos}爻爻辞暂未收录。")

                    pos_guide = YAO_POSITION_GUIDE.get(pos, {})
                    if pos_guide:
                        render_explain_block("爻位提示", pos_guide.get("meaning", ""), "meaning")

                    if item:
                        render_explain_block("白话解释", item.get("plain", ""), "primary")
                        render_explain_block("现实含义", item.get("meaning", ""), "meaning")
                        render_explain_block("风险点", item.get("risk", ""), "risk")
                        render_explain_block("行动建议", item.get("advice", ""), "advice")
                    else:
                        st.info("本爻白话解释暂未收录。")

            if len(moving_positions) == 6 and original_entry.get("yong"):
                render_explain_block("特殊用辞", original_entry["yong"], "quote")
        else:
            st.info(f"第 {original['number']} 卦「{original['name']}」暂未收录爻辞。")

    with tab3:
        if not moving_positions:
            st.info("无动爻，所以没有独立变卦；趋势判断仍以本卦为主。")
        else:
            render_panel_title(
                "变卦",
                f"第 {changed['number']} 卦：{changed['name']}",
                f"上卦 {changed['upper']['name']}｜下卦 {changed['lower']['name']}",
            )

            if changed_entry:
                render_explain_block("卦辞原文", changed_entry.get("gua_ci", "暂无卦辞。"), "quote")
            else:
                st.info(f"第 {changed['number']} 卦「{changed['name']}」暂未收录卦辞。")

            if changed_ci_exp:
                render_explain_block("白话解释", changed_ci_exp.get("plain", ""), "primary")
                render_explain_block("解释重点", changed_ci_exp.get("core", ""), "meaning")
                render_explain_block("主要风险", changed_ci_exp.get("risk", ""), "risk")
                render_explain_block("行动建议", changed_ci_exp.get("advice", ""), "advice")
            else:
                st.info("变卦卦辞白话解释暂未收录。")

            if changed_exp:
                with st.expander("变卦整体卦义", expanded=False):
                    render_explain_block("关键词", format_keywords(changed_exp), "meaning")
                    render_explain_block("趋势含义", changed_exp.get("summary", ""), "primary")
                    render_explain_block("后续处境", changed_exp.get("situation", ""), "meaning")
                    render_explain_block("整体建议", changed_exp.get("advice", ""), "advice")



def format_gua_ci_explain_block(title, hexagram, entry):
    """
    生成单个卦的卦辞解释 Markdown 块。
    """
    lines = []
    lines.append(f"### {title}｜第 {hexagram['number']} 卦：{hexagram['name']}")
    lines.append("")

    if not entry:
        lines.append("卦辞白话解释暂未收录。")
        lines.append("")
        return "\n".join(lines)

    lines.append(f"**卦辞原文**：{entry.get('gua_ci', '')}")
    lines.append("")
    lines.append(f"**白话解释**：{entry.get('plain', '')}")
    lines.append("")
    lines.append(f"**解释重点**：{entry.get('core', '')}")
    lines.append("")
    lines.append(f"**主要风险**：{entry.get('risk', '')}")
    lines.append("")
    lines.append(f"**行动建议**：{entry.get('advice', '')}")
    lines.append("")
    return "\n".join(lines)


def build_gua_ci_explain_markdown(result):
    """
    生成本卦/变卦的卦辞白话解释 Markdown。
    """
    original = result["original_hexagram"]
    changed = result["changed_hexagram"]
    moving_positions = result["moving_positions"]

    original_entry = get_gua_ci_explain_entry(original["number"])
    changed_entry = get_gua_ci_explain_entry(changed["number"])

    lines = []
    lines.append(format_gua_ci_explain_block("本卦卦辞解释", original, original_entry))

    if moving_positions:
        lines.append(format_gua_ci_explain_block("变卦卦辞解释", changed, changed_entry))
    else:
        lines.append("### 变卦卦辞解释")
        lines.append("")
        lines.append("本次无动爻，没有独立变卦；趋势判断仍以本卦卦辞解释为主。")
        lines.append("")

    return "\n".join(lines)


def show_gua_ci_explain(result):
    """
    页面显示本卦/变卦的卦辞白话解释。
    """
    st.subheader("卦辞白话解释")
    st.caption("基于 gua_ci_explain.json。这里解释的是本卦与变卦的卦辞，不替代动爻解释。")

    original = result["original_hexagram"]
    changed = result["changed_hexagram"]
    moving_positions = result["moving_positions"]

    original_entry = get_gua_ci_explain_entry(original["number"])
    changed_entry = get_gua_ci_explain_entry(changed["number"])

    tab1, tab2 = st.tabs(["本卦卦辞解释", "变卦卦辞解释"])

    with tab1:
        if original_entry:
            st.markdown(f"**第 {original['number']} 卦：{original['name']}**")
            st.markdown(f"**卦辞原文**：{original_entry.get('gua_ci', '')}")
            st.markdown(f"**白话解释**：{original_entry.get('plain', '')}")
            st.markdown(f"**解释重点**：{original_entry.get('core', '')}")
            st.markdown(f"**主要风险**：{original_entry.get('risk', '')}")
            st.markdown(f"**行动建议**：{original_entry.get('advice', '')}")
        else:
            st.warning(f"第 {original['number']} 卦「{original['name']}」卦辞白话解释暂未收录。")

    with tab2:
        if not moving_positions:
            st.info("本次无动爻，没有独立变卦；趋势判断仍以本卦卦辞解释为主。")
        elif changed_entry:
            st.markdown(f"**第 {changed['number']} 卦：{changed['name']}**")
            st.markdown(f"**卦辞原文**：{changed_entry.get('gua_ci', '')}")
            st.markdown(f"**白话解释**：{changed_entry.get('plain', '')}")
            st.markdown(f"**解释重点**：{changed_entry.get('core', '')}")
            st.markdown(f"**主要风险**：{changed_entry.get('risk', '')}")
            st.markdown(f"**行动建议**：{changed_entry.get('advice', '')}")
        else:
            st.warning(f"第 {changed['number']} 卦「{changed['name']}」卦辞白话解释暂未收录。")

    with st.expander("查看/复制卦辞白话解释 Markdown", expanded=False):
        md = build_gua_ci_explain_markdown(result)
        st.code(md, language="markdown")
        st.download_button(
            label="下载卦辞白话解释 Markdown",
            data=md,
            file_name="gua_ci_explain.md",
            mime="text/markdown",
        )


def build_yao_explain_markdown(result):
    """
    生成本次动爻的白话解释 Markdown。
    """
    original = result["original_hexagram"]
    moving_positions = sorted(result["moving_positions"])

    lines = []

    if not moving_positions:
        lines.append("本次无动爻，因此没有需要重点读取的动爻白话解释。")
        lines.append("无动爻时，重点回到本卦卦辞和本卦整体结构。")
        return "\n".join(lines)

    for pos in moving_positions:
        item = get_yao_explain_entry(original["number"], pos)
        if not item:
            lines.append(f"### 第{pos}爻")
            lines.append("")
            lines.append("本爻白话解释暂未收录。")
            lines.append("")
            continue

        lines.append(f"### 第{pos}爻｜{item.get('title', '')}")
        lines.append("")
        lines.append(f"**原文**：{item.get('text', '')}")
        lines.append("")
        lines.append(f"**白话**：{item.get('plain', '')}")
        lines.append("")
        lines.append(f"**现实含义**：{item.get('meaning', '')}")
        lines.append("")
        lines.append(f"**风险点**：{item.get('risk', '')}")
        lines.append("")
        lines.append(f"**行动建议**：{item.get('advice', '')}")
        lines.append("")

    return "\n".join(lines)


def show_yao_explain(result):
    """
    页面显示本次动爻的 384 爻白话解释。
    """
    st.subheader("动爻白话解释")
    st.caption("基于 yao_explain.json。这里解释的是本次发动的爻，不平均解释六条爻。")

    moving_positions = sorted(result["moving_positions"])
    original = result["original_hexagram"]

    if not moving_positions:
        st.info("本次无动爻，因此没有需要重点读取的动爻白话解释。")
        return

    for pos in moving_positions:
        item = get_yao_explain_entry(original["number"], pos)

        if not item:
            st.warning(f"第 {original['number']} 卦第{pos}爻白话解释暂未收录。")
            continue

        with st.expander(f"第{pos}爻｜{item.get('title', '')}", expanded=True):
            st.markdown(f"**原文**：{item.get('text', '')}")
            st.markdown(f"**白话**：{item.get('plain', '')}")
            st.markdown(f"**现实含义**：{item.get('meaning', '')}")
            st.markdown(f"**风险点**：{item.get('risk', '')}")
            st.markdown(f"**行动建议**：{item.get('advice', '')}")

    with st.expander("查看/复制动爻白话解释 Markdown", expanded=False):
        md = build_yao_explain_markdown(result)
        st.code(md, language="markdown")
        st.download_button(
            label="下载动爻白话解释 Markdown",
            data=md,
            file_name="yao_explain.md",
            mime="text/markdown",
        )


def build_reading_guide(result):
    """
    生成结构化读卦提示。
    这个函数只提示读卦顺序和权重，不自动判断吉凶。
    """
    original = result["original_hexagram"]
    changed = result["changed_hexagram"]
    moving_positions = sorted(result["moving_positions"])
    count = len(moving_positions)

    guide = []

    guide.append("**核心原则**：本卦看当前处境，动爻看变化机关，变卦看变化后的趋势。")
    guide.append(
        f"**本卦**：第 {original['number']} 卦「{original['name']}」，先用来判断事情现在所处的基本格局。"
    )

    if count == 0:
        guide.append("**动爻**：本次无动爻，说明卦象不发生爻变。")
        guide.append("**读法建议**：重点看本卦卦辞；不需要强行读取六条爻辞；变卦不成立，本卦就是主要判断对象。")
        guide.append("**权重顺序**：本卦卦辞 > 卦象结构 > 个人问题背景。")
        return guide

    moving_text_value = "、".join([f"第{p}爻" for p in moving_positions])
    guide.append(f"**动爻**：{moving_text_value}。动爻是本次卦中最需要关注的变化点。")
    guide.append(
        f"**变卦**：第 {changed['number']} 卦「{changed['name']}」，用来观察局势变化后的方向。"
    )

    if count == 1:
        p = moving_positions[0]
        guide.append(f"**读法建议**：本卦卦辞看整体处境；第{p}爻爻辞是核心解释点；变卦卦辞看后续趋势。")
        guide.append("**权重顺序**：动爻爻辞 > 本卦卦辞 > 变卦卦辞。")
    elif count == 2:
        low, high = moving_positions[0], moving_positions[-1]
        guide.append(
            f"**读法建议**：两个动爻都要看。第{low}爻偏当前基础、起因或较早阶段；第{high}爻偏后续发展、结果或较高层面的变化。"
        )
        guide.append("**权重顺序**：两个动爻爻辞 > 本卦卦辞 ≈ 变卦卦辞。")
    elif count == 3:
        guide.append("**读法建议**：三个动爻说明局势变化明显。本卦和变卦都要重视，不宜只抓一句爻辞下结论。")
        guide.append("**权重顺序**：本卦卦辞 + 变卦卦辞 + 三个动爻的共同方向。")
    elif count in (4, 5):
        guide.append("**读法建议**：动爻较多，说明局势变化剧烈。不要机械堆叠所有爻辞，应重点看本卦向变卦转化的方向。")
        guide.append("**权重顺序**：变卦趋势 > 本卦处境 > 动爻整体方向。")
    else:
        guide.append("**读法建议**：六爻皆动，属于极端变化，表示不是局部变化，而是整体翻转。")
        if original["number"] == 1:
            guide.append("**特殊规则**：本卦为乾卦，六爻皆动时应参考“用九”。")
        elif original["number"] == 2:
            guide.append("**特殊规则**：本卦为坤卦，六爻皆动时应参考“用六”。")
        else:
            guide.append("**特殊规则**：非乾坤卦六爻皆动时，重点看变卦，不要平均堆叠六条爻辞。")
        guide.append("**权重顺序**：变卦卦辞 > 本卦卦辞 > 六爻整体变化。")

    guide.append("**使用边界**：这个提示只说明读卦顺序，不等于自动解卦，更不能作为确定性决策依据。")

    return guide


def show_reading_guide(result):
    """
    在页面上显示结构化读卦提示。
    """
    st.subheader("读卦结构提示")

    moving_positions = sorted(result["moving_positions"])
    count = len(moving_positions)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("读法入口", "本卦")
        st.caption("先看当前局势。")

    with col2:
        st.metric("动爻数量", f"{count} 个")
        if moving_positions:
            st.caption("、".join([f"第{p}爻" for p in moving_positions]))
        else:
            st.caption("本次无动爻。")

    with col3:
        if moving_positions:
            st.metric("趋势参考", "变卦")
            st.caption("观察变化后的方向。")
        else:
            st.metric("趋势参考", "本卦不变")
            st.caption("无独立变卦。")

    for item in build_reading_guide(result):
        st.markdown(f"- {item}")






# ============================================================
# 辅助解卦：64卦解释库 + 规则化生成
# ============================================================

ISSUE_TYPE_GUIDE = {
    "综合": {
        "focus": "按整体局势、风险点和行动边界来读，不强行套入某个单一领域。",
        "advice": "先把现实背景写清楚，再用本卦、动爻、变卦分别对应当前、变化点和趋势。",
    },
    "学业/考试": {
        "focus": "重点看准备程度、节奏安排、临场风险和是否需要调整学习方法。",
        "advice": "把卦象提示转化为复习计划、错题处理、时间分配和心态管理，不要把结果当成分数预言。",
    },
    "工作/求职": {
        "focus": "重点看岗位机会、资源条件、竞争压力、沟通边界和是否适合主动推进。",
        "advice": "把卦象提示转化为投递、沟通、面试准备、拒绝风险和备选方案。",
    },
    "感情": {
        "focus": "重点看双方互动、位置是否对等、沟通是否真实、关系是否适合推进。",
        "advice": "不要只看吉凶，要看边界、时机、回应质量和长期稳定性。",
    },
    "财务": {
        "focus": "重点看风险控制、投入节奏、资源积累、止损边界和是否过度冒险。",
        "advice": "任何财务判断都不能只靠卦象，应优先核算现金流、风险敞口和最坏情况。",
    },
    "出行": {
        "focus": "重点看时机、路线、阻滞、外部环境和应急准备。",
        "advice": "把提示转化为查天气、查交通、备选路线、保险和应急联系人。",
    },
    "健康": {
        "focus": "重点看身体状态、风险信号、恢复节奏和是否需要专业检查。",
        "advice": "健康问题不要用卦象替代医生判断；有明显不适、反复发作或加重，应及时就医。",
    },
    "项目决策": {
        "focus": "重点看项目阶段、资源配置、关键阻力、协作关系和推进/暂停的边界。",
        "advice": "把卦象提示转化为里程碑、责任人、风险清单、止损点和备选路径。",
    },
}


def format_keywords(entry):
    if not entry:
        return "暂无关键词"
    keywords = entry.get("keywords", [])
    return "、".join(keywords) if keywords else "暂无关键词"


def get_issue_type_guide(issue_type):
    return ISSUE_TYPE_GUIDE.get(issue_type, ISSUE_TYPE_GUIDE["综合"])


def build_auto_interpretation(result, issue_type="综合"):
    """
    生成最终综合解释。

    这一版不再重复上方已经展示过的卦辞原文、白话解释和动爻解释，
    只把它们压缩成综合判断、关键矛盾和行动建议。
    """
    question = result.get("question", "")
    original = result["original_hexagram"]
    changed = result["changed_hexagram"]
    moving_positions = sorted(result["moving_positions"])

    original_exp = get_gua_explain_entry(original["number"])
    changed_exp = get_gua_explain_entry(changed["number"])
    original_ci_exp = get_gua_ci_explain_entry(original["number"])
    changed_ci_exp = get_gua_ci_explain_entry(changed["number"])
    issue_guide = get_issue_type_guide(issue_type)

    lines = []
    lines.append(f"**所问之事**：{question if question else '未填写'}")
    lines.append(f"**解读方向**：{issue_type}")
    lines.append("")

    # 1. 核心判断
    lines.append("#### 1. 核心判断")
    if not moving_positions:
        lines.append(
            f"本次起得 **第 {original['number']} 卦「{original['name']}」**，且无动爻。"
            "这类结果更偏向于观察现状和稳定局面，不宜强行制造变化。"
        )
    else:
        move_text = "、".join([f"第{p}爻" for p in moving_positions])
        lines.append(
            f"本卦为 **第 {original['number']} 卦「{original['name']}」**，"
            f"动爻为 **{move_text}**，变卦为 **第 {changed['number']} 卦「{changed['name']}」**。"
        )
        if len(moving_positions) == 1:
            lines.append("本次变化点集中，宜重点抓住发动的那一爻，不要把问题扩大化。")
        elif len(moving_positions) <= 3:
            lines.append("本次变化较明显，但仍可通过分清主次来处理，不宜平均用力。")
        else:
            lines.append("本次动爻较多，说明局势变动幅度较大，应优先做风险排序和方案重构。")
    lines.append("")

    # 2. 当前局势
    lines.append("#### 2. 当前局势")
    if original_exp:
        lines.append(original_exp.get("situation", ""))
    elif original_ci_exp:
        lines.append(original_ci_exp.get("core", ""))
    else:
        lines.append("当前局势应主要结合本卦卦辞和问题背景判断。")
    if original_ci_exp and original_ci_exp.get("risk"):
        lines.append(f"需要注意的是：{original_ci_exp.get('risk', '')}")
    lines.append("")

    # 3. 变化关键
    lines.append("#### 3. 变化关键")
    if not moving_positions:
        lines.append("本次无动爻，关键不在外部变化，而在于维持现有结构、确认当前判断是否稳固。")
    else:
        for pos in moving_positions:
            pos_guide = YAO_POSITION_GUIDE.get(pos, {})
            yao_exp = get_yao_explain_entry(original["number"], pos)
            line = f"- **第{pos}爻**："
            if pos_guide:
                line += pos_guide.get("meaning", "")
            if yao_exp:
                line += f" 其现实提示是：{yao_exp.get('meaning', '')}"
                line += f" 建议：{yao_exp.get('advice', '')}"
            lines.append(line)
    lines.append("")

    # 4. 后续趋势
    lines.append("#### 4. 后续趋势")
    if not moving_positions:
        lines.append("没有独立变卦，后续趋势仍以本卦为主：先看现状是否成立，再看是否有必要主动改变。")
    else:
        if changed_exp:
            lines.append(changed_exp.get("situation", ""))
        elif changed_ci_exp:
            lines.append(changed_ci_exp.get("core", ""))
        else:
            lines.append("后续趋势应结合变卦卦辞和现实条件判断。")
        if changed_ci_exp and changed_ci_exp.get("risk"):
            lines.append(f"趋势风险：{changed_ci_exp.get('risk', '')}")
    lines.append("")

    # 5. 行动建议
    lines.append("#### 5. 行动建议")
    lines.append(f"- **结合「{issue_type}」方向**：{issue_guide['advice']}")
    if original_exp and original_exp.get("advice"):
        lines.append(f"- **当前阶段**：{original_exp.get('advice', '')}")
    if moving_positions and changed_exp and changed_exp.get("advice"):
        lines.append(f"- **后续调整**：{changed_exp.get('advice', '')}")

    if len(moving_positions) == 0:
        lines.append("- **操作重点**：先保持稳定，避免为了求变化而变化。")
    elif len(moving_positions) <= 2:
        lines.append("- **操作重点**：抓住一两个最关键的变化点，先处理核心矛盾。")
    elif len(moving_positions) <= 5:
        lines.append("- **操作重点**：先做优先级排序，避免多线并行导致判断混乱。")
    else:
        lines.append("- **操作重点**：整体翻转信号较强，更适合重构方案，而不是小修小补。")
    lines.append("")

    lines.append("#### 6. 使用边界")
    lines.append("这份综合解释是基于卦象结构和解释库生成的参考文本，不是确定性预测。关键决策仍应回到事实、资源、风险成本和现实后果。")

    return "\n".join(lines)


def show_auto_interpretation(result, issue_type="综合"):
    """
    页面显示最终综合解释。
    """
    st.subheader("综合解释")
    question = result.get("question", "")
    st.markdown(
        '<div class="final-summary-box">'
        f'<strong>所问之事：</strong>{html_text(question if question else "未填写")}　'
        f'<strong>解读方向：</strong>{html_text(issue_type)}'
        '</div>',
        unsafe_allow_html=True,
    )

    interpretation = build_auto_interpretation(result, issue_type)
    # build_auto_interpretation 内部仍保留 Markdown 版元信息，方便导出；页面重复信息已压缩成上方卡片。
    display_interpretation = interpretation.replace(f"**所问之事**：{question if question else '未填写'}\n**解读方向**：{issue_type}\n", "").lstrip()
    st.markdown(display_interpretation)

    with st.expander("查看/复制综合解释 Markdown", expanded=False):
        st.code(interpretation, language="markdown")
        st.download_button(
            label="下载综合解释 Markdown",
            data=interpretation,
            file_name="final_interpretation.md",
            mime="text/markdown",
        )

# ============================================================
# 爻位解释、历史记录
# ============================================================

YAO_POSITION_GUIDE = {
    1: {
        "name": "初爻",
        "stage": "开始阶段",
        "keywords": "根基、萌芽、起点、初始行动",
        "meaning": "事情刚开始，重点看基础是否稳、时机是否成熟、是否适合立刻行动。",
    },
    2: {
        "name": "二爻",
        "stage": "内部中位",
        "keywords": "中正、稳定、基层、执行位置",
        "meaning": "处在下卦中位，通常偏内部稳定点，适合看执行基础、现实条件和内在支撑。",
    },
    3: {
        "name": "三爻",
        "stage": "下卦之极",
        "keywords": "临界、进退、风险、转折前夜",
        "meaning": "下卦已经走到尽头，容易出现进退两难、用力过度或阶段转换风险。",
    },
    4: {
        "name": "四爻",
        "stage": "上卦之初",
        "keywords": "进入外部、接近核心、压力、谨慎",
        "meaning": "刚进入上卦，接近五爻核心位置，通常提示外部压力、关系压力或谨慎推进。",
    },
    5: {
        "name": "五爻",
        "stage": "尊位主位",
        "keywords": "核心、主导、决策、资源位",
        "meaning": "五爻为尊位、主位，常用来观察核心人物、核心资源、决策权和主要趋势。",
    },
    6: {
        "name": "上爻",
        "stage": "终局阶段",
        "keywords": "极点、收尾、过度、反转",
        "meaning": "事情走到极点或尾声，重点看是否过度、是否该收束，以及是否有盛极而衰的风险。",
    },
}


def build_yao_position_rows():
    """
    生成六爻爻位说明表。
    """
    rows = []
    for pos in range(1, 7):
        item = YAO_POSITION_GUIDE[pos]
        rows.append({
            "爻位": f"第{pos}爻",
            "名称": item["name"],
            "阶段": item["stage"],
            "关键词": item["keywords"],
            "常见含义": item["meaning"],
        })
    return rows


def build_yao_position_guide(result):
    """
    生成本次动爻对应的爻位解释。
    """
    moving_positions = sorted(result["moving_positions"])
    guide = []

    if not moving_positions:
        guide.append("本次无动爻：爻位解释可作为理解六爻结构的背景，不作为本次重点断读对象。")
        guide.append("无动爻时，主要回到本卦卦辞和本卦上下卦结构。")
        return guide

    lower = [p for p in moving_positions if p <= 3]
    upper = [p for p in moving_positions if p >= 4]

    if lower and upper:
        guide.append("本次动爻同时出现在下卦和上卦：说明问题既有内部基础变化，也有外部趋势变化。")
    elif lower:
        guide.append("本次动爻集中在下卦：优先检查内部条件、起因、基础和当下执行层面。")
    else:
        guide.append("本次动爻集中在上卦：优先检查外部环境、后续发展、关系压力和结果层面。")

    if 3 in moving_positions or 4 in moving_positions:
        guide.append("第3爻或第4爻发动：这通常提示事情处在上下卦交界，重点注意进退转换和风险控制。")

    if 5 in moving_positions:
        guide.append("第5爻发动：说明核心位置、主导权、关键人物或主要资源发生变化，应提高权重。")

    if 6 in moving_positions:
        guide.append("上爻发动：说明事情接近极点或尾声，要特别防止过度推进、迟迟不收或盛极而衰。")

    for pos in moving_positions:
        item = YAO_POSITION_GUIDE[pos]
        guide.append(
            f"第{pos}爻（{item['name']}，{item['stage']}）：{item['meaning']}"
        )

    return guide


def show_yao_position_guide(result):
    """
    页面显示爻位解释提示。
    """
    st.subheader("爻位解释提示")

    moving_positions = sorted(result["moving_positions"])

    for item in build_yao_position_guide(result):
        st.markdown(f"- {item}")

    with st.expander("查看六爻位置总表"):
        st.dataframe(
            pd.DataFrame(build_yao_position_rows()),
            use_container_width=True,
            hide_index=True,
        )



def get_history_path():
    """
    本地历史记录文件。默认放在 app.py 同目录。
    """
    return Path(__file__).with_name("yarrow_history.jsonl")


def load_history_items(limit=100):
    """
    读取本地历史记录，最新记录排前面。
    """
    path = get_history_path()
    if not path.exists():
        return []

    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    items.reverse()
    return items[:limit]


def append_history_item(result, note="", issue_type="综合"):
    """
    保存一次起卦结果到本地历史记录。
    """
    original = result["original_hexagram"]
    changed = result["changed_hexagram"]

    item = {
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "question": result.get("question", ""),
        "original": {
            "number": original["number"],
            "name": original["name"],
        },
        "moving_positions": result["moving_positions"],
        "changed": {
            "number": changed["number"],
            "name": changed["name"],
        },
        "issue_type": issue_type,
        "note": note.strip(),
        "auto_interpretation": build_auto_interpretation(result, issue_type),
        "result": result_to_jsonable(result),
    }

    path = get_history_path()
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

    return item


def show_history_panel():
    """
    显示和管理历史记录。
    """
    st.subheader("历史记录")

    history = load_history_items(limit=100)

    if not history:
        st.info("暂无历史记录。点击“保存本次到历史记录”后，这里会显示最近记录。")
        return

    rows = []
    for item in history:
        moving = item.get("moving_positions", [])
        rows.append({
            "时间": item.get("created_at", ""),
            "所问之事": item.get("question", ""),
            "方向": item.get("issue_type", ""),
            "本卦": f"{item.get('original', {}).get('number', '')}｜{item.get('original', {}).get('name', '')}",
            "动爻": "、".join([f"第{p}爻" for p in moving]) if moving else "无动爻",
            "变卦": f"{item.get('changed', {}).get('number', '')}｜{item.get('changed', {}).get('name', '')}",
        })

    with st.expander("查看最近 100 条历史记录", expanded=False):
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            label="下载全部历史记录 JSON",
            data=json.dumps(history, ensure_ascii=False, indent=2),
            file_name="yarrow_history.json",
            mime="application/json",
        )

        if st.button("清空本地历史记录"):
            path = get_history_path()
            if path.exists():
                path.unlink()
            st.rerun()

def build_markdown_record(result, note="", issue_type="综合"):
    """
    生成 Markdown 格式的起卦记录。
    包含：所问之事、本卦、动爻、变卦、卦辞爻辞、综合解释、十八变记录。
    """
    question = result.get("question", "")
    original = result["original_hexagram"]
    changed = result["changed_hexagram"]
    moving_positions = result["moving_positions"]
    line_records = result["line_records"]

    original_entry = get_gua_entry(original["number"])
    changed_entry = get_gua_entry(changed["number"])

    lines = []

    lines.append("# 蓍草法起卦记录")
    lines.append("")

    lines.append("## 所问之事")
    lines.append("")
    lines.append(question if question else "未填写")
    lines.append("")

    lines.append("## 本卦")
    lines.append("")
    lines.append(f"第 {original['number']} 卦：{original['name']}")
    lines.append("")
    lines.append(
        f"上卦：{original['upper']['name']}，象为{original['upper']['nature']} {original['upper']['symbol']}"
    )
    lines.append(
        f"下卦：{original['lower']['name']}，象为{original['lower']['nature']} {original['lower']['symbol']}"
    )
    lines.append("")

    lines.append("## 动爻")
    lines.append("")
    if moving_positions:
        lines.append("、".join([f"第{p}爻" for p in moving_positions]))
    else:
        lines.append("无动爻")
    lines.append("")

    lines.append("## 变卦")
    lines.append("")
    if moving_positions:
        lines.append(f"第 {changed['number']} 卦：{changed['name']}")
        lines.append("")
        lines.append(
            f"上卦：{changed['upper']['name']}，象为{changed['upper']['nature']} {changed['upper']['symbol']}"
        )
        lines.append(
            f"下卦：{changed['lower']['name']}，象为{changed['lower']['nature']} {changed['lower']['symbol']}"
        )
    else:
        lines.append("无动爻，本卦不变。")
    lines.append("")

    lines.append("## 最终卦象")
    lines.append("")
    lines.append("| 爻位 | 本卦 | 数值 | 说明 | 变卦 |")
    lines.append("|---|---|---:|---|---|")

    changed_lines = result["changed_lines"]

    for i in range(5, -1, -1):
        record = line_records[i]
        desc = line_value_to_info(record.value)[2]
        original_line = line_shape(record.value)
        changed_line = line_symbol_from_binary(changed_lines[i])

        lines.append(
            f"| 第{i + 1}爻 | {original_line} | {record.value} | {desc} | {changed_line} |"
        )

    lines.append("")

    lines.append("## 卦辞与爻辞")
    lines.append("")

    lines.append("### 本卦卦辞")
    lines.append("")
    if original_entry:
        lines.append(f"**{original_entry['name']}**")
        lines.append("")
        lines.append(original_entry.get("gua_ci", "暂无卦辞。"))
    else:
        lines.append(f"第 {original['number']} 卦「{original['name']}」暂未收录卦辞。")
    lines.append("")

    lines.append("### 本卦/变卦卦辞白话解释")
    lines.append("")
    lines.append(build_gua_ci_explain_markdown(result))
    lines.append("")

    lines.append("### 动爻爻辞")
    lines.append("")
    if not moving_positions:
        lines.append("本次无动爻，主要看本卦卦辞。")
    elif original_entry:
        yao_ci = original_entry.get("yao_ci", {})

        for pos in moving_positions:
            text = yao_ci.get(str(pos))
            if text:
                lines.append(f"**第{pos}爻**")
                lines.append("")
                lines.append(text)
                lines.append("")
            else:
                lines.append(f"第{pos}爻爻辞暂未收录。")
                lines.append("")

        if len(moving_positions) == 6 and original_entry.get("yong"):
            lines.append("**用辞**")
            lines.append("")
            lines.append(original_entry["yong"])
            lines.append("")
    else:
        lines.append(f"第 {original['number']} 卦「{original['name']}」暂未收录爻辞。")
    lines.append("")

    lines.append("### 动爻白话解释")
    lines.append("")
    lines.append(build_yao_explain_markdown(result))
    lines.append("")

    lines.append("### 变卦卦辞")
    lines.append("")
    if not moving_positions:
        lines.append("无动爻，所以没有独立变卦。")
    elif changed_entry:
        lines.append(f"**{changed_entry['name']}**")
        lines.append("")
        lines.append(changed_entry.get("gua_ci", "暂无卦辞。"))
    else:
        lines.append(f"第 {changed['number']} 卦「{changed['name']}」暂未收录卦辞。")
    lines.append("")

    lines.append("## 读卦结构提示")
    lines.append("")
    for item in build_reading_guide(result):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 爻位解释提示")
    lines.append("")
    for item in build_yao_position_guide(result):
        lines.append(f"- {item}")
    lines.append("")

    lines.append("## 综合解释")
    lines.append("")
    lines.append(build_auto_interpretation(result, issue_type))
    lines.append("")

    lines.append("## 十八变记录")
    lines.append("")
    lines.append("| 爻位 | 变次 | 原策数 | 左堆 | 右堆 | 挂一后右堆 | 左余 | 右余 | 除去 | 剩余 |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")

    for record in line_records:
        for c in record.changes:
            lines.append(
                f"| 第{c.line_position}爻 | 第{c.change_index}变 | "
                f"{c.total_before} | {c.left} | {c.right_before_hang} | "
                f"{c.right_after_hang} | {c.left_remainder} | {c.right_remainder} | "
                f"{c.removed} | {c.total_after} |"
            )

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("说明：本记录由蓍草法起卦模拟器生成，仅用于局势分析、风险提示和行动反思。")

    return "\n".join(lines)



def build_result_from_line_records(question, line_records):
    """
    物理分草模式完成六爻后，用已有 line_records 组装 result。
    结构保持和 cast_hexagram() 返回结果一致。
    """
    original_lines = [r.line for r in line_records]

    changed_lines = []
    for r in line_records:
        changed_lines.append(1 - r.line if r.moving else r.line)

    original_hexagram = get_hexagram(original_lines)
    changed_hexagram = get_hexagram(changed_lines)
    moving_positions = [r.position for r in line_records if r.moving]

    return {
        "question": question,
        "line_records": line_records,
        "original_lines": original_lines,
        "changed_lines": changed_lines,
        "original_hexagram": original_hexagram,
        "changed_hexagram": changed_hexagram,
        "moving_positions": moving_positions,
    }


def build_hexagram_diagram(result):
    line_records = result["line_records"]
    changed_lines = result["changed_lines"]

    rows = []

    for i in range(5, -1, -1):
        record = line_records[i]
        original_line = line_shape(record.value)
        changed_line = line_symbol_from_binary(changed_lines[i])

        rows.append({
            "爻位": f"第{i + 1}爻",
            "本卦": original_line,
            "数值": record.value,
            "说明": line_value_to_info(record.value)[2],
            "变卦": changed_line,
        })

    return pd.DataFrame(rows)


def build_change_table_from_result(result):
    rows = []

    for record in result["line_records"]:
        for c in record.changes:
            rows.append({
                "爻位": f"第{c.line_position}爻",
                "变次": f"第{c.change_index}变",
                "原策数": c.total_before,
                "左堆": c.left,
                "右堆": c.right_before_hang,
                "挂一后右堆": c.right_after_hang,
                "左余": c.left_remainder,
                "右余": c.right_remainder,
                "除去": c.removed,
                "剩余": c.total_after,
            })

    return pd.DataFrame(rows)


def build_change_table_from_physical_state():
    rows = []

    physical = st.session_state["physical"]

    for record in physical["line_records"]:
        for c in record.changes:
            rows.append({
                "爻位": f"第{c.line_position}爻",
                "变次": f"第{c.change_index}变",
                "原策数": c.total_before,
                "左堆": c.left,
                "右堆": c.right_before_hang,
                "挂一后右堆": c.right_after_hang,
                "左余": c.left_remainder,
                "右余": c.right_remainder,
                "除去": c.removed,
                "剩余": c.total_after,
            })

    for c in physical["current_changes"]:
        rows.append({
            "爻位": f"第{c.line_position}爻",
            "变次": f"第{c.change_index}变",
            "原策数": c.total_before,
            "左堆": c.left,
            "右堆": c.right_before_hang,
            "挂一后右堆": c.right_after_hang,
            "左余": c.left_remainder,
            "右余": c.right_remainder,
            "除去": c.removed,
            "剩余": c.total_after,
        })

    return pd.DataFrame(rows)


def moving_text(result):
    positions = result["moving_positions"]

    if not positions:
        return "无动爻"

    return "、".join([f"第{p}爻" for p in positions])


def interpretation_rule(result):
    count = len(result["moving_positions"])

    if count == 0:
        return "本次无动爻：主要看本卦卦辞。"
    if count == 1:
        return "本次一个动爻：本卦为底盘，该动爻是最关键解释点。"
    if count == 2:
        return "本次两个动爻：两个动爻共同构成变化路径，下爻偏当前基础，上爻偏后续发展。"
    if count == 3:
        return "本次三个动爻：本卦和变卦都要重视，说明局势变化明显。"
    if count in (4, 5):
        return "本次动爻较多：局势变化剧烈，应提高变卦权重，不要机械堆叠所有爻辞。"

    return "本次六爻皆动：属于特殊情况，应结合用九/用六或重点看变卦。"


# ============================================================
# 卦象卡片渲染
# ============================================================

def yao_shape_html(line, marker=""):
    """
    line: 1 = 阳爻，0 = 阴爻
    marker: x / o / ""
    """
    if line == 1:
        shape = '<div class="yang-line"></div>'
    else:
        shape = (
            '<div class="yin-line">'
            '<div class="yin-part"></div>'
            '<div class="yin-part"></div>'
            '</div>'
        )

    return (
        '<div class="yao-shape">'
        f'{shape}'
        '</div>'
        f'<div class="moving-marker">{marker}</div>'
    )

def moving_marker_from_value(value):
    if value == 6:
        return "x"
    if value == 9:
        return "o"
    return ""


def render_hexagram_cards(result):
    """
    并排显示本卦与变卦。
    """
    line_records = result["line_records"]
    changed_lines = result["changed_lines"]

    original = result["original_hexagram"]
    changed = result["changed_hexagram"]
    moving_positions = result["moving_positions"]

    original_rows = []
    changed_rows = []

    for i in range(5, -1, -1):
        record = line_records[i]
        marker = moving_marker_from_value(record.value)

        original_rows.append(
            '<div class="yao-row">'
            f'<div class="yao-pos">第{i + 1}爻</div>'
            f'{yao_shape_html(record.line, marker)}'
            '</div>'
        )

        changed_rows.append(
            '<div class="yao-row">'
            f'<div class="yao-pos">第{i + 1}爻</div>'
            f'{yao_shape_html(changed_lines[i], "")}'
            '</div>'
        )

    original_subtitle = (
        f"上卦：{original['upper']['name']}，象为{original['upper']['nature']} {original['upper']['symbol']}｜"
        f"下卦：{original['lower']['name']}，象为{original['lower']['nature']} {original['lower']['symbol']}"
    )

    if moving_positions:
        changed_title = f"第 {changed['number']} 卦：{changed['name']}"
        changed_subtitle = (
            f"上卦：{changed['upper']['name']}，象为{changed['upper']['nature']} {changed['upper']['symbol']}｜"
            f"下卦：{changed['lower']['name']}，象为{changed['lower']['nature']} {changed['lower']['symbol']}"
        )
    else:
        changed_title = "无动爻，本卦不变"
        changed_subtitle = "本次没有老阴、老阳，主要看本卦。"

    html = (
        '<div class="hexagram-wrap">'

        '<div class="hex-card">'
        f'<div class="hex-title">本卦｜第 {original["number"]} 卦：{original["name"]}</div>'
        f'<div class="hex-subtitle">{original_subtitle}</div>'
        f'{"".join(original_rows)}'
        '<div class="hex-note">本卦表示当前处境。</div>'
        '</div>'

        '<div class="hex-card">'
        f'<div class="hex-title">变卦｜{changed_title}</div>'
        f'<div class="hex-subtitle">{changed_subtitle}</div>'
        f'{"".join(changed_rows)}'
        '<div class="hex-note">变卦表示变化后的趋势。</div>'
        '</div>'

        '</div>'
    )

    st.markdown(html, unsafe_allow_html=True)

def show_result(result, issue_type="综合"):
    original = result["original_hexagram"]
    changed = result["changed_hexagram"]

    show_page_nav()

    render_anchor("result-overview")
    st.subheader("起卦结果")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="本卦",
            value=f"{original['number']}｜{original['name']}",
        )
        st.write(
            f"上卦：{original['upper']['name']}，象为{original['upper']['nature']} {original['upper']['symbol']}"
        )
        st.write(
            f"下卦：{original['lower']['name']}，象为{original['lower']['nature']} {original['lower']['symbol']}"
        )

    with col2:
        st.metric(
            label="动爻",
            value=moving_text(result),
        )
        st.write(interpretation_rule(result))

    with col3:
        if result["moving_positions"]:
            st.metric(
                label="变卦",
                value=f"{changed['number']}｜{changed['name']}",
            )
            st.write(
                f"上卦：{changed['upper']['name']}，象为{changed['upper']['nature']} {changed['upper']['symbol']}"
            )
            st.write(
                f"下卦：{changed['lower']['name']}，象为{changed['lower']['nature']} {changed['lower']['symbol']}"
            )
        else:
            st.metric(
                label="变卦",
                value="无动爻，本卦不变",
            )

    render_anchor("hexagram-view")
    st.subheader("最终卦象")

    render_hexagram_cards(result)

    st.caption("说明：x = 老阴，阴变阳；o = 老阳，阳变阴。")

    with st.expander("查看卦象数据表"):
        diagram_df = build_hexagram_diagram(result)

        st.dataframe(
            diagram_df,
            use_container_width=True,
            hide_index=True,
        )

    render_section_gap()
    render_anchor("gua-text")
    show_gua_text(result)

    render_section_gap()
    render_anchor("reading-guide")
    show_reading_guide(result)

    render_section_gap()
    render_anchor("yao-position")
    show_yao_position_guide(result)

    render_section_gap()
    render_anchor("final-reading")
    show_auto_interpretation(result, issue_type)

    note = ""
    markdown_record = build_markdown_record(result, note, issue_type)

    st.download_button(
        label="下载 Markdown 起卦记录",
        data=markdown_record,
        file_name="yarrow_record.md",
        mime="text/markdown",
    )

    render_section_gap()
    render_anchor("change-process")
    st.subheader("十八变过程")

    change_df = build_change_table_from_result(result)

    st.dataframe(
        change_df,
        use_container_width=True,
        hide_index=True,
    )

    render_section_gap()
    render_anchor("export-history")
    st.subheader("导出结果")

    json_data = result_to_jsonable(result)

    col_save, col_hint = st.columns([1, 2])
    with col_save:
        if st.button("保存本次到历史记录"):
            append_history_item(result, note, issue_type)
            st.success("已保存到本地历史记录。")
    with col_hint:
        st.caption(f"历史记录文件：{get_history_path()}")

    st.download_button(
        label="下载 JSON 起卦记录",
        data=json.dumps(json_data, ensure_ascii=False, indent=2),
        file_name="yarrow_result.json",
        mime="application/json",
    )

    show_history_panel()



# ============================================================
# 物理分草状态管理
# ============================================================

def reset_physical_state(question="", started=False):
    st.session_state["physical"] = {
        "started": started,
        "question": question,
        "line_position": 1,
        "change_index": 1,
        "current_total": 49,
        "current_changes": [],
        "line_records": [],
        "last_change": None,
        "last_line": None,
        "finished": False,
        "result": None,
    }


def ensure_physical_state():
    if "physical" not in st.session_state:
        reset_physical_state()
    else:
        physical = st.session_state["physical"]
        physical.setdefault(
            "started",
            bool(
                physical.get("question")
                or physical.get("line_records")
                or physical.get("current_changes")
                or physical.get("finished")
            ),
        )


def process_physical_change(left):
    physical = st.session_state["physical"]

    total = physical["current_total"]
    line_position = physical["line_position"]
    change_index = physical["change_index"]

    def manual_split_provider(_total, _line_position, _change_index):
        return int(left)

    total_after, change_record = one_change(
        total=total,
        line_position=line_position,
        change_index=change_index,
        split_provider=manual_split_provider,
    )

    physical["current_changes"].append(change_record)
    physical["last_change"] = change_record

    # 如果还没完成当前爻的三变，继续下一变
    if change_index < 3:
        physical["change_index"] += 1
        physical["current_total"] = total_after
        return

    # 三变完成，生成当前爻
    if total_after % 4 != 0:
        raise ValueError(f"三变后余策不是 4 的倍数：{total_after}")

    value = total_after // 4

    if value not in (6, 7, 8, 9):
        raise ValueError(f"生成异常爻值：{value}")

    line, moving, _ = line_value_to_info(value)

    line_record = LineRecord(
        position=line_position,
        value=value,
        line=line,
        moving=moving,
        changes=list(physical["current_changes"]),
    )

    physical["line_records"].append(line_record)
    physical["last_line"] = line_record

    # 清空当前爻临时三变记录，避免第六爻完成后重复计数
    physical["current_changes"] = []

    # 如果六爻都完成，生成最终结果
    if line_position == 6:
        physical["finished"] = True
        physical["result"] = build_result_from_line_records(
            question=physical["question"],
            line_records=physical["line_records"],
        )
        return

    # 进入下一爻
    physical["line_position"] += 1
    physical["change_index"] = 1
    physical["current_total"] = 49


# ============================================================
# 页面主体
# ============================================================

st.title("蓍草法起卦模拟器")
st.caption("当前版本：v1.8｜发布打包版 + 页面导航 + 精简侧栏")

st.markdown(
    """
这个工具用于模拟《周易》蓍草法起卦流程。  
当前支持两种方式：

- **自动模拟模式**：程序随机模拟每一变的分草过程；
- **物理分草模式**：你亲手分草后，把左堆数量输入网页，程序负责计算挂一、揲四、归奇；
- **结构化辅助**：集中展示卦象、卦辞爻辞、读卦结构、综合解释、十八变记录与历史记录。
"""
)

with st.sidebar:
    st.header("起卦设置")

    mode = st.radio(
        "起卦模式",
        options=["自动模拟模式", "物理分草模式"],
    )

    question = st.text_input(
        "所问之事",
        placeholder="例如：今天中午吃江西瓦罐如何？"
    )

    issue_type = st.selectbox(
        "解卦方向",
        options=["综合", "学业/考试", "工作/求职", "感情", "财务", "出行", "健康", "项目决策"],
        index=0,
    )


    if mode == "自动模拟模式":
        use_seed = st.checkbox("使用随机种子，便于复现结果")

        seed = None
        if use_seed:
            seed = st.number_input(
                "随机种子",
                min_value=0,
                max_value=999999999,
                value=20260625,
                step=1,
            )

        start_auto = st.button("开始自动起卦", type="primary")

    else:
        st.info(
            "物理分草模式需要你准备 50 根牙签/纸条/蓍草。"
            "每一爻开始时，取出 1 根不用，剩余 49 根参与三变。"
        )
        start_physical = st.button("开始物理分草", type="primary")
        reset_physical = st.button("重置物理分草")


# ============================================================
# 自动模拟模式
# ============================================================

if mode == "自动模拟模式":
    if start_auto:
        if seed is not None:
            random.seed(seed)

        result = cast_hexagram(
            question=question,
            split_provider=auto_split_provider,
        )

        st.session_state["auto_result"] = result

    if "auto_result" not in st.session_state:
        st.info("请在左侧输入问题，然后点击「开始自动起卦」。")
        st.stop()

    show_result(st.session_state["auto_result"], issue_type=issue_type)
    st.stop()


# ============================================================
# 物理分草模式
# ============================================================

ensure_physical_state()

if reset_physical:
    reset_physical_state()
    st.rerun()

if start_physical:
    reset_physical_state(question=question, started=True)
    st.rerun()

physical = st.session_state["physical"]

if not physical.get("started", False):
    st.info("请在左侧输入问题，然后点击「开始物理分草」。")
    st.stop()


st.subheader("物理分草进行中")

if physical["question"]:
    st.write(f"所问之事：{physical['question']}")
else:
    st.caption("所问之事：未填写")

progress_done = len(physical["line_records"]) * 3 + len(physical["current_changes"])
progress_done = min(progress_done, 18)

st.progress(progress_done / 18)
st.caption(f"当前进度：已完成 {progress_done} / 18 变")

if physical["finished"]:
    st.success("六爻十八变已经完成。")
    show_result(physical["result"], issue_type=issue_type)
    st.stop()


col_a, col_b, col_c = st.columns(3)

with col_a:
    st.metric("当前爻位", f"第{physical['line_position']}爻")

with col_b:
    st.metric("当前变次", f"第{physical['change_index']}变")

with col_c:
    st.metric("当前策数", f"{physical['current_total']}策")


st.markdown("---")

st.write("请亲手将当前蓍草分成左右两堆，然后输入**左堆数量**。")

current_total = physical["current_total"]

left = st.number_input(
    "左堆数量",
    min_value=1,
    max_value=current_total - 2,
    value=max(1, current_total // 2),
    step=1,
)

confirm = st.button("确认本变", type="primary")

if confirm:
    try:
        process_physical_change(left)
        st.rerun()
    except Exception as e:
        st.error(f"本变计算失败：{e}")


if physical["last_change"] is not None:
    c = physical["last_change"]

    st.subheader("最近一变结果")

    st.write(
        f"原 {c.total_before} 策；左 {c.left}，右 {c.right_before_hang}；"
        f"挂一后右 {c.right_after_hang}；左余 {c.left_remainder}，右余 {c.right_remainder}；"
        f"除去 {c.removed} 策；余 {c.total_after} 策。"
    )


if physical["last_line"] is not None:
    r = physical["last_line"]
    _, _, desc = line_value_to_info(r.value)

    st.subheader("最近完成的一爻")
    st.write(f"第{r.position}爻：{line_shape(r.value)}｜数值 {r.value}｜{desc}")


if physical["line_records"]:
    st.subheader("已完成爻")

    rows = []
    for r in reversed(physical["line_records"]):
        _, _, desc = line_value_to_info(r.value)
        rows.append({
            "爻位": f"第{r.position}爻",
            "爻象": line_shape(r.value),
            "数值": r.value,
            "说明": desc,
        })

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True,
    )


change_df = build_change_table_from_physical_state()

if not change_df.empty:
    st.subheader("当前十八变记录")

    st.dataframe(
        change_df,
        use_container_width=True,
        hide_index=True,
    )