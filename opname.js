(function(){
  var SB='https://uywydquzvdbpfjjrwsbt.supabase.co',KEY='sb_publishable_J1Ewyl4he9-KRj_jv8fIPA_S8vZ2v5_';
  function $(i){return document.getElementById(i)}
  function rpc(n,b){return fetch(SB+'/rest/v1/rpc/'+n,{method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+KEY,'Content-Type':'application/json','Content-Profile':'flowsmid','Accept-Profile':'flowsmid'},body:JSON.stringify(b||{})})
    .then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j&&j.message||'Er ging iets mis. Probeer het opnieuw.');return j})})}
  var sec=$('opname'),cal=$('cal'),tijden=$('tijden'),form=$('opform'),msg=$('opmsg'),kies=$('opkies'),
      MND=['januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december'],
      slots={},maanden=[],mi=0,dag=null,tijd=null;
  function pd(s){var p=s.split('-');return new Date(+p[0],p[1]-1,+p[2])}
  function iso(y,m,d){return y+'-'+('0'+(m+1)).slice(-2)+'-'+('0'+d).slice(-2)}
  function lang(s){return pd(s).toLocaleDateString('nl-NL',{weekday:'long',day:'numeric',month:'long'})}
  function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
  function draw(){
    var ym=maanden[mi].split('-'),y=+ym[0],m=+ym[1],first=(new Date(y,m,1).getDay()+6)%7,n=new Date(y,m+1,0).getDate(),i,b;
    cal.innerHTML='';
    var top=el('div','ctop'),pv=el('button','cnav','‹'),nx=el('button','cnav','›');
    pv.type=nx.type='button';pv.disabled=mi===0;nx.disabled=mi===maanden.length-1;
    pv.setAttribute('aria-label','Vorige maand');nx.setAttribute('aria-label','Volgende maand');
    pv.onclick=function(){mi--;draw()};nx.onclick=function(){mi++;draw()};
    top.appendChild(pv);top.appendChild(el('b',null,MND[m]+' '+y));top.appendChild(nx);cal.appendChild(top);
    var g=el('div','cgrid');['ma','di','wo','do','vr','za','zo'].forEach(function(d){g.appendChild(el('span','cwd',d))});
    for(i=0;i<first;i++)g.appendChild(el('span'));
    for(i=1;i<=n;i++){(function(d){var k=iso(y,m,d);b=el('button','cd'+(slots[k]?' av':'')+(k===dag?' sel':''),d);b.type='button';b.disabled=!slots[k];
      if(slots[k]){b.setAttribute('aria-label',lang(k)+', '+slots[k].length+' tijden vrij');b.onclick=function(){dag=k;tijd=null;draw();times()}}
      g.appendChild(b)})(i)}
    cal.appendChild(g);
  }
  function times(){
    tijden.innerHTML='';form.hidden=true;
    if(!dag){kies.textContent='Kies eerst een dag in de kalender.';return}
    kies.textContent='Vrije tijden op '+lang(dag)+':';
    slots[dag].forEach(function(t){var b=el('button','ct'+(t===tijd?' sel':''),t);b.type='button';b.onclick=function(){tijd=t;times();form.hidden=false;$('opsum').textContent='Opname op '+lang(dag)+' om '+t+' uur';form.scrollIntoView({block:'nearest',behavior:'smooth'})};tijden.appendChild(b)});
    if(tijd)form.hidden=false;
  }
  function fill(d){
    slots={};maanden=[];(d.dagen||[]).forEach(function(x){slots[x.datum]=x.tijden;var p=x.datum.split('-'),k=p[0]+'-'+(p[1]-1);if(maanden.indexOf(k)<0)maanden.push(k)});
    return maanden.length>0;
  }
  rpc('vs_opname_slots').then(function(d){
    if(!fill(d))return;
    sec.hidden=false;[].forEach.call(document.querySelectorAll('[data-op]'),function(a){a.hidden=false});
    draw();times();
  }).catch(function(){});
  form.addEventListener('submit',function(ev){ev.preventDefault();var p={datum:dag,tijd:tijd},b=$('opsend');
    [].forEach.call(form.elements,function(e){if(e.name)p[e.name]=e.value.trim()});
    if(!p.naam||!p.telefoon||!p.adres||!p.plaats){msg.textContent='Vul je naam, telefoonnummer, adres en plaats in.';return}
    b.disabled=true;msg.textContent='Bezig met inplannen…';
    rpc('vs_opname_boeken',{p:p}).then(function(){
      $('opbox').innerHTML='<div class="done"><h3>Je opname staat ingepland.</h3><p>'+lang(dag).replace(/^./,function(c){return c.toUpperCase()})+' om '+tijd+' uur. Tot dan!</p></div>';
    }).catch(function(e){b.disabled=false;msg.textContent=e.message;
      rpc('vs_opname_slots').then(function(d){fill(d);if(!slots[dag]||slots[dag].indexOf(tijd)<0){tijd=null;if(!slots[dag])dag=null;draw();times()}}).catch(function(){})});
  });
})();
