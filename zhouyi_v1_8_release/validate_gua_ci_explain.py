import json
from pathlib import Path
from yarrow_core import HEXAGRAMS

REQUIRED_FIELDS = ["name", "gua_ci", "plain", "core", "risk", "advice"]

def build_expected_names():
    result = {}
    for (_upper, _lower), (number, name) in HEXAGRAMS.items():
        result[str(number)] = name
    return result


def main():
    path = Path(__file__).with_name("gua_ci_explain.json")

    if not path.exists():
        print("未找到 gua_ci_explain.json")
        return

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    expected = build_expected_names()
    errors = []
    warnings = []

    for i in range(1, 65):
        key = str(i)
        if key not in data:
            errors.append(f"缺少第 {i} 卦")
            continue

        item = data[key]
        expected_name = expected.get(key)
        actual_name = item.get("name")

        if actual_name != expected_name:
            errors.append(f"第 {i} 卦名称不一致：应为 {expected_name}，实际为 {actual_name}")

        for field in REQUIRED_FIELDS:
            if field not in item:
                errors.append(f"第 {i} 卦缺少字段：{field}")
            elif not str(item.get(field, "")).strip():
                warnings.append(f"第 {i} 卦字段为空：{field}")

    print(f"当前已收录：{len(data)} / 64 卦")

    if warnings:
        print("\n警告：")
        for w in warnings:
            print("-", w)

    if errors:
        print("\n错误：")
        for e in errors:
            print("-", e)
        print("\n校验未通过。")
    else:
        print("未发现结构错误。")
        print("校验通过。")


if __name__ == "__main__":
    main()
