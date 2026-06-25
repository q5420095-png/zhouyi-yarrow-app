import json
from pathlib import Path

REQUIRED_FIELDS = ["title", "text", "plain", "meaning", "risk", "advice"]


def main():
    base = Path(__file__).parent
    gua_path = base / "gua_data.json"
    yao_path = base / "yao_explain.json"

    if not gua_path.exists():
        print("错误：未找到 gua_data.json")
        return
    if not yao_path.exists():
        print("错误：未找到 yao_explain.json")
        return

    gua_data = json.loads(gua_path.read_text(encoding="utf-8"))
    yao_data = json.loads(yao_path.read_text(encoding="utf-8"))

    errors = []
    warnings = []

    if len(yao_data) != 64:
        errors.append(f"yao_explain.json 当前收录 {len(yao_data)} 卦，不是 64 卦。")

    for i in range(1, 65):
        key = str(i)
        if key not in gua_data:
            errors.append(f"gua_data.json 缺少第 {i} 卦。")
            continue
        if key not in yao_data:
            errors.append(f"yao_explain.json 缺少第 {i} 卦。")
            continue

        gua_name = gua_data[key].get("name")
        yao_name = yao_data[key].get("name")
        if gua_name != yao_name:
            errors.append(f"第 {i} 卦名称不一致：gua_data={gua_name}，yao_explain={yao_name}")

        yao_block = yao_data[key].get("yao")
        if not isinstance(yao_block, dict):
            errors.append(f"第 {i} 卦缺少 yao 字段或 yao 不是对象。")
            continue

        for pos in range(1, 7):
            p = str(pos)
            if p not in yao_block:
                errors.append(f"第 {i} 卦缺少第 {pos} 爻解释。")
                continue

            item = yao_block[p]
            for field in REQUIRED_FIELDS:
                if field not in item:
                    errors.append(f"第 {i} 卦第 {pos} 爻缺少字段：{field}")
                elif not str(item[field]).strip():
                    warnings.append(f"第 {i} 卦第 {pos} 爻字段为空：{field}")

            source_text = gua_data[key].get("yao_ci", {}).get(p)
            if source_text and item.get("text") != source_text:
                errors.append(f"第 {i} 卦第 {pos} 爻原文不一致。")

    total_yao = 0
    for v in yao_data.values():
        if isinstance(v.get("yao"), dict):
            total_yao += len(v["yao"])

    print(f"当前已收录：{len(yao_data)} / 64 卦")
    print(f"当前已收录：{total_yao} / 384 爻")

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
