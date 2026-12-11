/* ---------- notes book: paper sound, page bend, click / tap / arrow keys to turn ---------- */
(function(){
  var KEY='th-music-off',ctx=null,noise=null,last=0;
  function muted(){try{return sessionStorage.getItem(KEY)==='1'}catch(e){return false}}
  function ensure(){if(ctx)return ctx;var AC=window.AudioContext||window.webkitAudioContext;if(!AC)return null;ctx=new AC();
    var n=Math.floor(ctx.sampleRate*.9),b=ctx.createBuffer(1,n,ctx.sampleRate),d=b.getChannelData(0),p=0;
    for(var i=0;i<n;i++){var w=Math.random()*2-1;p=.82*p+.18*w;d[i]=p*.7+w*.3}noise=b;return ctx}
  ['pointerdown','keydown','touchend'].forEach(function(e){addEventListener(e,function(){var c=ensure();if(c&&c.state!=='running')c.resume().catch(function(){})},true)});
  /* a page turn: a soft lift, a swish that rises as the paper moves through the air, and a light slap as it lands */
  window.__knTurn=function(dir){
    if(muted())return;var now=performance.now();if(now-last<140)return;last=now;
    var c=ensure();if(!c||c.state!=='running')return;var t=c.currentTime,r=.85+Math.random()*.3;
    function burst(at,dur,f0,f1,q,vol){var s=c.createBufferSource();s.buffer=noise;s.playbackRate.value=r;var bp=c.createBiquadFilter();bp.type='bandpass';bp.Q.value=q;
      bp.frequency.setValueAtTime(f0,at);bp.frequency.exponentialRampToValueAtTime(f1,at+dur);var g=c.createGain();g.gain.setValueAtTime(0,at);
      g.gain.linearRampToValueAtTime(vol,at+dur*.18);g.gain.exponentialRampToValueAtTime(.0008,at+dur);s.connect(bp);bp.connect(g);g.connect(c.destination);s.start(at,Math.random()*.3,dur+.05)}
    burst(t,.07,900,1400,1.2,.05);             // fingers lift the corner
    burst(t+.03,.34,1300*r,4200*r,.9,.11);      // the swish
    burst(t+.29,.09,2600,900,1.4,.06);          // the page settles
  };
  /* turning by click, tap or arrow keys: scroll to the point where the next (or previous) page has fully turned */
  function go(d){var s=document.querySelector('.kn'),g=window.G&&G.kn;if(!s)return;var n=s.querySelectorAll('.kn-leaf').length;if(!n)return;
    var top=s.getBoundingClientRect().top+scrollY,run=Math.max(1,s.offsetHeight-innerHeight),q0=Math.max(0,Math.min(1,(scrollY-top)/run)),p0=Math.max(0,Math.min(n,(q0*1.12-.06)*n));
    var p=Math.max(0,Math.min(n,(d>0?Math.floor(p0+.35):Math.ceil(p0-.35))+d)),q=Math.max(0,Math.min(1,(p/n+.06)/1.12));
    scrollTo({top:top+q*run+(p>=n?2:0),behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})}
  document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.kn-book');if(!b||e.target.closest('a,button'))return;
    var r=b.getBoundingClientRect(),x=(e.clientX-r.left)/r.width,single=innerWidth<760;go(single?(x<.28?-1:1):(x<.5?-1:1))});
  addEventListener('keydown',function(e){if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft')return;var t=e.target;if(t&&(t.isContentEditable||/INPUT|TEXTAREA|SELECT/.test(t.tagName)))return;
    var s=document.querySelector('.kn-pin');if(!s)return;var r=s.getBoundingClientRect();if(r.top>innerHeight*.3||r.bottom<innerHeight*.7)return;e.preventDefault();go(e.key==='ArrowRight'?1:-1)});
})();
