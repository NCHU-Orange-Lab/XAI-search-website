"""Convert an arXiv HTML (LaTeXML) page to plain text with table rows kept on one line.
Usage: python -I h2t.py in.html out.txt"""
import sys, re, html
from html.parser import HTMLParser

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []; self.skip = 0; self.in_math = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style', 'nav', 'header', 'footer'): self.skip += 1
        if tag == 'math':
            self.in_math += 1
            alt = a.get('alttext')
            if alt and not self.skip: self.out.append(' $' + alt + '$ ')
        if tag in ('p', 'div', 'section', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'tr', 'figcaption', 'caption', 'br', 'table'):
            self.out.append('\n')
        if tag in ('td', 'th'): self.out.append(' | ')
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'): self.out.append('## ')
    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'nav', 'header', 'footer') and self.skip: self.skip -= 1
        if tag == 'math' and self.in_math: self.in_math -= 1
        if tag in ('p', 'div', 'section', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'tr', 'figcaption', 'caption', 'table'):
            self.out.append('\n')
    def handle_data(self, d):
        if self.skip or self.in_math: return
        self.out.append(d)

p = P(); p.feed(open(sys.argv[1], encoding='utf-8', errors='replace').read())
t = ''.join(p.out)
t = re.sub(r'[ \t\r\f\v]+', ' ', t)
t = re.sub(r'\n\s*\n+', '\n', t)
open(sys.argv[2], 'w', encoding='utf-8').write(t)
print(sys.argv[2], len(t))
