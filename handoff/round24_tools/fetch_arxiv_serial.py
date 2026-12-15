"""Fetch one arXiv resource with a shared Windows lock and a request cooldown."""

import argparse
import msvcrt
from pathlib import Path
import sys
import time
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('url')
    args = parser.parse_args()
    url = urlsplit(args.url)
    if url.scheme != 'https' or url.netloc not in {'arxiv.org', 'export.arxiv.org'}:
        parser.error('Use an HTTPS URL on arxiv.org or export.arxiv.org.')
    lock_path = Path(__file__).resolve().parents[1] / 'checks/r24_read/codex_logs/arxiv.lock'
    lock_path.touch(exist_ok=True)
    with lock_path.open('r+b') as lock:
        while True:
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                time.sleep(0.25)
        try:
            request = Request(args.url, headers={'User-Agent': 'XAI-Survey-R24/1.0'})
            with build_opener(NoRedirect()).open(request, timeout=40) as response:
                sys.stdout.buffer.write(response.read())
        finally:
            time.sleep(3)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == '__main__':
    main()
