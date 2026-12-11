<script>
(function(){
  var m=document.querySelector('.ps-map');if(!m)return;
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce||!('IntersectionObserver' in window)){m.classList.add('on');return}
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.disconnect();m.classList.add('on')}})},{rootMargin:'0px 0px -15% 0px',threshold:.25});
  io.observe(m);
})();
</script>
