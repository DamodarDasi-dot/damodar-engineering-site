(function(){
  var btns=document.querySelectorAll('.filters button'), cards=document.querySelectorAll('#plist [data-c]');
  btns.forEach(function(b){b.addEventListener('click',function(){
    btns.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
    var f=b.getAttribute('data-f');
    var n=0;
    cards.forEach(function(c){var show=f==='all'||c.getAttribute('data-c')===f;c.hidden=!show;c.classList.remove('grow');if(show){void c.offsetWidth;c.style.setProperty('--grow-d',Math.min(n++,6)*.05+'s');c.classList.add('grow')}});
    glide();
  })});
  // tab glide: one navy pill behind the filters that slides to the pressed one
  var fbar=document.querySelector('.filters'), pill;
  function glide(){if(!pill)return;var b=fbar.querySelector('[aria-pressed=true]');if(!b)return;pill.style.width=b.offsetWidth+'px';pill.style.height=b.offsetHeight+'px';pill.style.transform='translate('+b.offsetLeft+'px,'+b.offsetTop+'px)'}
  if(fbar){pill=document.createElement('span');pill.className='glide';pill.setAttribute('aria-hidden','true');fbar.insertBefore(pill,fbar.firstChild);
    var t=pill.style.transition;pill.style.transition='none';fbar.classList.add('glide-on');glide();void pill.offsetWidth;pill.style.transition=t;
    addEventListener('resize',glide);if(document.fonts)document.fonts.ready.then(glide)}

  document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
    var el=document.getElementById(b.getAttribute('data-copy')), t=el.textContent;
    function ok(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1600)}
    function sel(){var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selected'}
    try{navigator.clipboard.writeText(t).then(ok,sel)}catch(e){sel()}
  })});

  var form=document.getElementById('rfq'), st=document.getElementById('q-status');
  if(form) form.addEventListener('animationend',function(e){e.target.classList.remove('shake')});
  if(form) form.addEventListener('submit',function(e){
    e.preventDefault();
    var bad=[].slice.call(form.querySelectorAll('[required]')).filter(function(i){return !i.value.trim()||(i.type==='email'&&!/^\S+@\S+\.\S+$/.test(i.value))});
    st.hidden=false;
    [].forEach.call(form.querySelectorAll('[required]'),function(i){if(bad.indexOf(i)>-1)i.setAttribute('aria-invalid','true');else i.removeAttribute('aria-invalid')});
    bad.forEach(function(i){i.classList.remove('shake');void i.offsetWidth;i.classList.add('shake')});
    if(bad.length){st.textContent='Please fill in your name, a valid email and your scope.';bad[0].focus();return}
    var sb=form.querySelector('button[type=submit]');
    if(sb&&!sb.classList.contains('done')){var label=sb.innerHTML;sb.innerHTML='<svg class="tick" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>Email ready';sb.classList.add('done');setTimeout(function(){sb.classList.remove('done');sb.innerHTML=label},4000)}
    var v=function(id){return document.getElementById(id).value.trim()};
    var subject='Design RFQ: '+v('q-type')+' – '+(v('q-company')||v('q-name'));
    var dls=[].map.call(form.querySelectorAll('input[name=deliverables]:checked'),function(i){return i.value}).join(', ');
    var docs=form.querySelector('input[name=docs]:checked'), d=v('q-date');
    if(/^\d{4}-\d{2}-\d{2}$/.test(d)) d=new Date(d+'T00:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
    var body=('Name: '+v('q-name')+'\nCompany: '+(v('q-company')||'-')+'\nEmail: '+v('q-email')+'\nLocation: '+v('q-loc')+'\nPackage type: '+v('q-type')+'\nProject stage: '+(v('q-stage')||'-')+'\nDeliverables needed: '+(dls||'-')+'\nDrawings / specs available: '+(docs?docs.value:'-')+'\nTarget date: '+(d||'-')+'\nGoverning codes: '+(v('q-codes')||'-')+'\n\nScope & schedule:\n'+v('q-msg')+'\n').replace(/\r?\n/g,'\r\n');
    var url='mailto:info@damodarengineering.com?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(body);
    window.location.href=url;
    st.textContent='Your email app should open with the enquiry filled in. Press send there. If nothing opens, email info@damodarengineering.com directly.'+(url.length>1800?' Your scope is long and some email apps shorten it: if it is cut off, paste the rest from this form.':'');
  });
})();

(function(){
  var hdr=document.querySelector('.top'), toTop=document.getElementById('to-top');
  // page slide: the header stays put, so skip its drop-in when a page slide brings the page in
  addEventListener('pagereveal',function(e){if(e.viewTransition)document.documentElement.classList.add('vt-nav')});
  window.addEventListener('scroll',function(){
    var y=window.scrollY;
    hdr.classList.toggle('scrolled',y>8);
    toTop.hidden=y<600;
  },{passive:true});
  toTop.addEventListener('click',function(){window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})});
  var menu=document.getElementById('menu'), bd=document.getElementById('menu-backdrop'), openB=document.getElementById('menu-open'), closeB=document.getElementById('menu-close');
  // the header toggle stays above the drawer: three lines when closed, a cross when open
  function setMenu(on){menu.hidden=!on;bd.hidden=!on;document.body.classList.toggle('menu-open',on);document.body.style.overflow=on?'hidden':'';openB.setAttribute('aria-expanded',on?'true':'false');openB.setAttribute('aria-label',on?'Close menu':'Open menu')}
  function open(){setMenu(true);var f=menu.querySelector('.menu-links a');if(f)f.focus()}
  function close(){setMenu(false);openB.focus()}
  openB.addEventListener('click',function(){menu.hidden?open():close()});
  window.matchMedia('(min-width: 881px)').addEventListener('change',function(m){if(m.matches&&!menu.hidden)setMenu(false)}); closeB.addEventListener('click',close); bd.addEventListener('click',close);
  menu.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){setMenu(false)})});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!menu.hidden)close()});
})();

(function(){
  // phones: floating Request quote + WhatsApp step aside while hero buttons, a quote band, the contact form or the footer are on screen
  var mq=matchMedia('(max-width: 767px)'), seen=new Set(), root=document.documentElement;
  var targets=[].slice.call(document.querySelectorAll('.hero3-ctas,.svc-hero-ctas,#contact,.cta-band,footer'));
  function sync(){root.classList.toggle('fab-off',mq.matches&&seen.size>0)}
  if(!('IntersectionObserver' in window)) return;
  var io=new IntersectionObserver(function(es){es.forEach(function(e){e.isIntersecting?seen.add(e.target):seen.delete(e.target)});sync()});
  targets.forEach(function(t){io.observe(t)});
  mq.addEventListener('change',sync);
})();
