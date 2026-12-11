# -*- coding: utf-8 -*-
"""《新五代史》校勘表：逐处列出底本 PUA、上下文、定字与依据。"""
import json
import collections
from pua_map_xwd import PUA_MAP, NEXT_MAP

vols = json.load(open("vols.json", encoding="utf-8"))

BASIS = {
    0xE863: "刘龑（南汉开国主，校本作「龑」，48 票）",
    0xE16F: "刘玘/陶玘（校本旁证 10 处）",
    0xE4BE: "从曮/李曮（校本 12 票；1 处异文「昫」），日旁+嚴",
    0xE4BF: "瞋目直视（校本 6 票），目旁+真",
    0xE4CC: "厅子军/厅直（校本 6 票，作「廳」）",
    0xE4B8: "性妬/争妬（校本 3 票），女旁+石",
    0xE132: "室韦、奚、霫（校本 1 票）",
    0xE409: "朓朒之法（校本 2 票），月旁+肉",
    0xE40E: "内养驡脱（人名，校本 2 票；非旧五代史「髫」）",
    0xE449: "洪暐（南汉宗室，校本 2 票）",
    0xE401: "陵园壖地（校本 1 票），土旁+需",
    0xE406: "嘘嚱（校本 1 票），口旁+戲",
    0xE3FD: "蜣蜋/蠔石（校本，同码按后接部件分流）",
    0xE482: "荷蓧之徒（校本 1 票）",
    0xE4B4: "吴兒（校本 1 票）",
    0xE4BA: "饮釂/涉碱碛（校本；𨢑无字形归「碱」）",
    0xE862: "冯赟（校本 1 票）",
    0xE3AB: "雍丘晋改曰杞（校本作𣏌，无字形→通行字）",
    0xE400: "胡䩮/木鞴（校本；𩍐无字形归「鞴」）",
    0xE467: "鄢陵（校本作𨻳，无字形→通行字）",
    0xE836: "箭箙（花括号合体字 {[PUA]服}，校本作箙）",
}

rows = []
for v in vols:
    for p in v["paras"]:
        for j, c in enumerate(p):
            cp = ord(c)
            if not (0xE000 <= cp <= 0xF8FF):
                continue
            nxt = p[j + 1] if j + 1 < len(p) else ""
            if (cp, nxt) in NEXT_MAP:
                fixed = NEXT_MAP[(cp, nxt)]
                orig = c + nxt
            else:
                fixed = PUA_MAP.get(cp, "□")
                orig = c
            rows.append({
                "juan": v["no"], "title": v["title"], "orig": orig, "fixed": fixed,
                "ctx": p[max(0, j - 8):j + len(orig) + 8],
                "basis": BASIS.get(cp, "据校本定字"),
            })

bycode = collections.defaultdict(list)
for r in rows:
    bycode[ord(r["orig"][0])].append(r)

out = []
A = out.append
A("# 《新五代史》全本校勘表\n")
A("底本：殆知阁点校本《新五代史》（宋·欧阳修撰，74 卷，简体带标点）。")
A("定字据维基文库《新五代史》74 卷校本逐处对齐投票；底本 PUA 为「偏旁代字」，分纯代字与偏旁+部件合并两类。")
A("校本本字优先，扩展 B 区无字形者以通行字替（𣏌→杞、𩍐→鞴、𨻳→鄢、𨢑→碱）。\n")
A("## 一、定字统计\n")
A("| 项 | 数 |\n|---|---|")
A("| PUA 定字 | %d 处 |" % len(rows))
A("| 码位种类 | %d |" % len(bycode))
A("| 阙文/存疑 | 0 |")
A("| 扩展区字归通行字 | 4 种 |\n")
A("## 二、逐码位定字\n")
for cp in sorted(bycode, key=lambda c: -len(bycode[c])):
    rs = bycode[cp]
    fixeds = collections.Counter(r["fixed"] for r in rs)
    A("### U+%04X（%d 处 → %s）\n" %
      (cp, len(rs), "、".join("%s×%d" % (k, n) for k, n in fixeds.most_common())))
    A("**依据**：%s\n" % rs[0]["basis"])
    A("| 卷 | 篇名 | 底本原貌 | 定字 | 上下文 |\n|---|---|---|---|---|")
    for r in rs[:6]:
        A("| %d | %s | %s | %s | %s |" %
          (r["juan"], r["title"], r["orig"], r["fixed"], r["ctx"].replace("|", "\\|")))
    if len(rs) > 6:
        A("| … | | | | 余 %d 处同例 |" % (len(rs) - 6))
    A("")
A("\n## 三、扩展区字归通行字（字体无字形）\n")
A("| 校本原字 | 通行字 | 出处 |\n|---|---|---|")
for a, b, c in [("𣏌", "杞", "卷60 雍丘晋改曰杞"),
                ("𩍐", "鞴", "卷33 契丹革鞭木鞴"),
                ("𨻳", "鄢", "卷60 鄢陵"),
                ("𨢑", "碱", "卷74 涉碱碛")]:
    A("| %s | %s | %s |" % (a, b, c))
A("\n## 四、校勘说明\n")
A("- 全书 PUA 21 种 112 处，自动对齐覆盖 16 种；未覆盖 5 种（E3AB/E400/E467/E836/E862）据校本原文查字。")
A("- 「呜呼」58 处全部段首独立论赞，随文接排（黑体标出）。")
A("- 底本卷36 正文作繁体「义兒传」，总目作简体「义儿传」，从总目统一。")
A("- 末尾「五代史记序／建安 陈师锡」为非正文附录，剥除。")

open("校勘表.md", "w", encoding="utf-8").write("\n".join(out))
print("校勘表生成：%d 处定字，%d 码位" % (len(rows), len(bycode)))
