# -*- coding: utf-8 -*-
"""《新五代史》底本解析器 → vols.json

底本：殆知阁点校本《新五代史.txt》（宋·欧阳修撰），简体带标点，74卷。
  - 总目 74 条「卷N 篇名」（行2-75），正文从行77起，卷首为顶格短行。
  - 篇名/部类取总目简体规范（正文中卷36作繁体「义兒传」，以总目「义儿传」统一）。
  - 「呜呼」56 处全部段首独立成论赞段（底本已全角2空格段首）。
  - 末尾「五代史记序 / 建安 陈师锡」为非正文附录，剥除。
  - 底本 PUA 21 种 112 处（偏旁+部件拆字），交 pua_map_xwd.py 定字。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "C:/git/daizhigev20/史藏/正史/新五代史.txt"
CN = "〇零一二三四五六七八九十百"
TOTAL = 74
APPENDIX_MARK = "五代史记序"


def cn2int(s):
    d = {c: i for i, c in enumerate("〇一二三四五六七八九")}
    d["零"] = 0
    if not s:
        return 0
    if s == "十":
        return 10
    if "百" in s:
        a, _, b = s.partition("百")
        h = (d.get(a, 0) if a else 1) * 100
        return h + (cn2int(b) if b else 0)
    if "十" in s:
        a, _, b = s.partition("十")
        t = (d.get(a, 1) if a else 1) * 10
        return t + (cn2int(b) if b else 0)
    return d.get(s, 0)


def parse_toc(lines):
    """总目 74 条 → [{no, juanstr, bu, title, short}]"""
    toc = []
    for i in range(2, 76):
        m = re.match(r"^卷([%s]+)\s+(.+)$" % CN, lines[i].strip())
        if not m:
            continue
        num = cn2int(m.group(1))
        title = m.group(2).strip()
        # 部类：本纪/传/考/世家/附录
        if "本纪" in title:
            bu = "本纪"
        elif "世家" in title:
            bu = "世家"
        elif "考" in title:
            bu = "考"
        elif "附录" in title:
            bu = "附录"
        else:
            bu = "传"
        toc.append({"no": num, "juanstr": "卷" + m.group(1),
                    "bu": bu, "title": title, "short": title})
    return toc


def clean_paras(raw):
    """段级清洗：剥书口前缀、切分段中「呜呼」论赞。"""
    out = []
    for p in raw:
        # 剥段首「新五代史·传/本纪/世家/考/附录」书口前缀（3处）
        p = re.sub(r"^新五代史·(传|本纪|世家|考|附录)", "", p)
        if not p:
            continue
        # 段中「呜呼」切成独立论赞段（呜呼前为前段，呜呼起新段）
        # 仅切非段首者；段首呜呼保持独立段
        parts = re.split(r"(?<!^)(?=呜呼)", p)
        for seg in parts:
            seg = seg.strip()
            if seg:
                out.append(seg)
    return out


def parse_body(lines, toc):
    """正文按卷首切分 → {no: [段...]}；卷首用总目顺序对齐。"""
    # 正文区：行77起，到附录标记止
    end = len(lines)
    for i in range(77, len(lines)):
        if APPENDIX_MARK in lines[i].strip():
            end = i
            break
    # 顶格短行 = 卷首（74个，按序对齐总目）
    heads = []
    for i in range(77, end):
        l = lines[i]
        if l.strip() and not l.startswith("　") and len(l.strip()) < 24:
            heads.append(i)
    assert len(heads) == TOTAL, "正文卷首数 %d ≠ %d" % (len(heads), TOTAL)
    bodies = {}
    for k, start in enumerate(heads):
        stop = heads[k + 1] if k + 1 < len(heads) else end
        paras = []
        for l in lines[start + 1:stop]:
            if l.startswith("　　"):
                p = l.strip()
                if p:
                    paras.append(p)
        bodies[k + 1] = clean_paras(paras)
    return bodies


def main():
    lines = open(SRC, encoding="utf-8-sig").read().splitlines()
    toc = parse_toc(lines)
    assert len(toc) == TOTAL, "总目 %d ≠ %d" % (len(toc), TOTAL)
    bodies = parse_body(lines, toc)
    vols = []
    for t in toc:
        v = dict(t)
        v["paras"] = bodies.get(t["no"], [])
        v["src"] = "dian"
        vols.append(v)
    json.dump(vols, open(os.path.join(HERE, "vols.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    import re as _re
    han = len(_re.findall(r"[\u4e00-\u9fff]", "".join(p for v in vols for p in v["paras"])))
    wu = sum(p.count("呜呼") for v in vols for p in v["paras"])
    print("卷数", len(vols), "汉字", han, "呜呼论赞", wu)
    print("部类分布", {b: sum(1 for v in vols if v["bu"] == b)
                   for b in ["本纪", "传", "考", "世家", "附录"]})
    for no in [1, 36, 58, 74]:
        v = vols[no - 1]
        print("卷%d %s [%s] 段%d 首段:%s" %
              (no, v["title"], v["bu"], len(v["paras"]),
               repr(v["paras"][0][:40]) if v["paras"] else "EMPTY"))


if __name__ == "__main__":
    main()
