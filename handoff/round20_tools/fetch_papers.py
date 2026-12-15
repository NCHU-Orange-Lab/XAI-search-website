"""Download arXiv HTML for the 'likely' candidates in the given screen files and convert to text.
Skips ids already downloaded. Falls back to the PDF (text via pypdf if available) when no HTML version exists.
Usage: python fetch_papers.py <scratchpad> screen2.txt screen4.txt ...
Set the environment variable MAYBE=1 to also download candidates screened as "maybe" (round 20 read both pools)."""
import sys, os, re, time, subprocess, urllib.request
S = sys.argv[1]; P = os.path.join(S, 'papers'); os.makedirs(P, exist_ok=True)
ids = []
for f in sys.argv[2:]:
    for ln in open(os.path.join(S, 'search', f), encoding='utf-8'):
        p = ln.rstrip('\n').split('\t')
        if len(p) >= 4 and p[1].strip() in (('likely', 'maybe') if os.environ.get('MAYBE') else ('likely',)) and re.match(r'\d{4}\.\d{4,5}$', p[0].strip()):
            ids.append(p[0].strip())
UA = {'User-Agent': 'Mozilla/5.0 (survey reading; low rate)'}
log = open(os.path.join(S, 'search', 'fetch_log.tsv'), 'a', encoding='utf-8')
for i, aid in enumerate(ids):
    txt = os.path.join(P, aid + '.txt')
    if os.path.exists(txt) and os.path.getsize(txt) > 5000: continue
    status = 'fail'
    try:
        data = urllib.request.urlopen(urllib.request.Request('https://arxiv.org/html/' + aid, headers=UA), timeout=90).read()
        if len(data) > 20000 and b'No HTML for' not in data[:5000]:
            open(os.path.join(P, aid + '.html'), 'wb').write(data)
            subprocess.run([sys.executable, '-I', os.path.join(S, 'tools', 'h2t.py'), os.path.join(P, aid + '.html'), txt], capture_output=True)
            status = 'html'
    except Exception as e:
        status = 'html-err ' + str(e)[:60]
    if not (os.path.exists(txt) and os.path.getsize(txt) > 5000):
        try:
            time.sleep(3)
            data = urllib.request.urlopen(urllib.request.Request('https://arxiv.org/pdf/' + aid, headers=UA), timeout=120).read()
            pdf = os.path.join(P, aid + '.pdf'); open(pdf, 'wb').write(data)
            try:
                import pypdf
                r = pypdf.PdfReader(pdf)
                open(txt, 'w', encoding='utf-8').write('\n'.join((pg.extract_text() or '') for pg in r.pages))
                status = 'pdf'
            except Exception as e:
                status = 'pdf-noparse ' + str(e)[:60]
        except Exception as e:
            status += ' | pdf-err ' + str(e)[:60]
    size = os.path.getsize(txt) if os.path.exists(txt) else 0
    log.write(f'{aid}\t{status}\t{size}\n'); log.flush()
    print(i + 1, len(ids), aid, status, size, flush=True)
    time.sleep(3.2)
print('done', len(ids))
