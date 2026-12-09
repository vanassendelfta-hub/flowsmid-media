(function(){
  var SB='https://uywydquzvdbpfjjrwsbt.supabase.co',KEY='sb_publishable_J1Ewyl4he9-KRj_jv8fIPA_S8vZ2v5_';
  function $(i){return document.getElementById(i)}
  function rpc(n,b){return fetch(SB+'/rest/v1/rpc/'+n,{method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+KEY,'Content-Type':'application/json','Content-Profile':'flowsmid','Accept-Profile':'flowsmid'},body:JSON.stringify(b||{})})
    .then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j&&j.message||'Er ging iets mis. Probeer het opnieuw.');return j})})}

  var I=$('intro'),F=$('floor'),root=document.documentElement,done=false,gestart=false,seed=Date.now()%2147483647||7;
  function rnd(){seed=(seed*16807)%2147483647;return seed/2147483647}
  function end(){if(done)return;done=true;I.classList.add('out');root.classList.remove('lock');setTimeout(function(){I.style.display='none'},900)}
  function leg(){if(gestart)return;gestart=true;
    var W=innerWidth,H=innerHeight,ph=Math.max(58,Math.min(110,Math.round(H/8.5))),L=Math.round(ph*5.4),sc=ph/180,rows=Math.ceil(H/ph),list=[],r,x,off=0,v=0,o;
    for(r=0;r<rows;r++){do{o=.12+rnd()*.76}while(Math.abs(o-off)<.2);off=o;
      for(x=-off*L;x<W;x+=L){v=(v+1+Math.floor(rnd()*4))%6;list.push([x,r*ph,v,Math.floor(rnd()*128*sc),.9+rnd()*.18])}}
    var step=Math.min(85,2300/list.length),frag=document.createDocumentFragment();
    list.forEach(function(p,i){var d=document.createElement('div');d.className='pl';
      d.style.cssText='left:'+Math.round(p[0])+'px;top:'+p[1]+'px;width:'+L+'px;height:'+ph+'px;background-image:url(/img/planken.jpg);background-size:'+Math.round(1100*sc)+'px '+(6*ph)+'px;background-position:-'+p[3]+'px -'+(p[2]*ph)+'px;filter:brightness('+p[4].toFixed(2)+');animation-delay:'+Math.round(i*step)+'ms';
      frag.appendChild(d)});
    F.appendChild(frag);
    var total=list.length*step+520;
    setTimeout(function(){I.classList.add('logo')},total);
    setTimeout(end,total+2600)}
  var tex=new Image();tex.onload=leg;tex.onerror=leg;tex.src='/img/planken.jpg';setTimeout(leg,1400);
  I.addEventListener('click',end);
  document.addEventListener('keydown',function(e){if(e.key==='Escape')end()});

  $('yr').textContent=new Date().getFullYear();
  var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target);var v=e.target.querySelectorAll('video');for(var i=0;i<v.length;i++)v[i].play().catch(function(){})}})},{threshold:.12}):null;
  [].forEach.call(document.querySelectorAll('.rv'),function(el){io?io.observe(el):el.classList.add('on')});

  function pub(p){return SB+'/storage/v1/object/public/vloersmid-media/'+p}
  rpc('vs_publiek').then(function(d){
    var m=d.media||[],pr=[];
    if(d.werkgebied)$('gebied').textContent=d.werkgebied;
    if(d.telefoon){var tl=$('tel');tl.textContent=d.telefoon;tl.href='tel:'+d.telefoon.replace(/[^0-9+]/g,'');tl.hidden=false}
    m.forEach(function(x){
      if(x.plek==='hero'&&x.soort==='foto'){$('heroimg').src=pub(x.pad)}
      else if(x.plek==='project'&&x.soort==='foto')pr.push(x);
      else if((x.plek==='voor'||x.plek==='na')&&x.soort==='video'){var b=$('v'+x.plek);b.hidden=false;b.querySelector('video').src=pub(x.pad)+'#t=0.1';$('voorna').hidden=false}
    });
    if(pr.length){var g=$('grid');g.innerHTML='';pr.forEach(function(x){var f=document.createElement('figure'),im=document.createElement('img');im.loading='lazy';im.alt=x.titel||'Vloer gelegd door Vloersmid';im.src=pub(x.pad);f.appendChild(im);if(x.titel){var c=document.createElement('figcaption');c.textContent=x.titel;f.appendChild(c)}g.appendChild(f)})}
    function way(t,href){var li=document.createElement('li'),a=document.createElement('a');a.textContent=t;a.href=href;li.appendChild(a);$('ways').appendChild(li)}
    if(d.telefoon)way('Bel '+d.telefoon,'tel:'+d.telefoon.replace(/[^0-9+]/g,''));
    if(d.whatsapp)way('Stuur een WhatsApp','https://wa.me/'+d.whatsapp.replace(/\D/g,'').replace(/^0/,'31'));
    if(d.email)way(d.email,'mailto:'+d.email);
  }).catch(function(){});

  var files={ruimte:[],hoek:[]},form=$('form'),msg=$('msg');
  function draw(s){var t=form.querySelector('[data-t="'+s+'"]');t.innerHTML='';files[s].forEach(function(f,i){var d=document.createElement('div'),im=document.createElement('img'),b=document.createElement('button');im.src=f.u;im.alt='';b.type='button';b.textContent='×';b.setAttribute('aria-label','Foto verwijderen');b.onclick=function(){files[s].splice(i,1);draw(s)};d.appendChild(im);d.appendChild(b);t.appendChild(d)})}
  [].forEach.call(form.querySelectorAll('input[type=file]'),function(inp){inp.addEventListener('change',function(){var s=inp.dataset.s;[].forEach.call(inp.files,function(f){if(files[s].length<8)files[s].push({f:f,u:URL.createObjectURL(f)})});inp.value='';draw(s)})});
  function shrink(f){return new Promise(function(res){var u=URL.createObjectURL(f),im=new Image();
    im.onload=function(){var k=Math.min(1,1600/Math.max(im.width,im.height)),c=document.createElement('canvas');c.width=Math.round(im.width*k);c.height=Math.round(im.height*k);c.getContext('2d').drawImage(im,0,0,c.width,c.height);URL.revokeObjectURL(u);c.toBlob(function(b){res(b?{b:b,x:'jpg',t:'image/jpeg'}:null)},'image/jpeg',.82)};
    im.onerror=function(){var x=(f.name.split('.').pop()||'').toLowerCase();res(/^(jpg|jpeg|png|webp|heic)$/.test(x)&&f.size<1e7?{b:f,x:x,t:f.type||'image/'+x}:null)};im.src=u})}
  function uuid(){return crypto.randomUUID?crypto.randomUUID():'xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx'.replace(/x/g,function(){return(Math.random()*16|0).toString(16)})}
  function upload(){var id=uuid(),out=[],q=Promise.resolve();
    ['ruimte','hoek'].forEach(function(s){files[s].forEach(function(o,i){q=q.then(function(){msg.textContent='Foto '+(out.length+1)+' uploaden…';return shrink(o.f)}).then(function(z){if(!z)return;var pad='in/'+id+'/'+s.charAt(0)+i+'.'+z.x;
      return fetch(SB+'/storage/v1/object/vloersmid-aanvragen/'+pad,{method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+KEY,'Content-Type':z.t},body:z.b}).then(function(r){if(r.ok)out.push({pad:pad,soort:s})})})})});
    return q.then(function(){return out})}
  form.addEventListener('submit',function(ev){ev.preventDefault();var d={},b=$('send');
    [].forEach.call(form.elements,function(el){if(!el.name)return;d[el.name]=el.type==='checkbox'?el.checked:el.value.trim()});
    if(!d.naam||!d.telefoon||!d.m2){msg.textContent='Vul je naam, telefoonnummer en het aantal vierkante meters in.';return}
    b.disabled=true;msg.textContent='Bezig met versturen…';
    upload().then(function(f){d.fotos=f;return rpc('vs_aanvraag_indienen',{p:d})}).then(function(){
      form.innerHTML='<div class="done"><h3>Bedankt, je aanvraag is binnen.</h3><p>Je hoort zo snel mogelijk van Vloersmid.</p></div>';
    }).catch(function(e){b.disabled=false;msg.textContent=e.message})});
})();
