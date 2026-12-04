"""Translate the reviewed English source. Only public guide prose is sent.

Translations are cached per language; Korean is maintained by hand.
Run from any directory: python <help>/_source/translate.py
"""
import concurrent.futures
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE=Path(__file__).resolve().parent
TARGETS={'ja':'ja','zh-Hans':'zh-CN','zh-Hant':'zh-TW','es':'es','pt-BR':'pt','fr':'fr','de':'de','ru':'ru','id':'id','hi':'hi'}
TOKEN=re.compile(r'https?://[^\s]+|\b(?:mFileBackup|Gallery|Cloud|Connect|Upload|Overwrite|Rename|Skip|Copy here|Move here|Copy|Move|Auto Backup|Simple Upload|Simple Download|Shared With Me|Web Shortcut Links|Read-only|Premium|HTTP|HTTPS|Android|Wi-Fi|ZIP|Last day|Clear|Trash|localhost|127\.0\.0\.1|8080|accessCode)\b')

def request(text,target):
    query=urllib.parse.urlencode({'client':'gtx','sl':'en','tl':target,'dt':'t','q':text})
    for attempt in range(5):
        try:
            req=urllib.request.Request('https://translate.googleapis.com/translate_a/single?'+query,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req,timeout=40) as response:data=json.load(response)
            return ''.join(part[0] for part in data[0] if part[0])
        except Exception:
            if attempt==4:raise
            time.sleep(1+attempt)

def translate(items,target):
    # Protect identifiers, not UI names: interface terminology is localized too.
    protected=[]
    pattern=re.compile(r'https?://[^\s]+|\b(?:mFileBackup|HTTP|HTTPS|Android|Wi-Fi|ZIP|Premium|localhost|127\.0\.0\.1|8080|accessCode)\b')
    for source in items:
        tokens=[]
        def protect(m):tokens.append(m[0]);return ' QZXPH%04dXZQ '%(len(tokens)-1)
        protected.append((pattern.sub(protect,source),tokens))
    combined='\n'.join('[%d]\n%s'%(900000+i,p[0]) for i,p in enumerate(protected))
    translated=request(combined,target)
    parts=re.split(r'\[\s*(9\d{5})\s*\]',translated)
    mapped={int(parts[i])-900000:parts[i+1] for i in range(1,len(parts)-1,2)}
    result=[]
    for i,(source,tokens) in enumerate(protected):
        value=mapped.get(i) or request(source,target)
        for index,token in enumerate(tokens):
            marker='QZXPH%04dXZQ'%index
            value,count=re.subn(r'\s*'.join(re.escape(c) for c in marker),lambda _:token,value,flags=re.I)
            if count!=1:raise ValueError('Damaged token '+target+' '+marker)
        result.append(value.strip())
    return result

def language(item):
    lang,target=item;en=json.loads((HERE/'content.en.json').read_text(encoding='utf-8'))
    file=HERE/('content.'+lang+'.json');cachefile=HERE/('.cache.'+lang+'.json')
    cache=json.loads(cachefile.read_text(encoding='utf-8')) if cachefile.exists() else {}
    missing=list(dict.fromkeys(value for value in en.values() if value not in cache))
    batches=[];batch=[];size=0
    for value in missing:
        if batch and size+len(value)>3000:batches.append(batch);batch=[];size=0
        batch.append(value);size+=len(value)
    if batch:batches.append(batch)
    for i,batch in enumerate(batches):
        cache.update(zip(batch,translate(batch,target)))
        cachefile.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf-8')
        print(lang,str(i+1)+'/'+str(len(batches)),flush=True)
    file.write_text(json.dumps({key:cache[value] for key,value in en.items()},ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:list(executor.map(language,TARGETS.items()))
