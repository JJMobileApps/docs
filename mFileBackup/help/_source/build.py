"""Build the offline, language-separated mFileBackup guide without dependencies."""
import html
import json
import re
import unicodedata
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
LANGUAGES={'ko':'한국어','en':'English','ja':'日本語','zh-Hans':'简体中文','zh-Hant':'繁體中文','es':'Español','pt-BR':'Português (Brasil)','fr':'Français','de':'Deutsch','ru':'Русский','id':'Bahasa Indonesia','hi':'हिन्दी'}
PAGES=json.loads((HERE/'structure.json').read_text(encoding='utf-8'))
EN=json.loads((HERE/'content.en.json').read_text(encoding='utf-8'))
def esc(value):return html.escape(str(value),quote=True)
def paragraphs(keys,t):return ''.join('<p>'+esc(t[key])+'</p>' for key in keys)

def lines(value,width):
    def length(s):return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 0 if unicodedata.combining(c) else 1 for c in s)
    # Wrap CJK at character boundaries; keep words intact in other scripts.
    tokens=list(value) if any('\u3400'<=c<='\u9fff' or '\u3040'<=c<='\u30ff' for c in value) else re.findall(r'\S+\s*',value)
    result=[];current=''
    for word in tokens:
        if current and length(current+word)>width:result.append(current.strip());current=''
        current+=word
    if current:result.append(current.strip())
    return result

def diagram(section,t,path,narrow=False):
    width=420 if narrow else 1020
    wrapped=[lines(t[step['title']],25 if narrow else 23) for step in section['steps']]
    cardheight=max(132,56+32*max(map(len,wrapped)))
    height=(cardheight+28)*3+16 if narrow else cardheight+48
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',f'<title id="title">{esc(t[section["title"]])}</title>',f'<desc id="desc">{esc(t["ui.figureNote"])}</desc>',f'<rect width="{width}" height="{height}" rx="20" fill="#f0f5fa"/>']
    for i,step in enumerate(section['steps']):
        x=18 if narrow else 18+i*336;y=14+i*(cardheight+28) if narrow else 24
        cw=384 if narrow else 312
        svg.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{cardheight}" rx="14" fill="white" stroke="#c4d5e5"/>')
        svg.append(f'<circle cx="{x+35}" cy="{y+34}" r="18" fill="#165c78"/><text x="{x+35}" y="{y+41}" text-anchor="middle" fill="white" font-family="sans-serif" font-size="21" font-weight="700">{i+1}</text>')
        svg.append(f'<text fill="#12344a" font-family="system-ui, sans-serif" font-size="22" font-weight="650">')
        for line,value in enumerate(wrapped[i]):svg.append(f'<tspan x="{x+22}" y="{y+77+line*32}">{esc(value)}</tspan>')
        svg.append('</text>')
        if i<2:
            if narrow:svg.append(f'<path d="M210 {y+cardheight+5}v16m-6-6 6 6 6-6" stroke="#165c78" stroke-width="2" fill="none"/>')
            else:svg.append(f'<path d="M{x+cw+4} {y+cardheight/2}h15m-5-6 6 6-6 6" stroke="#165c78" stroke-width="2" fill="none"/>')
    svg.append('</svg>');path.write_text(''.join(svg),encoding='utf-8')

def alternatives(slug,prefix='../'):
    return ''.join(f'<link rel="alternate" hreflang="{lang}" href="{prefix}{lang}/{slug}.html">' for lang in LANGUAGES)

