(function(){
  var fig=document.querySelector('.hart'); if(!fig) return;
  var w0=fig.querySelector('.hwire');
  function wireOk(){fig.classList.add('wire-ok')}
  if(w0.complete&&w0.naturalWidth) wireOk(); else w0.addEventListener('load',wireOk,{once:true});
  var stack=fig.querySelector('.hstack'), svg=fig.querySelector('.hleads'), NS='http://www.w3.org/2000/svg';
  var calls=[].slice.call(fig.querySelectorAll('.hcall'));
  var parts=calls.map(function(el,i){var l=document.createElementNS(NS,'line'),c=document.createElementNS(NS,'circle');c.setAttribute('r','3.5');l.setAttribute('class','lk'+i);c.setAttribute('class','lk'+i);svg.appendChild(l);svg.appendChild(c);return [l,c]});
  function draw(){
    var f=fig.getBoundingClientRect(), s=stack.getBoundingClientRect();
    svg.setAttribute('viewBox','0 0 '+f.width+' '+f.height);
    calls.forEach(function(el,i){
      var ax=s.left-f.left+parseFloat(el.dataset.ax)*s.width, ay=s.top-f.top+parseFloat(el.dataset.ay)*s.height;
      var r=el.getBoundingClientRect(), ic=el.querySelector('.hc-ic').getBoundingClientRect();
      var lx=r.left-f.left, rx=r.right-f.left, cy=ic.top-f.top+ic.height/2, sx;
      if(ax>rx) sx=rx+6; else if(ax<lx) sx=lx-6; else sx=ic.left-f.left+ic.width/2;
      var sy=(ax>rx||ax<lx)?cy:(ay>cy?ic.bottom-f.top:ic.top-f.top);
      parts[i][0].setAttribute('x1',sx);parts[i][0].setAttribute('y1',sy);parts[i][0].setAttribute('x2',ax);parts[i][0].setAttribute('y2',ay);
      parts[i][1].setAttribute('cx',ax);parts[i][1].setAttribute('cy',ay);
    });
  }
  draw(); window.addEventListener('resize',draw);
  if('ResizeObserver' in window) new ResizeObserver(draw).observe(fig);
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(draw);
})();

