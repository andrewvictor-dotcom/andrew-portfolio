# turn the Thread artifact build into the live site's index.html (Vercel + Supabase + Gemini Zizo)
import re,sys,json,html
src,live,out=sys.argv[1],sys.argv[2],sys.argv[3]
t=open(src).read();L=open(live).read()
la=re.search(r'<script type="text/plain" id="app">(.*?)</script>',L,re.S).group(1)
m=re.search(r'<script id="app">(.*?)</script>',t,re.S);ta=m.group(1)
# 1. Zizo answers come from the site's own server (Gemini) instead of the Claude preview runtime
old="if(window.claude&&window.claude.use){window.claude.use('sample').then(function(f){ag.fn=f||null;if(ag.open)renderAgent()},function(){ag.fn=null})}else ag.fn=null;"
assert old in ta;ta=ta.replace(old,"ag.fn=zizoServer;")
# 2. editing: owner login + publish to Supabase (taken from the current live site)
web=la[la.index('/* ---------- web: owner login'):la.index('/* ---------- boot')]
web=web.replace("sb.from('site').upsert({id:'main',data:state,","sb.from('site').upsert({id:'main',data:thLockedCopy(state),")
old="if(typeof v==='string'&&/^data:image\\//.test(v))"
assert old in web or 'application\\/pdf|text' in web,'up'
web=web.replace(old,"if(typeof v==='string'&&/^data:(image\\/|application\\/pdf|text\\/markdown)/.test(v))")
web=web.replace(".replace('svg+xml','svg');",".replace('svg+xml','svg').replace('markdown','md');")
assert "replace('markdown','md')" in web
assert 'thLockedCopy(state)' in web
def fn(code,name):
    i=code.index('function '+name+'(');k=code.index('{',i);d=0;q=None;e=False
    for x in range(k,len(code)):
        c=code[x]
        if q:
            if e:e=False
            elif c=='\\':e=True
            elif c==q:q=None
            continue
        if c in '\'"':q=c
        elif c=='{':d+=1
        elif c=='}':
            d-=1
            if d==0:return code[i:x+1]
lp=fn(la,'publish');tp=fn(ta,'publish')
print(len(lp),len(tp))
ta=ta.replace(tp,lp)
E="'Publishing failed. Your edits are kept here, try again.'"
if 'Publishing failed: ' not in ta:
  assert E in ta
ta=ta.replace(E,"'Publishing failed: '+m.slice(0,140)+'. Your edits are kept here. Send this message to Claude if it keeps happening.'")
if "console.error('publish failed'" not in ta:ta=ta.replace("var m=String(err&&(err.message||err.error)||err);","var m=String(err&&(err.message||err.error)||err);try{console.error('publish failed',err)}catch(_){}")
G="var pb=$('#pubBtn');if(!admin.can)return;"
assert G in ta
if 'Nothing new to publish: the live' not in ta:ta=ta.replace(G,G+"if(!admin.dirty){toast('Nothing new to publish: the live site already shows everything. Change something in the editor first, then publish.');return}")
ta=ta.replace('/* ---------- boot ----------',web+'/* ---------- boot ----------',1)
ta=ta.replace("if(/^#p-[a-z0-9-]+$/.test(location.hash)){var hid=location.hash.slice(3);setTimeout(function(){openCaseQuiet(hid)},60)}\n(function(){","if(/^#p-[a-z0-9-]+$/.test(location.hash)){var hid=location.hash.slice(3);setTimeout(function(){openCaseQuiet(hid)},60)}\nownerBoot();\n(function(){",1)
assert 'ownerBoot();' in ta
t=t[:m.start()]+'<script>window.SITE='+json.dumps({'url':'https://cegbdtgmhgsngfrstigc.supabase.co','key':'sb_publishable_Eccdsxg6cOV1P690TKmdEg_7fmbbkck','owner':'andrw.victor2@gmail.com'})+';</script>\n<script type="text/plain" id="app">'+ta+'</script>\n<script>'+re.search(r'<script>(\(function\(\)\{var S=window\.SITE.*?)</script>',L,re.S).group(1)+'</script>'+t[m.end():]
# 3. head: title, description, sharing preview, icon
st=json.loads(re.search(r'id="state">(.*?)</script>',t,re.S).group(1).replace('<\\/','</'))
P=st['profile'];title=P['name']+' · '+P['role'];desc=P['lede'];B='https://andrew-portfolio-lemon.vercel.app'
fav="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23D9643C'/%3E%3Ctext x='32' y='42' font-family='Arial,sans-serif' font-weight='800' font-size='26' text-anchor='middle' fill='%23fff'%3EAV%3C/text%3E%3C/svg%3E"
head=f'''<meta name="description" content="{html.escape(desc)}">
<meta property="og:type" content="website"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:image" content="{B}/og-2026.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#121214"><link rel="icon" href="{fav}"><link rel="preconnect" href="https://cegbdtgmhgsngfrstigc.supabase.co" crossorigin>
'''
t=re.sub(r'<title>[^<]*</title>','<title>'+html.escape(title)+'</title>\n'+head.replace('\\','\\\\'),t,count=1)
ROW='thread'
t=t.replace("site?id=eq.main&","site?id=eq."+ROW+"&").replace("upsert({id:'main',","upsert({id:'"+ROW+"',")
assert t.count('eq.'+ROW)==1 and t.count("{id:'"+ROW+"'")==1
# 4. one-time content migration on top of the published row: add new projects from this build, apply the agreed order once
OLD="function go(d){if(done)return;done=true;if(d&&d.profile)"
MIG=r'''function mig(d){try{var e=JSON.parse(document.getElementById('state').textContent),P=d.projects||[];(e.projects||[]).forEach(function(o){if(o.page&&!P.some(function(p){return p.id===o.id}))P.push(o)});if(!d.mig1){P.forEach(function(p){if(p.id==='workspace-enhancements')p.hidden=true});var ord=['tryout','onboarding','qarar-hiring-dashboard','steel-construction-tool','chatbot-vs-ai-agent'];P=P.map(function(p,i){return [p,i]}).sort(function(a,b){var x=ord.indexOf(a[0].id),y=ord.indexOf(b[0].id);x=x<0?99:x;y=y<0?99:y;return x-y||a[1]-b[1]}).map(function(a){return a[0]});d.mig1=1}d.projects=P;if(!d.mig2){d.testimonials=d.testimonials||[];if(!d.testimonials.some(function(t){return t.name==='Mina Lucas'}))d.testimonials.unshift({"name": "Mina Lucas", "role": "Senior Product Designer at NICE ONE", "photo": "", "quote": "Andrew is not only great at visual design and turning ideas into real solutions, but also takes strong ownership of the entire design process. He puts effort into understanding business needs, researching user problems, and finding the right balance between both. He also makes sure to test his solutions to see if they actually work and solve real problems. I highly recommend Andrew to anyone looking for a designer who cares about solving real user problems, not just creating good-looking designs."});d.mig2=1}}catch(_){}return d}'''+'\n'
if 'function mig(d)' in t:
  a_=t.index('function mig(d)');b_=t.index('function go(d)',a_);t=t[:a_]+MIG+t[b_:]
else:
  assert t.count(OLD)==1
  t=t.replace(OLD,MIG+"function go(d){if(done)return;done=true;if(d&&d.profile)d=mig(d);if(d&&d.profile)")
open(out,'w').write(t);json.dump(st,open(out+'.content.json','w'),ensure_ascii=False)
print('web build',round(len(t)/1024),'KB')
