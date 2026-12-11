# -*- coding: utf-8 -*-
"""底本 PUA 与维基校本对齐投票 → pua_align.json。

底本简体、维基繁体：底本转繁后与维基逐卷 difflib 对齐（标点归一），
PUA 位置取校本正字，多卷投票。生成 pua_align.json 供 gen_pua_map.py 消费。
"""
import json, re, os, difflib, collections, opencc

HERE = os.path.dirname(os.path.abspath(__file__))
CC_S2T = opencc.OpenCC('s2t')
PM = str.maketrans({
    '，': ',', '、': ',', '；': ',', '：': ':', '。': '.', '！': '.', '？': '.',
    '“': '「', '”': '」', '‘': '「', '’': '」', '《': '〈', '》': '〉',
    '（': '(', '）': ')', '　': '', ' ': '',
})


def norm(s):
    return ''.join(CC_S2T.convert(c) for c in s).translate(PM)


def clean_wiki(t):
    """维基 wikitext → 正文串（去模板/链接/标题/空行）。"""
    t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'\{\|\|.*?\|\}', '', t, flags=re.S)
    t = re.sub(r'<[^>]+>', '', t)
    t = t.replace('__TOC__', '')
    t = re.sub(r'\[\[([^\]|]*\|)?([^\]]*)\]\]', r'\2', t)
    t = t.replace("'''", '').replace("''", '')
    t = re.sub(r'^=+[^=]+=+\s*$', '', t, flags=re.M)
    return ''.join(x for x in t.split() if x)


def is_pua(c):
    return 0xE000 <= ord(c) <= 0xF8FF


def main():
    vols = json.load(open(os.path.join(HERE, 'vols.json'), encoding='utf-8'))
    votes = collections.defaultdict(collections.Counter)
    ctxs = collections.defaultdict(list)
    covered = set()
    for v in vols:
        fp = os.path.join(HERE, 'wiki', '%02d.txt' % v['no'])
        if not os.path.exists(fp):
            continue
        w = clean_wiki(open(fp, encoding='utf-8').read())
        b = norm(''.join(v['paras']))
        if not b or not w:
            continue
        sm = difflib.SequenceMatcher(None, b, w, autojunk=False)
        # base_idx -> wiki_idx
        mp = {}
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                for k in range(i1, i2):
                    mp[k] = k - i1 + j1
            elif tag in ('replace', 'delete'):
                for k in range(i1, i2):
                    j = j1 + (k - i1)
                    mp[k] = j if j < j2 else None
        for idx, ch in enumerate(b):
            if not is_pua(ch):
                continue
            covered.add(ord(ch))
            j = mp.get(idx)
            wc = w[j] if (j is not None and j < len(w)) else None
            if wc and not is_pua(wc) and ('\u4e00' <= wc <= '\u9fff' or wc == '□'):
                votes[ord(ch)][wc] += 1
                if len(ctxs[ord(ch)]) < 8:
                    ctxs[ord(ch)].append({
                        'juan': v['juanstr'], 'char': wc,
                        'base': b[max(0, idx-12):idx+13],
                        'wiki': w[max(0, j-12):j+13],
                    })
    out = []
    for code in sorted(votes):
        top = votes[code].most_common()
        out.append({
            'code': 'U+%04X' % code, 'n_vote': sum(votes[code].values()),
            'top': [[c, n] for c, n in top[:6]],
            'conf': 'high' if top[0][1] >= 3 and top[0][1] > sum(n for _, n in top[1:]) else 'low',
            'ctxs': ctxs[code],
        })
    json.dump(out, open(os.path.join(HERE, 'pua_align.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('覆盖码位', len(out), '/ 底本码位', len(covered))
    for r in out[:30]:
        print(r['code'], '票', r['n_vote'], r['conf'], r['top'][:4])


if __name__ == '__main__':
    main()
