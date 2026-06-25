import random
from dataclasses import asdict, dataclass, is_dataclass
from typing import Callable, Dict, List, Tuple, Any


# 三爻顺序：从下到上。1 = 阳，0 = 阴。
TRIGRAMS: Dict[Tuple[int, int, int], Tuple[str, str, str]] = {
    (1, 1, 1): ("乾", "天", "☰"),
    (0, 0, 0): ("坤", "地", "☷"),
    (1, 0, 0): ("震", "雷", "☳"),
    (0, 1, 1): ("巽", "风", "☴"),
    (0, 1, 0): ("坎", "水", "☵"),
    (1, 0, 1): ("离", "火", "☲"),
    (0, 0, 1): ("艮", "山", "☶"),
    (1, 1, 0): ("兑", "泽", "☱"),
}

# key = (上卦名, 下卦名)，value = (卦号, 卦名)
HEXAGRAMS: Dict[Tuple[str, str], Tuple[int, str]] = {
    ("乾", "乾"): (1, "乾为天"),
    ("坤", "坤"): (2, "坤为地"),
    ("坎", "震"): (3, "水雷屯"),
    ("艮", "坎"): (4, "山水蒙"),
    ("坎", "乾"): (5, "水天需"),
    ("乾", "坎"): (6, "天水讼"),
    ("坤", "坎"): (7, "地水师"),
    ("坎", "坤"): (8, "水地比"),
    ("巽", "乾"): (9, "风天小畜"),
    ("乾", "兑"): (10, "天泽履"),
    ("坤", "乾"): (11, "地天泰"),
    ("乾", "坤"): (12, "天地否"),
    ("乾", "离"): (13, "天火同人"),
    ("离", "乾"): (14, "火天大有"),
    ("坤", "艮"): (15, "地山谦"),
    ("震", "坤"): (16, "雷地豫"),
    ("兑", "震"): (17, "泽雷随"),
    ("艮", "巽"): (18, "山风蛊"),
    ("坤", "兑"): (19, "地泽临"),
    ("巽", "坤"): (20, "风地观"),
    ("离", "震"): (21, "火雷噬嗑"),
    ("艮", "离"): (22, "山火贲"),
    ("艮", "坤"): (23, "山地剥"),
    ("坤", "震"): (24, "地雷复"),
    ("乾", "震"): (25, "天雷无妄"),
    ("艮", "乾"): (26, "山天大畜"),
    ("艮", "震"): (27, "山雷颐"),
    ("兑", "巽"): (28, "泽风大过"),
    ("坎", "坎"): (29, "坎为水"),
    ("离", "离"): (30, "离为火"),
    ("兑", "艮"): (31, "泽山咸"),
    ("震", "巽"): (32, "雷风恒"),
    ("乾", "艮"): (33, "天山遁"),
    ("震", "乾"): (34, "雷天大壮"),
    ("离", "坤"): (35, "火地晋"),
    ("坤", "离"): (36, "地火明夷"),
    ("巽", "离"): (37, "风火家人"),
    ("离", "兑"): (38, "火泽睽"),
    ("坎", "艮"): (39, "水山蹇"),
    ("震", "坎"): (40, "雷水解"),
    ("艮", "兑"): (41, "山泽损"),
    ("巽", "震"): (42, "风雷益"),
    ("兑", "乾"): (43, "泽天夬"),
    ("乾", "巽"): (44, "天风姤"),
    ("兑", "坤"): (45, "泽地萃"),
    ("坤", "巽"): (46, "地风升"),
    ("兑", "坎"): (47, "泽水困"),
    ("坎", "巽"): (48, "水风井"),
    ("兑", "离"): (49, "泽火革"),
    ("离", "巽"): (50, "火风鼎"),
    ("震", "震"): (51, "震为雷"),
    ("艮", "艮"): (52, "艮为山"),
    ("巽", "艮"): (53, "风山渐"),
    ("震", "兑"): (54, "雷泽归妹"),
    ("震", "离"): (55, "雷火丰"),
    ("离", "艮"): (56, "火山旅"),
    ("巽", "巽"): (57, "巽为风"),
    ("兑", "兑"): (58, "兑为泽"),
    ("巽", "坎"): (59, "风水涣"),
    ("坎", "兑"): (60, "水泽节"),
    ("巽", "兑"): (61, "风泽中孚"),
    ("震", "艮"): (62, "雷山小过"),
    ("坎", "离"): (63, "水火既济"),
    ("离", "坎"): (64, "火水未济"),
}


@dataclass
class ChangeRecord:
    line_position: int
    change_index: int
    total_before: int
    left: int
    right_before_hang: int
    right_after_hang: int
    left_remainder: int
    right_remainder: int
    removed: int
    total_after: int


