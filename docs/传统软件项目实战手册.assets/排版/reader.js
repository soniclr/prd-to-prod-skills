(()=>{
 const id=n=>document.getElementById(n), q=s=>Array.from(document.querySelectorAll(s));
 const rail=id('rail'), menu=id('menu'), nav=q('nav a'), secs=nav.map(a=>id(decodeURIComponent(a.hash.slice(1))));
 const lanes=q('[data-mode]'),routes=q('[data-view]'), modals=id('picker');
 let active, view='all';
 const header=document.querySelector('header');
 function opened(on){rail.classList.toggle('open',on);menu.setAttribute('aria-expanded',String(on))}
 function track(){
   let current=secs[0];
   for(const sec of secs)if(sec.getBoundingClientRect().top<=header.offsetHeight+45)current=sec;
   if(scrollY+innerHeight>=document.documentElement.scrollHeight-2)current=secs[secs.length-1];
   if(active===current)return;
   active=current;
   nav.forEach((a,i)=>{if(secs[i]===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
   const a=nav[secs.indexOf(current)],y=a.offsetTop;
   if(y<rail.scrollTop||y+a.offsetHeight>rail.scrollTop+rail.clientHeight)rail.scrollTop=y-rail.clientHeight*.5;
 }
 function show(mode,keep=false){
   const prev=active,top=prev?.getBoundingClientRect().top;
   const lane=lanes.find(l=>!l.hidden&&l.getBoundingClientRect().top<=header.offsetHeight+80&&l.getBoundingClientRect().bottom>header.offsetHeight);
   view=mode;
   for(const b of routes)b.setAttribute('aria-pressed',String(b.dataset.view===mode));
   lanes.forEach(l=>l.hidden=mode!=='all'&&l.dataset.mode!==mode);
   if(keep&&prev) {
     const target=lane&&lane.hidden?prev.querySelector('[data-mode="'+mode+'"]'):null;
     if(target)target.scrollIntoView();else scrollBy(0,prev.getBoundingClientRect().top-top);
   }
   track();
 }
 routes.forEach(b=>b.onclick=()=>show(b.dataset.view,true));
 menu.onclick=()=>{opened(!rail.classList.contains('open'));if(rail.classList.contains('open')){active=null;track()}};
 document.addEventListener('click',e=>{
   if(!e.target.closest('#menu')&&(!rail.contains(e.target)||e.target.closest('a')))opened(false);
   const link=e.target.closest('a');
   if(link&&link.hash&&link.hash===location.hash&&link.pathname===location.pathname)setTimeout(jump,0);
 });
 document.addEventListener('keydown',e=>{if(e.key==='Escape')opened(false)});
 function jump(){
    let h;try{h=decodeURIComponent(location.hash.slice(1))}catch(e){return}
    const target=id(h);if(!target)return;
    const l=target.closest('[data-mode]');
    if(l&&(l.hidden||h==='daily'||h==='sdd'))show(l.dataset.mode);
    requestAnimationFrame(()=>{target.scrollIntoView();track()});
 }
 const prompts=[];
 for(const box of q('blockquote,pre')){
   const text=box.textContent.trim(),isCommand=box.tagName==='PRE'&&box.classList.contains('sh'),key=box.dataset.key;
   const row=document.createElement('div'),label=document.createElement('span'),button=document.createElement('button');
   const lane=box.closest('[data-mode]')?.dataset.mode;
   const kind=lane==='daily'?'日常开发':lane==='sdd'?'SDD':'两条路线通用';
   if(key)prompts.push({box,key,text,kind,scope:box.closest('.level2').querySelector('h2').innerText});
   row.className='cp';
   label.textContent=isCommand?'本机命令':key?kind+'　·　调用示例':'可复用请求';
   const initial=isCommand?'复制命令':'复制请求';
   button.textContent=initial;
   button.setAttribute('aria-label',initial+(key?' '+key:''));
   button.onclick=async()=>{
     let ok=false;
     try{await navigator.clipboard.writeText(text);ok=true}catch(e){}
     if(!ok){
       let edit=box.querySelector('textarea');
       if(!edit){edit=document.createElement('textarea');edit.value=text;edit.readOnly=true;edit.rows=5;edit.setAttribute('aria-label','手工复制');box.append(edit)}
       edit.focus();edit.select();try{ok=document.execCommand('copy')}catch(e){}
       if(ok)edit.remove();
     }
     button.textContent=ok?'已复制':'请手动复制';
     setTimeout(()=>button.textContent=initial,2200);
   };
   row.append(label,button);box.prepend(row);
 }
 if(id('find')){
   const term=id('term'),hits=id('hits');
   function list(){
      const tokens=term.value.trim().toLowerCase().replace(/^[$/]/,'').split(/\s+/);
      const items=prompts.filter(p=>tokens.every(t=>(p.text+p.scope+p.kind).toLowerCase().includes(t)));
      id('count').textContent=new Set(items.map(p=>p.key)).size+' 项技能 · '+items.length+' 条调用示例。选择后定位到对应路线。';
      hits.replaceChildren();
      for(const r of items){
        const link=document.createElement('a'),name=document.createElement('strong'),brief=document.createElement('div');
        link.href='#'+r.box.id;name.textContent=r.key+'　·　'+r.kind+'　·　'+r.scope;
        brief.textContent=r.text.split(r.key).pop().trim();
        link.append(name,brief);hits.append(link);
        link.onclick=()=>{modals.close();if(r.box.closest('[hidden]'))show(r.box.closest('[data-mode]').dataset.mode);setTimeout(jump,0)};
      }
      hits.scrollTop=0;
   }
   term.oninput=list;
   id('find').onclick=()=>{term.value='';list();modals.showModal();term.focus()};
 }
 document.documentElement.classList.add('js');
 addEventListener('scroll',track,{passive:true});addEventListener('resize',track);
 addEventListener('hashchange',jump);addEventListener('load',jump,{once:true});
 show(view); jump();track();
})();
