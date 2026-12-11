# -*- coding: utf-8 -*-
"""《新五代史》PUA 定字表。

依据：维基文库《新五代史》74卷校本自动对齐投票（align_pua.py），
未覆盖码位据校本原文查字。校本本字优先，扩展区无字形者以通行字替。
⚠ 码位不跨书照搬：E4BE 在旧五代史=从、本部=曮（李曮）；E40E 在旧五代史=髫、本部=驡。
"""
import re

# 单码定字（后接为正文，不吞）
PUA_MAP = {
    0xE863: "龑",   # 刘龑（南汉开国主，48票；校本作龑）
    0xE16F: "玘",   # 刘玘、陶玘（10票）
    0xE132: "霫",   # 室韦、奚、霫（1票）
    0xE40E: "驡",   # 内养驡脱（人名，2票）
    0xE449: "暐",   # 洪暐（南汉宗室，2票）
    0xE482: "蓧",   # 荷蓧之徒（1票）
    0xE4B4: "兒",   # 吴兒（1票）
    0xE862: "赟",   # 冯赟（1票）
    0xE4CC: "廳",   # 厅子军/厅直（6票；后接"子/直/事"为正文，不吞）
}

# PUA + 后接部件 → 合字（吞掉后接部件）
NEXT_MAP = {
    (0xE4BE, "严"): "曮",  # 从曮（12票，日旁+嚴）
    (0xE4BE, "句"): "昫",  # 从昫（1票异文，日旁+句）
    (0xE4BF, "真"): "瞋",  # 瞋目（6票，目旁+真）
    (0xE4B8, "石"): "妬",  # 性妬（3票，女旁+石）
    (0xE409, "肉"): "朒",  # 朓朒（2票，月旁+肉）
    (0xE467, "焉"): "鄢",  # 鄢陵（2票，阝旁+焉；校本作𨻳无字形→鄢）
    (0xE406, "戏"): "嚱",  # 嘘嚱（1票，口旁+戲）
    (0xE401, "需"): "壖",  # 陵园壖地（1票，土旁+需）
    (0xE3AB, "巳"): "杞",  # 雍丘晋改曰杞（校本作𣏌无字形→杞，木旁+巳）
    (0xE3FD, "良"): "蜋",  # 蜣蜋（校本作蜋）
    (0xE3FD, "豪"): "蠔",  # 蠔石（校本作蠔）
    (0xE400, "录"): "䩮",  # 胡䩮/银胡䩮（箭袋，校本作䩮）
    (0xE400, "登"): "鞴",  # 木鞴（校本作𩍐无字形→鞴）
    (0xE4BA, "爵"): "釂",  # 饮釂（1票）
    (0xE4BA, "兼"): "碱",  # 涉碱碛（校本作𨢑无字形→碱）
    (0xE836, "服"): "箙",  # 箭箙（花括号合体字 {[E836]服}，校本作箙）
}

# 校勘脚本兼容用的空字典
LAT_MAP = {}
PAIR_MAP = {}
PRE_MAP = {}
BARE_MAP = {}
SPLIT_MAP = {}
CHAR_FIX = {}
OCR_MAP = {}
REPEAT_MARK = {}


def map_pua(s):
    """花括号合体字剥离 + NEXT_MAP（吞部件，优先）→ PUA_MAP。"""
    # 维基/底本花括号合体字 {[PUA]部件} 与 -{X}- 消歧义标记：去括号留内容
    s = re.sub(r"\{([^{}]{1,6})\}", r"\1", s)
    s = re.sub(r"-\{([^{}]+)\}-", r"\1", s)
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        cp = ord(c)
        if 0xE000 <= cp <= 0xF8FF:
            nxt = s[i + 1] if i + 1 < n else ""
            hit = False
            for (code, part), val in NEXT_MAP.items():
                if code == cp and nxt == part:
                    out.append(val)
                    i += 2
                    hit = True
                    break
            if hit:
                continue
            out.append(PUA_MAP.get(cp, "□"))
        else:
            out.append(c)
        i += 1
    return "".join(out)


def resolve(cp, left="", right=""):
    """校勘表用：给定码位与左右字，返回定字。"""
    code = ord(cp) if isinstance(cp, str) else cp
    if right:
        for (c, part), val in NEXT_MAP.items():
            if c == code and right.startswith(part):
                return val
    return PUA_MAP.get(code, "□")
