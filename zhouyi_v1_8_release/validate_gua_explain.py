import json
from pathlib import Path

BASE = Path(__file__).parent
DATA_PATH = BASE / "gua_data.json"
EXPLAIN_PATH = BASE / "gua_explain.json"

REQUIRED_FIELDS = ["name", "keywords", "summary", "situation", "risk", "advice", "decision_tone"]


def main():
    if not DATA_PATH.exists():
        print(f"错误：未找到 {DATA_PATH}")
        return 1
    if not EXPLAIN_PATH.exists():
        print(f"错误：未找到 {EXPLAIN_PATH}")
        return 1

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        gua_data = json.load(f)
    with open(EXPLAIN_PATH, "r", encoding="utf-8") as f:
        explain = json.load(f)

    errors = []
    warnings = []

    for i in range(1, 65):
        key = str(i)
        if key not in explain:
            errors.append(f"缺少第 {i} 卦解释。")
            continue

        item = explain[key]
        for field in REQUIRED_FIELDS:
            if field not in item:
                errors.append(f"第 {i} 卦缺少字段：{field}")

        expected_name = gua_data.get(key, {}).get("name")
        if expected_name and item.get("name") != expected_name:
            errors.append(f"第 {i} 卦名称不一致：解释库={item.get('name')}，卦辞库={expected_name}")

        keywords = item.get("keywords")
        if not isinstance(keywords, list) or not keywords:
            warnings.append(f"第 {i} 卦 keywords 不是非空列表。")

    print(f"当前已收录：{len(explain)} / 64 卦")

    if warnings:
        print("\n警告：")
        for w in warnings:
            print("- " + w)

    if errors:
        print("\n错误：")
        for e in errors:
            print("- " + e)
        return 1

    print("未发现结构错误。")
    print("校验通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
