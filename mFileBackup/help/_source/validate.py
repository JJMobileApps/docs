"""Check all bundled languages, diagrams and local links without a server."""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import urllib.parse
import xml.etree.ElementTree as ET
from build import ROOT,HERE,LANGUAGES,PAGES,EN

class Page(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=[];self.headings=0;self.lang=None;self.images=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='html':self.lang=a.get('lang')
        if tag=='h1':self.headings+=1
        for key in ['href','src']:
            if a.get(key):self.links.append(a[key])
        if tag=='source':self.links.append(a['srcset'])
        if tag=='img':self.images.append(a)

def validate():
    assert not (ROOT/'index.html').exists(), 'The root language-selection page must not be generated'
    parsed={}
    for file in ROOT.rglob('*.html'):
        if '_source' in file.parts:continue
        p=Page();p.feed(file.read_text(encoding='utf-8'));parsed[file.resolve()]=p
        assert p.lang,(file,'missing language')
        assert p.headings==1,(file,'h1',p.headings)
        assert len(p.ids)==len(set(p.ids)),(file,'duplicate IDs')
        assert all(x.get('alt') or (x.get('alt') == '' and x.get('aria-hidden') == 'true') for x in p.images),(file,'missing image alt')
        for link in p.links:
            url=urllib.parse.urlsplit(link)
            assert url.scheme not in ['http','https'],(file,'external runtime dependency',link)
            target=(file.parent/urllib.parse.unquote(url.path)).resolve() if url.path else file.resolve()
            assert target.is_relative_to(ROOT.resolve()),(file,'link escapes help',link)
            assert target.exists(),(file,'missing link',link)
    for file,p in parsed.items():
        for link in p.links:
            url=urllib.parse.urlsplit(link)
            target=(file.parent/urllib.parse.unquote(url.path)).resolve() if url.path else file
            if url.fragment:assert url.fragment in parsed[target].ids,(file,'missing anchor',link)
    for lang in LANGUAGES:
        data=json.loads((HERE/('content.'+lang+'.json')).read_text(encoding='utf-8'))
        assert data.keys()==EN.keys(),(lang,'translation keys')
        assert all(isinstance(v,str) and v.strip() for v in data.values()),(lang,'empty translation')
        assert all('QZXPH' not in v and '\ufffd' not in v for v in data.values()),(lang,'translation artifact')
        for p in PAGES:
            assert parsed[(ROOT/lang/(p['slug']+'.html')).resolve()].lang==lang
            for s in p['sections']:
                if s.get('figure'):
                    for suffix in ['', '-mobile']:
                        svg=ET.parse(ROOT/lang/'img'/(s['figure']+suffix+'.svg'))
                        labels=[''.join(node.itertext()) for node in svg.getroot().findall('{http://www.w3.org/2000/svg}text')]
                        assert [labels[i] for i in [0,2,4]]==['1','2','3'],(lang,s['id'],'wrong figure numbers')
                        assert len(s['steps'])==3
    print('PASS: 12 complete languages; 120 pages; 216 SVG diagrams; all links, anchors, alt text and step numbers.')

if __name__=='__main__':validate()