def render(lang,t,page,index):
    slug=page['slug'];title=t[page['title']]
    nav=''.join(f'<a href="{p["slug"]}.html"'+(' aria-current="page"' if p==page else '')+'>'+esc(t[p['title']])+'</a>' for p in PAGES)
    languageoptions=''.join(f'<option value="../{key}/{slug}.html" lang="{key}"'+(' selected' if key==lang else '')+'>'+esc(name)+'</option>' for key,name in LANGUAGES.items())
    langlinks=''.join(f'<a lang="{key}" hreflang="{key}" href="../{key}/{slug}.html">{esc(name)}</a>' for key,name in LANGUAGES.items())
    toc=''.join(f'<a href="#{s["id"]}">{esc(t[s["title"]])}</a>' for s in page['sections'])
    sections=[]
    for s in page['sections']:
        body=paragraphs(s['paragraphs'],t)
        if s.get('figure'):
            name=s['figure']
            for mobile in [False,True]:diagram(s,t,ROOT/lang/'img'/(name+('-mobile' if mobile else '')+'.svg'),mobile)
            body+=f'<figure><picture><source media="(max-width: 600px)" srcset="img/{name}-mobile.svg"><img src="img/{name}.svg" alt="{esc(t[s["title"]])}" loading="lazy"></picture><figcaption>{esc(t["ui.figureNote"])}</figcaption></figure>'
        if s['steps']:
            body+='<ol class="steps">'+''.join(f'<li><h3>{esc(t[st["title"]])}</h3><p>{esc(t[st["body"]])}</p></li>' for st in s['steps'])+'</ol>'
        if s['rows']:
            body+='<div class="table-scroll" tabindex="0" role="region" aria-label="'+esc(t[s['title']])+'"><table><thead><tr><th scope="col">'+esc(t['ui.field'])+'</th><th scope="col">'+esc(t['ui.meaning'])+'</th></tr></thead><tbody>'+''.join('<tr><th scope="row">'+esc(t[a])+'</th><td>'+esc(t[b])+'</td></tr>' for a,b in s['rows'])+'</tbody></table></div>'
        if s['notes']:body+='<aside class="notice"><h3>'+esc(t['ui.warning'])+'</h3>'+paragraphs(s['notes'],t)+'</aside>'
        sections.append(f'<section id="{s["id"]}" aria-labelledby="heading-{s["id"]}"><h2 id="heading-{s["id"]}">{esc(t[s["title"]])}</h2>{body}</section>')
    related=''
    if index==0:
        related='<div class="guide-grid">'+''.join(f'<a class="guide-card" href="{p["slug"]}.html"><strong>{esc(t[p["title"]])}</strong><span>{esc(t[p["lead"]])}</span></a>' for p in PAGES[1:])+'</div>'
    before=PAGES[index-1] if index else None;after=PAGES[index+1] if index+1<len(PAGES) else None
    pager='<nav class="pager" aria-label="'+esc(t['ui.menu'])+'">'
    for p,label in [(before,'ui.previous'),(after,'ui.next')]:
        if p:pager+=f'<a href="{p["slug"]}.html"><small>{esc(t[label])}</small><strong>{esc(t[p["title"]])}</strong></a>'
    pager+='</nav>'
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{esc(t[page['lead']])}"><meta name="color-scheme" content="light"><title>{esc(title)} · mFileBackup</title>{alternatives(slug)}<link rel="stylesheet" href="../assets/guide.css"><script src="../assets/guide.js" defer></script></head>
<body id="top"><a class="skip" href="#content">{esc(t['ui.skip'])}</a>
<header class="site-header"><a class="brand" href="index.html"><span class="brand-icon" aria-hidden="true">m</span><span>mFileBackup<small>{esc(t['ui.help'])}</small></span></a><div class="language-control"><label for="language">{esc(t['ui.language'])}</label><select id="language">{languageoptions}</select><details class="language-fallback"><summary>{esc(t['ui.allLanguages'])}</summary><div>{langlinks}</div></details></div></header>
<div class="layout"><aside class="sidebar"><nav aria-label="{esc(t['ui.contents'])}"><p class="nav-heading">{esc(t['ui.contents'])}</p>{nav}</nav></aside>
<main id="content"><div class="page-heading"><p class="eyebrow">mFileBackup / {esc(t['ui.help'])}</p><h1>{esc(title)}</h1><p class="lead">{esc(t[page['lead']])}</p><p class="updated">{esc(t['ui.updated'])}</p></div><details class="page-toc" open><summary>{esc(t['ui.onPage'])}</summary><nav aria-label="{esc(t['ui.onPage'])}">{toc}</nav></details>{''.join(sections)}{related}{pager}<footer><p>{esc(t['ui.footer'])}</p><a href="#top">{esc(t['ui.top'])} ↑</a></footer></main></div></body></html>'''

def root_index():
    cards=''.join(f'<a class="language-card" href="{lang}/index.html" lang="{lang}" hreflang="{lang}"><strong>{esc(name)}</strong><span>{esc(json.loads((HERE/("content."+lang+".json")).read_text(encoding="utf-8"))["ui.help"])}</span><b aria-hidden="true">→</b></a>' for lang,name in LANGUAGES.items())
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="mFileBackup user guides in twelve languages"><title>mFileBackup · User guides / 사용 설명서</title>{alternatives('index',prefix='')}<link rel="stylesheet" href="assets/guide.css"></head><body><main class="language-home"><a class="brand" href="index.html"><span class="brand-icon" aria-hidden="true">m</span><span>mFileBackup<small>User guides</small></span></a><h1>Choose your language<br><span lang="ko">언어를 선택하세요</span></h1><p class="lead">Set up your server. Back up your files. Keep access under control.</p><p class="lead" lang="ko">서버 준비부터 백업·갤러리·클라우드·공유까지 안내합니다.</p><nav class="language-grid" aria-label="Languages">{cards}</nav></main></body></html>'''

def legacy(slug,lang):
    t=json.loads((HERE/('content.'+lang+'.json')).read_text(encoding='utf-8'));url=lang+'/'+slug+'.html'
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="0;url={url}"><title>mFileBackup</title><link rel="stylesheet" href="assets/guide.css"></head><body><main class="language-home"><h1>{esc(t["ui.legacy"])}</h1><a href="{url}">{esc(t["ui.continue"])}</a></main></body></html>'

def build():
    for lang in LANGUAGES:
        file=HERE/('content.'+lang+'.json')
        t=json.loads(file.read_text(encoding='utf-8'))
        if t.keys()!=EN.keys():raise ValueError('Incomplete translation '+lang)
        (ROOT/lang/'img').mkdir(parents=True,exist_ok=True)
        for index,page in enumerate(PAGES):(ROOT/lang/(page['slug']+'.html')).write_text(render(lang,t,page,index),encoding='utf-8')
    (ROOT/'index.html').write_text(root_index(),encoding='utf-8')
    # Existing external links keep working; all canonical content lives in language folders.
    for p in PAGES:
        slug=p['slug']
        if slug!='index':(ROOT/(slug+'.html')).write_text(legacy(slug,'en'),encoding='utf-8')
        (ROOT/(slug+'-ko.html')).write_text(legacy(slug,'ko'),encoding='utf-8')
    print('Built',len(PAGES)*len(LANGUAGES),'guide pages and 216 localized workflow illustrations.')

if __name__=='__main__':build()