@dataclass
class LineRecord:
    position: int
    value: int
    line: int
    moving: bool
    changes: List[ChangeRecord]


def remainder_by_four(n: int) -> int:
    r = n % 4
    return 4 if r == 0 else r


def auto_split_provider(total: int, line_position: int, change_index: int) -> int:
    # 至少保证右堆挂一后还剩 1 策。
    return random.randint(1, total - 2)


def line_value_to_info(value: int):
    if value == 6:
        return 0, True, "老阴，动爻，阴变阳"
    if value == 7:
        return 1, False, "少阳，静爻"
    if value == 8:
        return 0, False, "少阴，静爻"
    if value == 9:
        return 1, True, "老阳，动爻，阳变阴"
    raise ValueError(f"非法爻值：{value}")


def line_shape(value: int) -> str:
    if value == 6:
        return "— —  x"
    if value == 7:
        return "———"
    if value == 8:
        return "— —"
    if value == 9:
        return "———  o"
    raise ValueError(f"非法爻值：{value}")


def line_symbol_from_binary(line: int) -> str:
    return "———" if line == 1 else "— —"


def one_change(total: int, line_position: int, change_index: int, split_provider: Callable[[int, int, int], int]):
    if total < 3:
        raise ValueError("当前策数过少，无法分草。")

    left = int(split_provider(total, line_position, change_index))
    if left < 1 or left > total - 2:
        raise ValueError(f"左堆数量必须在 1 到 {total - 2} 之间。当前输入：{left}")

    right_before_hang = total - left
    right_after_hang = right_before_hang - 1

    left_remainder = remainder_by_four(left)
    right_remainder = remainder_by_four(right_after_hang)
    removed = 1 + left_remainder + right_remainder
    total_after = total - removed

    record = ChangeRecord(
        line_position=line_position,
        change_index=change_index,
        total_before=total,
        left=left,
        right_before_hang=right_before_hang,
        right_after_hang=right_after_hang,
        left_remainder=left_remainder,
        right_remainder=right_remainder,
        removed=removed,
        total_after=total_after,
    )
    return total_after, record


def cast_one_line(position: int, split_provider=auto_split_provider) -> LineRecord:
    total = 49
    changes: List[ChangeRecord] = []
    for change_index in range(1, 4):
        total, record = one_change(total, position, change_index, split_provider)
        changes.append(record)

    if total % 4 != 0:
        raise ValueError(f"三变后余策不是 4 的倍数：{total}")

    value = total // 4
    if value not in (6, 7, 8, 9):
        raise ValueError(f"生成异常爻值：{value}")

    line, moving, _ = line_value_to_info(value)
    return LineRecord(position=position, value=value, line=line, moving=moving, changes=changes)


def _trigram_dict(bits: Tuple[int, int, int]):
    if bits not in TRIGRAMS:
        raise ValueError(f"非法三爻卦：{bits}")
    name, nature, symbol = TRIGRAMS[bits]
    return {"name": name, "nature": nature, "symbol": symbol, "bits": list(bits)}


def get_hexagram(lines: List[int]):
    if len(lines) != 6:
        raise ValueError("六十四卦必须由 6 条爻组成。")

    lower_bits = tuple(lines[:3])
    upper_bits = tuple(lines[3:6])
    lower = _trigram_dict(lower_bits)
    upper = _trigram_dict(upper_bits)

    key = (upper["name"], lower["name"])
    if key not in HEXAGRAMS:
        raise ValueError(f"未找到卦：上卦 {key[0]}，下卦 {key[1]}")
    number, name = HEXAGRAMS[key]
    return {"number": number, "name": name, "upper": upper, "lower": lower}


def cast_hexagram(question: str = "", split_provider=auto_split_provider):
    line_records = [cast_one_line(pos, split_provider) for pos in range(1, 7)]
    original_lines = [r.line for r in line_records]
    changed_lines = [1 - r.line if r.moving else r.line for r in line_records]
    return {
        "question": question,
        "line_records": line_records,
        "original_lines": original_lines,
        "changed_lines": changed_lines,
        "original_hexagram": get_hexagram(original_lines),
        "changed_hexagram": get_hexagram(changed_lines),
        "moving_positions": [r.position for r in line_records if r.moving],
    }


def _to_jsonable(obj: Any):
    if is_dataclass(obj):
        return _to_jsonable(asdict(obj))
    if isinstance(obj, dict):
        return {k: _to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_jsonable(x) for x in obj]
    return obj


def result_to_jsonable(result):
    return _to_jsonable(result)
