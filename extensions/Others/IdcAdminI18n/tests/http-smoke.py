"""Read-only HTTP checks. Private fixture and session contents are never logged."""
import html
import http.cookiejar
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

BASE = 'https://pve-test.jiang.li'
fixture = json.load(sys.stdin) if os.environ.get('IDCPVE_HTTP_FIXTURE_STDIN')=='1' else json.loads((pathlib.Path.home()/'.codex/idcpve-site-fixture-20261119.json').read_text(encoding='utf-8-sig'))
results = {}

def client():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

def get(op, path):
    for attempt in range(3):
        try:
            with op.open(BASE+path, timeout=45) as r:
                return r.status, r.geturl(), r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.geturl(), ''
        except urllib.error.URLError:
            if attempt==2:
                raise
            time.sleep(0.3)

def component(body, name):
    for raw in re.findall(r'wire:snapshot="([^"]*)"', body):
        snap = html.unescape(raw)
        if json.loads(snap)['memo']['name'] == name:
            return snap
    raise RuntimeError('Expected Livewire component missing: '+name)

def update(op, body, name, updates, calls, referer):
    csrf = re.search(r'<meta\s+name="csrf-token"\s+content="([^"]+)"', body)
    if not csrf:
        raise RuntimeError('CSRF metadata missing')
    payload = {'_token':html.unescape(csrf[1]),'components':[{'snapshot':component(body,name),'updates':updates,'calls':calls}]}
    config = re.search(r'livewireScriptConfig\s*=\s*(\{.*?\});', body)
    endpoint = json.loads(config[1])['uri'] if config else BASE+'/paymenter/update'
    assert endpoint.startswith(BASE+'/')
    req = urllib.request.Request(endpoint,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Accept':'application/json','X-Livewire':'true','Referer':BASE+referer})
    with op.open(req, timeout=45) as r:
        out = json.load(r)
    return out['components'][0]

def logout(op):
    _, _, body = get(op,'/dashboard')
    update(op,body,'auth.logout',{},[{'path':'','method':'logout','params':[]}],'/dashboard')


from html.parser import HTMLParser
class Visible(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth=0; self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in ['script','style']: self.depth+=1
    def handle_endtag(self,tag):
        if tag in ['script','style']: self.depth=max(0,self.depth-1)
    def handle_data(self,data):
        if not self.depth: self.parts.append(data)
def text_of(body):
    p=Visible();p.feed(body);return ' '.join(p.parts)
op=client()
_,_,body=get(op,'/login')
reply=update(op,body,'auth.login',{'email':fixture['admin']['email'],'password':fixture['admin']['password']},[{'path':'','method':'submit','params':[]}],'/login')
assert reply.get('effects',{}).get('redirect'), 'Login not confirmed'
results={}
try:
    for path in ['/admin/settings','/admin/updates','/idcpve/operations']:
        status,_,body=get(op,path);t=text_of(body)
        results[path]={'status':status,'default_label_cn':'\u9ed8\u8ba4\u8bed\u8a00' in t,'allowed_label_cn':'\u53ef\u9009\u8bed\u8a00' in t,'raw_default_label':'Default Language' in t,'settings_nav_cn':'\u8bbe\u7f6e' in t,'updates_cn':'\u6700\u65b0\u7248\u672c' in t,'remaining_terms':[k for k in ['Default Language','Allowed Languages','Check for updates','Config Option','Coupon','Currency','Custom Property','Settings','Updates','Extensions','Gateway','Server','System','Other'] if re.search(r'(?<![A-Za-z])'+re.escape(k)+r'(?![A-Za-z])',t)]}
        assert status==200, 'Admin page unavailable: '+path
    if os.environ.get('IDCPVE_EXPECT_LOCALE')=='en':
        assert results['/admin/settings']['raw_default_label']
        assert not results['/admin/settings']['default_label_cn']
        assert 'Check for updates' in results['/admin/updates']['remaining_terms']
    else:
        assert results['/admin/settings']['default_label_cn'] and results['/admin/settings']['allowed_label_cn']
        assert not results['/admin/settings']['raw_default_label']
        assert results['/admin/updates']['updates_cn']
finally:
    logout(op)
print(json.dumps(results,ensure_ascii=True))
