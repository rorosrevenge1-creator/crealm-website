// Copy server address, mobile menu, scroll reveal, changelog filters.
(()=>{
 const toast=document.createElement('div');toast.className='toast';toast.setAttribute('role','status');document.body.appendChild(toast);
 const say=t=>{toast.textContent=t;toast.classList.add('show');clearTimeout(say.t);say.t=setTimeout(()=>toast.classList.remove('show'),1800)};
 document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{
  const v=b.dataset.copy;try{await navigator.clipboard.writeText(v);say('Copied '+v)}catch{say(v)}}));
 const bar=document.querySelector('.sitebar'),tog=document.querySelector('.menu-toggle');
 tog&&tog.addEventListener('click',()=>{const o=bar.classList.toggle('open');tog.setAttribute('aria-expanded',o)});
 const io='IntersectionObserver' in window&&new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px'});
 document.querySelectorAll('.reveal').forEach(el=>io?io.observe(el):el.classList.add('in'));
 const fb=document.querySelectorAll('.filters button');
 fb.forEach(b=>b.addEventListener('click',()=>{
  fb.forEach(x=>x.setAttribute('aria-pressed',x===b));const f=b.dataset.f;
  document.querySelectorAll('.entry').forEach(e=>e.hidden=!(f==='all'||e.dataset.tag===f));
  document.querySelectorAll('.series').forEach(s=>{let n=s.nextElementSibling,any=false;while(n&&!n.classList.contains('series')){if(n.classList.contains('entry')&&!n.hidden)any=true;n=n.nextElementSibling}s.hidden=!any});
 }));
})();
