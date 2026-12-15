"""Download full texts for the round-24 screened candidates into handoff/fulltext_cache/papers (user decision: add new full
texts to the cache; never overwrite existing files). arXiv HTML first (h2t.py), PDF fallback (pypdf). ~3 s between requests.
Usage: python -X utf8 fetch_r24.py"""
import os, sys, json, time, subprocess, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
P = ROOT + '/handoff/fulltext_cache/papers'
H2T = ROOT + '/handoff/round20_tools/h2t.py'
kept = json.load(open(ROOT + '/handoff/checks/r24_search/screen_kept.json', encoding='utf-8'))
ids = [k['id'] for k in sorted(kept, key=lambda k: (k['level'] != 'likely', k['id']))]
UA = {'User-Agent': 'Mozilla/5.0 (survey reading; low rate)'}
log = open(ROOT + '/handoff/checks/r24_search/fetch_log.tsv', 'a', encoding='utf-8')
for i, aid in enumerate(ids):
    txt = f'{P}/{aid}.txt'
    if os.path.exists(txt) and os.path.getsize(txt) > 5000:
        continue
    status = 'fail'
    try:
        data = urllib.request.urlopen(urllib.request.Request('https://arxiv.org/html/' + aid, headers=UA), timeout=90).read()
        if len(data) > 20000 and b'No HTML for' not in data[:5000]:
            if not os.path.exists(f'{P}/{aid}.html'):
                open(f'{P}/{aid}.html', 'wb').write(data)
            subprocess.run([sys.executable, '-I', H2T, f'{P}/{aid}.html', txt], capture_output=True)
            status = 'html'
    except Exception as e:
        status = 'html-err ' + str(e)[:60]
    if not (os.path.exists(txt) and os.path.getsize(txt) > 5000):
        try:
            time.sleep(3)
            data = urllib.request.urlopen(urllib.request.Request('https://arxiv.org/pdf/' + aid, headers=UA), timeout=120).read()
            pdf = f'{P}/{aid}.pdf'
            if not os.path.exists(pdf):
                open(pdf, 'wb').write(data)
            import pypdf
            r = pypdf.PdfReader(pdf)
            open(txt, 'w', encoding='utf-8').write('\n'.join((pg.extract_text() or '') for pg in r.pages))
            status = 'pdf'
        except Exception as e:
            status += ' | pdf-err ' + str(e)[:60]
    size = os.path.getsize(txt) if os.path.exists(txt) else 0
    log.write(f'{aid}\t{status}\t{size}\n'); log.flush()
    print(i + 1, len(ids), aid, status, size, flush=True)
    time.sleep(3.2)
print('done', len(ids))
