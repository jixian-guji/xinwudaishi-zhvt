"""下载维基文库《新五代史》74卷原始 wikitext。"""
import urllib.request, ssl, urllib.parse, os, time
ctx = ssl._create_unverified_context()
def raw(vol):
    title = urllib.parse.quote('新五代史/卷%02d' % vol)
    url = 'https://zh.wikisource.org/w/index.php?title=%s&action=raw' % title
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=40, context=ctx).read().decode('utf-8')
os.makedirs('wiki', exist_ok=True)
ok = fail = 0
for v in range(1, 75):
    fp = 'wiki/%02d.txt' % v
    if os.path.exists(fp) and os.path.getsize(fp) > 100:
        ok += 1; continue
    for attempt in range(4):
        try:
            t = raw(v)
            open(fp, 'w', encoding='utf-8').write(t)
            ok += 1
            break
        except Exception as e:
            if attempt == 3:
                fail += 1; print('FAIL', v, repr(e)[:50], flush=True)
            time.sleep(2)
    if v % 20 == 0: print('progress', v, flush=True)
print('done ok=%d fail=%d' % (ok, fail), flush=True)
