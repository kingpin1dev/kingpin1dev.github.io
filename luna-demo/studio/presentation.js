/* Website-only feature buttons; the full local studio keeps its original control panel. */
(function(){
 "use strict";
 const app=document.querySelector('.app'),stage=document.querySelector('.stage'),aside=document.querySelector('aside');
 aside.hidden=true;
 const kicker=document.createElement('div');kicker.className='demo-kicker';app.prepend(kicker);
 const caption=document.createElement('p');caption.className='demo-caption';app.append(caption);
 const close=document.createElement('button');close.className='advanced-close';close.textContent='×';aside.prepend(close);
 const copy={en:{title:'TRY A FEATURE',caption:'Click a stack. Scroll to browse. Drag files to reorder.',type:'Group by type',date:'Group by date',games:'Browse games',preview:'Quick Look',looks:'Change the icons',edge:'Move the stacks',center:'Center stacks',settings:'More settings'},tr:{title:'BİR ÖZELLİĞİ DENE',caption:'Yığına tıkla. Tekerlekle gezin. Sıralamak için dosyayı sürükle.',type:'Türe göre grupla',date:'Tarihe göre grupla',games:'Oyunları keşfet',preview:'Hızlı Bakış',looks:'Simgeleri değiştir',edge:'Yığınları taşı',center:'Yığınları ortala',settings:'Diğer ayarlar'}};
 const buttons=new Map();let ready=false,pack=0,edge=0;
 // This demo responds to the card width instead of scaling its text and buttons down with the desktop canvas.
 const frame=window.frameElement;
 const heightFor=width=>width<=760?Math.ceil(width*9/16+360):Math.max(600,Math.ceil((Math.min(width,1560)-376)*9/16+157));
 if(frame){
  const box=frame.parentElement;
  const fit=()=>{
   const width=Math.round(box.clientWidth);if(!width)return;
   const height=heightFor(width);
   app.style.setProperty('--presentation-height',height+'px');
   if(frame.style.transform!=='none')frame.style.transform='none';
   if(frame.style.width!==width+'px')frame.style.width=width+'px';
   if(frame.style.height!==height+'px')frame.style.height=height+'px';
   if(box.style.height!==height+'px')box.style.height=height+'px';
   if(frame.style.colorScheme!=='light')frame.style.colorScheme='light';
  };
  new ResizeObserver(fit).observe(box);
  new MutationObserver(()=>{if(frame.style.transform!=='none')requestAnimationFrame(fit);}).observe(frame,{attributes:true,attributeFilter:['style']});
  frame.addEventListener('load',fit);requestAnimationFrame(fit);
 }else new ResizeObserver(()=>app.style.setProperty('--presentation-height',heightFor(app.clientWidth)+'px')).observe(app);
 for(const [side,keys] of [['left',['type','date','games','preview']],['right',['looks','edge','center','settings']]]){
  const nav=document.createElement('nav');nav.className='demo-actions '+side;
  for(const key of keys){const button=document.createElement('button');button.dataset.demoAction=key;button.disabled=true;buttons.set(key,button);nav.append(button);button.onclick=()=>activate(key);}
  app.append(nav);
 }
 function text(){const dict=copy[document.documentElement.lang]||copy.en;kicker.textContent=dict.title;caption.textContent=dict.caption;for(const [key,button] of buttons)button.textContent=dict[key];close.setAttribute('aria-label',document.documentElement.lang==='tr'?'Ayarları kapat':'Close settings');}
 function set(patch){Live.set(patch);}
 function activate(key){
  if(!ready)return;
  if(key!=='preview'&&!document.getElementById('quick-look').hidden)Live.dismissPreview();
  for(const [name,button] of buttons){button.classList.toggle('active',name===key);button.setAttribute('aria-pressed',String(name===key));}
  if(key!=='settings')aside.hidden=true;
  if(key==='type'){Live.collapse();set({groupBy:'Kind'});}
  if(key==='date'){Live.collapse();set({groupBy:'Date'});}
  if(key==='games'){set({groupBy:'Kind',dock:'Top',expandMode:'Auto',panelOverflow:'Deck'});Live.expand('Games');}
  if(key==='preview'){set({groupBy:'Kind',dock:'Top',expandMode:'Auto',panelOverflow:'Deck'});Live.expand('Images');Live.preview('Images');}
  if(key==='looks'){set({stackStyle:'CategoryIcon',iconPack:['Glass','Neon','Pastel','Fluent'][pack++%4]});}
  if(key==='edge'){set({dock:['Right','Bottom','Left','Top'][edge++%4]});}
  if(key==='center')set({centerStacks:!Live.desk.settings.centerStacks});
  if(key==='settings'){aside.hidden=!aside.hidden;const button=buttons.get('settings');button.setAttribute('aria-expanded',String(!aside.hidden));button.setAttribute('aria-pressed',String(!aside.hidden));button.classList.toggle('active',!aside.hidden);}
 }
 close.onclick=()=>{aside.hidden=true;const button=buttons.get('settings');button.setAttribute('aria-expanded','false');button.setAttribute('aria-pressed','false');button.classList.remove('active');button.focus();};
 new MutationObserver(text).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});text();
 function wait(){
  if(window.Live?.desk&&document.getElementById('load-status').hidden){ready=true;for(const button of buttons.values())button.disabled=false;Live.set({iconSize:64});window.dispatchEvent(new Event('resize'));}
  else requestAnimationFrame(wait);
 }
 wait();
})();
