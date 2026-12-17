from pathlib import Path as P
import subprocess as sp,shutil,tempfile,json,os,urllib.request as u,urllib.parse as parse,urllib.error as err,http.cookiejar,secrets,re,time
with tempfile.TemporaryDirectory() as dst:
 shutil.copytree('public',dst+'/public');shutil.copy('catalog.json',dst)
 pw=secrets.token_hex(12)
 h=sp.check_output(['php','-r','echo password_hash(stream_get_contents(STDIN),PASSWORD_DEFAULT);'],input=pw.encode()).decode()
 proc=sp.Popen(['php','-S','127.0.0.1:18874','-t','public'],cwd=dst,env=dict(os.environ,STUDIO_HASH=h),stderr=sp.DEVNULL)
 try:
  time.sleep(.5)
  url='http://127.0.0.1:18874/endpoint.php';agent=u.build_opener(u.HTTPCookieProcessor(http.cookiejar.CookieJar()))
  def send(data,code=200):
   try:
    res=agent.open(u.Request(url,json.dumps(data).encode(),{'Content-Type':'application/json','X-Studio':'demo'}));assert res.status==code;return json.load(res)
   except err.HTTPError as e:assert e.code==code,(data,e.code)
  for shop,v in json.load(open('catalog.json')).items():
   if shop.startswith('10'):continue
   d=dict(shop=shop,lines=[dict(i=0,v=0,q=2)],ship=0,total=1);assert send(d)['total']==v[0][1]*2
   d['lines'][0]['q']=-1;send(d,422);print(shop,'OK')
  d=dict(shop='10-PineLatitude',i=0,guests=2,arrival='2030-12-10',departure='2030-12-12',extras=[1])
  r=send(d);assert r['total']==382;send(d,409);send(dict(d,guests=9),422)
  get=lambda:agent.open(url).read().decode()
  tok=lambda:re.search('name=token value="(.*?)"',get())[1]
  post=lambda **kw:agent.open(url,parse.urlencode(kw).encode()).read().decode()
  assert r['ref'] not in get();assert r['ref'] in post(token=tok(),password=pw)
  post(token=tok(),stage='Cancelled',id=r['ref']);send(d)
  assert r['ref'] not in post(token=tok(),logout=1)
  print('Pine, session, admin, cancellation OK')
 finally:proc.terminate();proc.wait()