(function(){
  var sec=document.querySelector('.hero3'), fig=sec&&sec.querySelector('.hart'), cv=fig&&fig.querySelector('.hs-cv');
  if(!cv||!cv.getContext||!window.CSS||!CSS.supports) return;
  var ctx=cv.getContext('2d'), pin=sec.querySelector('.hs-pin'), stick=sec.querySelector('.hs-sticky');
  var hint=sec.querySelector('.hs-hint'), wire=fig.querySelector('.hwire'), scan=fig.querySelector('.hscan'), ghost=fig.querySelector('.hghost'), dims=fig.querySelector('.ghost-dims');
  var calls=[].slice.call(fig.querySelectorAll('.hcall')), caps=[].slice.call(sec.querySelectorAll('.hs-cap li')), segs=[].slice.call(sec.querySelectorAll('.hs-bar i'));
  var leads=calls.map(function(c,i){return [].slice.call(fig.querySelectorAll('.hleads .lk'+i))});
  var rm=matchMedia('(prefers-reduced-motion: reduce)'), small=matchMedia('(max-width: 767px)');
  var SETS={d:{dir:'frames/hero/desktop/',n:58,w:1400,h:788},m:{dir:'frames/hero/mobile/',n:29,w:960,h:540}};
  // stage boundaries: 01 RFQ, 02 CAD model, 03 assembly, 04 complete package
  var STAGES=[0,.15,.4,.85,1];
  // share of the pin used by the 4 stages; the rest is a still hold on 04 (CSS: .hs-run-d 220vh + 35vh, .hs-run 180svh + 30svh)
  var SPLIT={d:220/255,m:180/210};
  // on load the wireframe draws itself 0 -> 40 % once (INTRO ms); scrolling then carries stage 01 from 40 -> 100 %
  var INTRO=1200, AUTO=.4, intro=0, introOn=false;
  var mode='', el=null, set=null, frames=[], cur=-1, started=false, ticking=false, state='', swept=false;

  function clamp(v){return v<0?0:v>1?1:v}
  function seg(p,a,b){return clamp((p-a)/(b-a))}
  function ease(t){return t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2}
  function all(){return [hint,wire,scan,ghost,dims,cv,pin,stick].concat(calls,caps,segs,[].concat.apply([],leads))}

  function reset(){
    sec.classList.remove('hs-on','hs-d','hs-m','hs-x','hs-r','hs-sw');state='';
    all().forEach(function(e){if(e){e.removeAttribute('style');e.classList.remove('on')}});
  }
  function pickMode(){
    if(rm.matches||!CSS.supports('overflow','clip')) return '';
    // short screens (phones held sideways): the pinned drawing would not fit, so show the still layout
    if(innerHeight<540) return '';
    return innerWidth>=1100?'d':'m';
  }
  function setup(){
    var m=pickMode();
    if(m!==mode){reset();mode=m;if(!m) return;sec.classList.add('hs-on','hs-'+m);if(swept) sec.classList.add('hs-sw');el=m==='d'?pin:stick}
    if(!m) return;
    var s=(small.matches||(navigator.connection&&navigator.connection.saveData))?SETS.m:SETS.d;
    if(s!==set){set=s;frames=[];cur=-1;started=false;cv.width=s.w;cv.height=s.h;if(document.readyState==='complete') load()}
    measure();schedule();
    if(wire.complete&&wire.naturalWidth) startIntro(); else wire.addEventListener('load',startIntro,{once:true});
  }
  function startIntro(){
    if(introOn||!mode) return;
    // phones stack the drawing below the text: wait until it is actually on screen
    var b=fig.getBoundingClientRect();
    if((b.top>innerHeight||b.bottom<0)&&'IntersectionObserver' in window){
      if(!startIntro.io){startIntro.io=new IntersectionObserver(function(es){if(es[0].isIntersecting){startIntro.io.disconnect();startIntro.io=null;startIntro()}},{threshold:.25});startIntro.io.observe(fig)}
      return;
    }
    introOn=true;
    var t0=0;
    function step(t){t0=t0||t;intro=Math.min(1,(t-t0)/INTRO);if(mode) update();if(intro<1) requestAnimationFrame(step)}
    requestAnimationFrame(step);
  }
  // pin just below the fixed header (its measured height, kept in --hdr-real); never slide under it
  function measure(){
    var hdr=document.querySelector('.top').getBoundingClientRect().height||76;
    document.documentElement.style.setProperty('--hdr-real',hdr+'px');
    el.style.setProperty('--pin-top',(mode==='d'?0:hdr+8)+'px');
  }
  function progress(){
    var r=el.parentElement.getBoundingClientRect(), top=parseFloat(el.style.getPropertyValue('--pin-top'))||0, d=r.height-el.offsetHeight;
    return d>0?clamp((top-r.top)/d):0;
  }
  function draw(i){
    var n=set.n, j=-1;
    for(var d=0;d<n&&j<0;d++){if(frames[i+d]) j=i+d; else if(frames[i-d]) j=i-d}
    if(j<0||j===cur) return;
    cur=j;ctx.clearRect(0,0,cv.width,cv.height);ctx.drawImage(frames[j],0,0,cv.width,cv.height);
  }
  function update(){
    var raw=progress(), sf=SPLIT[mode], p=clamp(raw/sf), n=set.n, k=p<STAGES[1]?0:p<STAGES[2]?1:p<STAGES[3]?2:3;
    // 01: the wireframe draws itself in behind a pen line
    var rs=ease(seg(p,0,STAGES[1])), r=clamp(AUTO*(1-Math.pow(1-intro,3))+(1-AUTO)*rs), w=wire.offsetWidth, edge=w*(-.15+1.3*r);
    wire.style.webkitMaskPosition=wire.style.maskPosition=(edge-1.25*w)+'px 0';
    // pen line only while the drawing is moving (intro or stage-01 scrolling)
    scan.style.left=clamp(edge/w)*100+'%';scan.style.opacity=r>0&&r<1&&(intro<1||(rs>0&&rs<1))?1:0;
    // 02: ghost, dimensions and callouts on the full wireframe
    var out=1-seg(p,.36,.4), g=ease(seg(p,.15,.2));
    ghost.style.opacity=.42*g*out;ghost.style.transform='translateX('+18*(1-g)+'%)';
    dims.style.opacity=seg(p,.19,.23);
    calls.forEach(function(c,i){
      var o=seg(p,.21+.02*i,.25+.02*i)*out;
      c.style.opacity=o;leads[i].forEach(function(l){l.style.opacity=o});
    });
    // 03: quick crossfade to the last (exploded) frame, then play backwards to assembled
    if(p>=.36) draw(n-1-Math.round(seg(p,.42,STAGES[3])*(n-1)));
    // 04: hand over to the render, light sweep the first time
    var st=p>=STAGES[3]?'r':(p>=STAGES[2]&&frames[n-1])?'x':'';
    if(st!==state){
      state=st;sec.classList.toggle('hs-x',st==='x');sec.classList.toggle('hs-r',st==='r');
      if(st==='r'&&!swept){swept=true;sec.classList.add('hs-sw')}
    }
    hint.style.opacity=seg(raw,sf+(1-sf)*.15,sf+(1-sf)*.6);
    caps.forEach(function(c,i){c.classList.toggle('on',i===k)});
    segs.forEach(function(c,i){c.classList.toggle('on',i<=k);c.style.setProperty('--f',seg(p,STAGES[i],STAGES[i+1]))});
  }
  function schedule(){
    if(ticking) return;
    ticking=true;
    requestAnimationFrame(function(){ticking=false;if(mode) update()});
  }
  // progressive loading after page load: last (exploded) and first frame, then coarse to fine from the exploded end
  // key frames (last + first) after page load; the rest only once the visitor scrolls, so a first visit stays light
  var wanted=false;
  function want(){if(wanted) return;wanted=true;removeEventListener('scroll',want);if(next) next()}
  addEventListener('scroll',want,{passive:true});
  var next=null;
  function load(){
    if(started||!mode) return;
    started=true;
    var s=set, order=[s.n-1,0], seen={0:1}, q=0, busy=0;
    seen[s.n-1]=1;
    [16,8,4,2,1].forEach(function(step){for(var i=s.n-1;i>=0;i-=step) if(!seen[i]){seen[i]=1;order.push(i)}});
    next=function(){
      while(busy<4&&q<order.length&&(wanted||q<2)) (function(i){
        var img=new Image();busy++;
        img.decoding='async';
        img.onload=function(){busy--;if(set!==s) return;frames[i]=img;cur=-1;schedule();next()};
        img.onerror=function(){busy--;if(set===s) next()};
        img.src=s.dir+'frame-'+('00'+(i+1)).slice(-3)+'.webp';
      })(order[q++]);
    };
    if(scrollY>0) want();
    next();
  }

  function on(mq,f){mq.addEventListener?mq.addEventListener('change',f):mq.addListener(f)}
  on(rm,setup);on(small,setup);
  addEventListener('scroll',schedule,{passive:true});
  addEventListener('resize',setup);
  if('ResizeObserver' in window){var ro=new ResizeObserver(function(){if(mode){measure();schedule()}});ro.observe(sec);ro.observe(document.querySelector('.top'))}
  addEventListener('load',function(){(window.requestIdleCallback||setTimeout)(load)});
  setup();
})();

(function(){
  // gentle reveal for content below the hero; skipped without IntersectionObserver or with reduced motion
  if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var groups=['.sec-head','.grid','.journey','.steps','.pipe','.cap-two','.about-grid','.values','.contact','.stats .wrap','.codes-strip h2'];
  var els=[];
  groups.forEach(function(g){[].forEach.call(document.querySelectorAll(g),function(el){
    var kids=/grid|journey|values|stats|contact|about-grid/.test(g)?[].slice.call(el.children):[el];
    kids.forEach(function(k,i){k.classList.add('rv');k.style.setProperty('--rv-d',Math.min(i,4)*.07+'s');els.push(k)});
  })});
  document.documentElement.classList.add('rv-on');
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px',threshold:.08});
  els.forEach(function(el){io.observe(el)});
  // filtered-in project cards and hash jumps must never stay hidden
  addEventListener('hashchange',function(){els.forEach(function(el){var r=el.getBoundingClientRect();if(r.top<innerHeight&&r.bottom>0)el.classList.add('in')})});
  [].forEach.call(document.querySelectorAll('.filters button'),function(b){b.addEventListener('click',function(){els.forEach(function(el){if(el.closest('#plist'))el.classList.add('in')})})});
})();
