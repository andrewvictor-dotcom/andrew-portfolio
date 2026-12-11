/* ---------- background music in the projects (lo-fi, original) ---------- */
(function(){
  var SRC='music/lofi-study.mp3',LOOP=26.666666666666668,VOL=.16,KEY='th-music-off';
  var ctx=null,gain=null,buf=null,node=null,loading=null,want=false,inZone=false,btn=null;
  var off=false;try{off=sessionStorage.getItem(KEY)==='1'}catch(e){}
  var AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
  function ensure(){if(ctx)return;ctx=new AC();gain=ctx.createGain();gain.gain.value=0;gain.connect(ctx.destination)}
  function load(){if(loading)return loading;ensure();loading=fetch(SRC).then(function(r){return r.arrayBuffer()}).then(function(a){return new Promise(function(ok,no){ctx.decodeAudioData(a,ok,no)})}).then(function(b){buf=b;return b});loading.catch(function(){loading=null});return loading}
  function start(){if(node||!buf)return;node=ctx.createBufferSource();node.buffer=buf;node.loop=true;node.loopStart=LOOP*.5;node.loopEnd=LOOP*1.5;node.connect(gain);node.start(0,LOOP*.5)}
  function ramp(v,s){if(!gain)return;var t=ctx.currentTime;gain.gain.cancelScheduledValues(t);gain.gain.setValueAtTime(gain.gain.value,t);gain.gain.linearRampToValueAtTime(v,t+s)}
  function sync(){
    want=!off&&(inZone||!!document.getElementById('cs'))&&!document.hidden;
    if(btn){btn.classList.toggle('on',inZone||!!document.getElementById('cs'));btn.setAttribute('aria-pressed',off?'false':'true');btn.classList.toggle('muted',off);btn.querySelector('b').textContent=off?'Music off':'Music on'}
    if(!want){ramp(0,1.2);return}
    load().then(function(){if(!want)return;start();if(ctx.state!=='running'){ctx.resume().catch(function(){})}ramp(VOL,2.5)});
  }
  function gesture(){if(ctx&&ctx.state!=='running'&&want){ctx.resume().then(function(){ramp(VOL,2.5)}).catch(function(){})}}
  ['pointerdown','keydown','touchend','click'].forEach(function(e){addEventListener(e,gesture,true)});
  function zone(){var els=document.querySelectorAll('#work,.th-proj'),h=innerHeight,z=false;for(var i=0;i<els.length;i++){var r=els[i].getBoundingClientRect();if(r.top<h*.6&&r.bottom>h*.4){z=true;break}}var c=!!document.getElementById('cs');if(z!==inZone||c!==zone.c){inZone=z;zone.c=c;sync()}}
  function mk(){btn=document.createElement('button');btn.type='button';btn.className='th-music';btn.setAttribute('aria-label','Background music');btn.innerHTML='<span class="eq" aria-hidden="true"><i></i><i></i><i></i></span><b>Music on</b>';
    btn.addEventListener('click',function(e){e.stopPropagation();off=!off;try{sessionStorage.setItem(KEY,off?'1':'0')}catch(x){}if(!off){ensure();ctx.resume().catch(function(){})}sync()});document.body.appendChild(btn)}
  function boot(){mk();zone();addEventListener('scroll',zone,{passive:true});addEventListener('resize',zone);document.addEventListener('scroll',zone,{passive:true,capture:true});document.addEventListener('visibilitychange',sync);setInterval(zone,700)}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
