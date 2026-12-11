import re,json,sys
src,out=sys.argv[1],sys.argv[2]
h=open(src).read()
def rep(a,b):
    global h
    assert h.count(a)==1,(a[:70],h.count(a));h=h.replace(a,b)
# 1. openCase: a project with its own page opens it full-bleed under the case bar
rep("""Next project '+I.arrow+'</button>':'')+'</span></div><div class="wrap cs-in">';""",
    """Next project '+I.arrow+'</button>':'')+'</span></div><div class="wrap cs-in">';
  if(p.page){h+='</div><iframe class="th-cspage" src="'+esc(p.page)+'" title="'+esc(p.title)+' case study"></iframe></div>';}else{""")
rep("""  h+='</div></div></div>';
  var r=$('#csRoot');r.innerHTML=h;""","""  h+='</div></div></div>';
  }
  var r=$('#csRoot');r.innerHTML=h;if(p.page){var _c=$('#cs');_c.classList.add('th-pg');var _f=_c.querySelector('.th-cspage');if(_f)_f.addEventListener('load',function(){try{_f.contentWindow.addEventListener('keydown',function(e){if(e.key==='Escape'&&$('#cs'))closeCase()});if(!quiet)_f.contentWindow.focus()}catch(e){}})}""")
# 2. cover aspect
rep("var COVAR={'qarar-hiring-dashboard':800/460,","var COVAR={'onboarding':1440/1024,'qarar-hiring-dashboard':800/460,")
# 3. css
css=""".cs.th-pg{display:flex;flex-direction:column;overflow:hidden;overflow:clip;--canvas:#333335;--ink:#F5F4F1;--muted:#ADABA5;--line:rgba(245,244,241,.19);--line-soft:rgba(245,244,241,.11);color:#F5F4F1;color-scheme:dark}
.cs.th-pg .cs-bar{flex:none;background:#333335!important;border-bottom:1px solid rgba(245,244,241,.11)!important;color:#F5F4F1}
.cs.th-pg .cs-bar .back,.cs.th-pg .cs-bar .crumb,.cs.th-pg .cs-bar .btn{color:#F5F4F1}
.cs.th-pg .cs-bar .btn{border-color:rgba(245,244,241,.28);background:transparent}
.cs.th-pg .cs-bar .btn:hover{background:rgba(245,244,241,.08)}
.cs.th-pg .cs-in{display:none}
.cs.th-pg .th-csl{display:none}
.th-cspage{flex:1;display:block;width:100%;min-height:0;border:0;background:#333335}
"""
i=h.index('<style id="css">');e=h.index('</style>',i);h=h[:e]+css+h[e:]
# 4. state
m=re.search(r'(<script type="application/json" id="state">)(.*?)(</script>)',h,re.S)
st=json.loads(m.group(2).replace('<\\/','</'))
assert not any(p['id']=='onboarding' for p in st['projects'])
P={'id':'onboarding','type':'case','title':'Hulul Onboarding','client':'WideBot','year':'2026','tag':'AI onboarding','variant':'web','color':'#3D5A99',
 'cover':'media/5c3e404cae78.webp','coverStyle':'fill','eyebrow':'WIDEBOT · HULUL · AI ONBOARDING',
 'tagline':'Onboarding is not configuration. It is hiring.',
 'summary':'Six steps take a shop owner from a signup form to an AI agent answering real customers. Five of five test users finished in two minutes.',
 'intro':'Hulul had to grow from twenty workspaces to three thousand. Its onboarding only worked because a human closed the gaps by hand, and that does not multiply.',
 'tldr':{'problem':'New owners had no clear path from signup to a working agent. They skipped essential setup (handover, knowledge sources, channels), spent their trial working out how, and only succeeded when customer success helped by hand, which cannot grow 150×, from 20 to 3,000 workspaces.',
         'solution':'Configuration became hiring: six steps, each finishable in a single click. One screen for login and signup, a URL in and a business record out, then hire the agent, decide whether they wait or sell, and put them on the floor.',
         'result':'In a moderated usability test, 5 of 5 participants reached a working agent, in two minutes, with nobody needing help.'},
 'role':'End-to-end product design','industry':'Conversational AI · SaaS','duration':'','tools':'','problem':'','stages':[],'outcome':'',
 'metric':{'value':'5/5','label':'test users reached a working agent in 2 minutes'},
 'gallery':[],'galleryTitle':'','galleryNoun':'screen','hidden':False,'story':[],'anim':{},
 'page':'case/onboarding.html'}
idx=next(i for i,p in enumerate(st['projects']) if p['id']=='steel-construction-tool')+1
st['projects'].insert(idx,P)
js=json.dumps(st,ensure_ascii=False).replace('</','<\\/')
h=h[:m.start(2)]+js+h[m.end(2):]
open(out,'w').write(h);print('ok',[p['id'] for p in st['projects']])
