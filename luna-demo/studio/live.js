/*
 * LunaDock canlı mockup — window.Live
 * Sahne: 1920 × 1080 sahte Windows masaüstü (duvar kâğıdı + LunaDock masaüstü penceresi + görev çubuğu şeridi).
 * Motor deterministik: sabit 1/60 sn adım. Canlı sayfa gerçek zamanlı ilerler; renderAt(t) / senaryolar her seferinde
 * aynı kareyi üretir (video kareleri ve karşılaştırma ekran görüntüleri için).
 *   ?capture=<senaryo>  : arayüzsüz, yalnızca 1920 × 1080 tuval; senaryonun son karesi (Views/DesktopRenderer.cs ile aynı adlar)
 */
(function () {
  "use strict";
  const DT = 1 / 60;
  const K = window.LKit;
  const LANGS = ["en", "tr", "zh", "hi", "es", "ar", "fr", "bn", "pt", "ru", "ur", "id", "de", "ja", "mr", "vi"];

  const cv = document.getElementById("live");
  const ctx = cv.getContext("2d");
  const params = new URLSearchParams(location.search);
  const capture = params.get("capture");

  let desk = null, wallpaper = null, i18n = {}, menus = null, language = "tr";
  let ready=false;const pendingWebsiteStates=[];
  const T=key=>(i18n[language]||{})[key]||i18n.en?.[key]||key;
  let previewItem=null, previewList=[];
  function closePreview(){document.getElementById("quick-look").hidden=true;previewItem=null;cv.focus();}
  function stepPreview(delta){const i=previewList.indexOf(previewItem)+delta;if(previewList[i])showPreview(previewList[i]);}
  function showPreview(item){
    previewItem=item;
    const st=[...desk.stacks.values()].find(s=>s.items.some(it=>it.id===item.id));
    previewList=st?st.items.filter(it=>desk.canPreview(it)): [item];
    const modal=document.getElementById("quick-look"),body=document.getElementById("preview-body"),open=document.getElementById("preview-open");
    modal.hidden=false;body.replaceChildren();document.getElementById("preview-title").textContent=item.name;
    document.getElementById("preview-info").textContent=(item.file?.includes('.')?item.file.split('.').pop():item.kind).toUpperCase()+" · "+(item.size/1024).toFixed(1)+" KB";
    document.getElementById("preview-prev").disabled=previewList.indexOf(item)<=0;
    document.getElementById("preview-next").disabled=previewList.indexOf(item)>=previewList.length-1;
    open.textContent=T("Preview.Open");
    const p=item.preview;
    if(p?.type==="image"){
      const image=new Image();image.src="data/"+p.src;image.alt=item.name;body.appendChild(image);open.href="data/"+(p.file||p.src);
    }else if(p?.type==="text"){
      const text=document.createElement("pre");text.textContent=p.text;body.appendChild(text);open.href="data:text/plain;charset=utf-8,"+encodeURIComponent(p.text);
    }else{
      const image=new Image();image.src="data/"+Object.values(item.icons)[0];image.alt=item.name;image.className="preview-icon";body.appendChild(image);open.href=image.src;
    }
  }
  function updateControls(){
    const en=language!=="tr";
    document.documentElement.lang=language;
    document.title=en?"LunaDock live demo":"LunaDock canlı demo";
    document.querySelector("h1").textContent=en?"LunaDock live demo":"LunaDock canlı demo";
    document.querySelector(".sub").textContent=en?"Click a stack. Scroll to browse. Drag files to reorder. Hover a file for Quick Look.":"Yığına tıkla. Tekerlekle gezin. Sıralamak için dosyayı sürükle. Hızlı Bakış için dosyanın üzerine gel.";
    document.getElementById("tray-menu").textContent=en?"Tray menu":"Tepsi menüsü";
    document.querySelectorAll("[data-i18n]").forEach(el=>el.textContent=T(el.dataset.i18n));
    document.querySelectorAll("[data-set]").forEach(group=>{
      const prop=group.dataset.set;
      for(const button of group.querySelectorAll("button")){
        const v=button.dataset.v;
        const key=({dock:"Dock.",stackStyle:"StackStyle.",groupBy:"GroupMode.",expandMode:"Expand.",panelOverflow:"Overflow."})[prop];
        if(key)button.textContent=T(key+v);
        else if(prop==="backgroundOpacity")button.textContent=v==="0"?(en?"None":"Yok"):(en?"Dark 40%":"Koyu %40");
        else if(prop==="groupSystemIcons")button.textContent=v==="true"?(en?"Grouped":"Yığında"):(en?"Separate":"Ayrı");
        else if(prop==="centerStacks")button.textContent=v==="true"?(en?"On":"Açık"):(en?"Off":"Kapalı");
        let value=v;if(group.hasAttribute("data-num"))value=+v;else if(group.hasAttribute("data-bool"))value=v==="true";
        button.classList.toggle("on",desk.settings[prop]===value);
      }
    });
    const pack=document.getElementById("pack");for(const option of pack.options)option.textContent=T("IconPack."+option.value);pack.value=desk.settings.iconPack;
    document.getElementById("lang").value=language;
  }

  let localDataPromise;
  async function loadJson(url) {
    // Browsers block fetch(file://...). Classic local scripts are allowed without changing browser security settings.
    if(location.protocol==="file:"){
      if(!localDataPromise)localDataPromise=new Promise((resolve,reject)=>{
        const script=document.createElement("script");script.src="local-data.js";
        script.onload=()=>window.LunaDockLocalData?resolve(window.LunaDockLocalData):reject(new Error("Yerel mockup verisi bulunamadı."));
        script.onerror=()=>reject(new Error("local-data.js yüklenemedi."));
        document.head.appendChild(script);
      });
      const data=await localDataPromise;
      if(!(url in data))throw new Error("Mockup verisi eksik: "+url);
      return data[url];
    }
    const r = await fetch(url);
    if(!r.ok)throw new Error("Mockup verisi yüklenemedi: "+url+" ("+r.status+")");
    return r.json();
  }

  function menuKey(model, text) {
    const dict=i18n[model.language]||i18n.en;
    const keys=Object.keys(dict).filter(k=>dict[k]===text|| (typeof text==="string"&&dict[k].includes("{0}")&&text.startsWith(dict[k].split("{0}")[0])&&text.endsWith(dict[k].split("{0}")[1])));
    // Identical translations (e.g. Kind/Type) occur in several menus. Resolve in the source menu's context.
    const parent=model.name.replace(/-sub-\d+$/, "");
    const index=+(/-sub-(\d+)$/.exec(model.name)||[])[1];
    const prefix=parent.startsWith("stack")&&index===2 ? "Sort."
      : parent.startsWith("stack")&&index===6 ? "Color."
      : (parent==="tray"&&index===5)||(parent==="desktop"&&index===1) ? "GroupMode."
      : (parent.startsWith("stack")&&index===13)||(parent==="tray"&&index===6)||(parent==="desktop"&&index===2) ? "Expand."
      : parent==="desktop"&&index===7 ? "StackStyle." : "Menu.";
    return keys.find(k=>k.startsWith(prefix))||keys.find(k=>/^(Menu|Sort|Expand|GroupMode|StackStyle|IconPack|Color|Settings)\./.test(k))||keys[0]||"";
  }
  function menuState(model,row,target) {
    const key=menuKey(model,row.text), st=target&&target.stack, id=st&&st.key;
    const s=desk.settings, layout=desk.layout;
    const result={key};
    if(key.startsWith("GroupMode."))result.checked=s.groupBy===key.split(".")[1];
    else if(key.startsWith("Expand."))result.checked=s.expandMode===key.split(".")[1];
    else if(key.startsWith("StackStyle."))result.checked=s.stackStyle===key.split(".")[1];
    else if(key.startsWith("IconPack."))result.checked=s.stackStyle==="CategoryIcon"&&s.iconPack===key.split(".")[1];
    else if(key.startsWith("Sort.")&&id)result.checked=(layout.sort[id]||s.sortMode)===key.split(".")[1];
    else if(key==="Menu.SortReverse"&&id){result.checked=layout.reverse[id]??s.sortReverse;result.enabled=(layout.sort[id]||s.sortMode)!=="Manual";}
    else if(key==="Menu.SortDefault"&&id)result.enabled=id in layout.sort||id in layout.reverse;
    else if(key==="Color.Default"&&id)result.checked=!layout.colors[id];
    else if(key.startsWith("Color.")&&id)result.checked=layout.colors[id]===palette[key];
    else if(key==="Settings.SingleClick")result.checked=s.singleClickOpen;
    else if(key==="Menu.MoveEarlier"&&id)result.enabled=desk.stackOrder.indexOf(id)>0;
    else if(key==="Menu.MoveLater"&&id)result.enabled=desk.stackOrder.indexOf(id)<desk.stackOrder.length-1;
    else if(key==="Menu.ExpandAll"&&model.name==="desktop")result.enabled=s.expandMode==="Inline";
    else if(key==="Menu.UnhideAll"){const n=layout.hidden.length+layout.hiddenItems.length;result.enabled=n>0;result.label=(i18n[model.language]||i18n.en)[key].replace("{0}",n);}
    else if(key==="Menu.ResetPlacement"&&target&&target.item)result.enabled=target.item.id in layout.assignments||target.item.id in layout.categoryAssignments;
    if(key==="Menu.OpenAll"&&st)result.label=(i18n[model.language]||i18n.en)[key].replace("{0}",st.items.length);
    if(language!=="tr"&&!key){
      const labels={"Aç":"Open","Düzenle":"Edit","Yazdır":"Print","Sık Kullanılanlara ekle":"Add to Favorites","Birlikte aç":"Open with","Yol olarak kopyala":"Copy as path","Paylaş":"Share","Önceki Sürümleri Geri Yükle":"Restore previous versions","Gönder":"Send to","Kes":"Cut","Kopyala":"Copy","Sil":"Delete","Yeniden adlandır":"Rename","Kısayol oluştur":"Create shortcut","Özellikler":"Properties","Şuna Erişim verin":"Give access to","Yeni":"New","Terminalde Aç":"Open in Terminal","Code ile Aç":"Open with Code","Visual Studio ile aç":"Open with Visual Studio","Microsoft Defender ile tara...":"Scan with Microsoft Defender..."};
      Object.assign(labels,{"Code İle Aç":"Open with Code","Klasör":"Folder","Kısayol":"Shortcut","Bit eşlem resmi":"Bitmap image","Sıkıştırılmış Klasör":"Compressed folder","Başka bir uygulama seç":"Choose another app","Arşive ekle...":"Add to archive...","Sıkıştır ve E-Posta ile ilet...":"Compress and email...","Bu bilgisayar":"This PC","Ağ":"Network","Denetim Masası":"Control Panel","Geri Dönüşüm Kutusu":"Recycle Bin"});
      const normal=(row.text||"").replaceAll("_","");
      if(labels[normal])result.label=labels[normal];
      else if(normal.includes('Olarak Arşive Ekle'))result.label='Add to "'+(target?.item?.name||"Files")+(normal.includes('.7z')?'.7z':'.zip')+'"';
      else if(normal.includes('Olarak Sıkıştır ve E-Posta'))result.label='Compress and email "'+(target?.item?.name||"Files")+'"';
    }
    return result;
  }
  const palette={"Color.Red":"#E5484D","Color.Orange":"#F76B15","Color.Yellow":"#FFC53D","Color.Green":"#30A46C","Color.Teal":"#12A594","Color.Blue":"#0090FF","Color.Purple":"#8E4EC6","Color.Pink":"#D6409F","Color.Gray":"#8B8D98"};

  function menuAction(command) {
    const key=command.key||menuKey({name:command.menu,language:command.language},command.text);
    const target=command.target, stack=target&&target.stack;
    if(key==="Menu.Expand"&&stack)desk.expand(stack.key);
    else if(key==="Menu.Collapse"||key==="Menu.CollapseAll")desk.collapseAll();
    else if(key==="Menu.ExpandAll")desk.stackKeys.forEach(k=>desk.expand(k));
    else if(key.startsWith("GroupMode."))desk.set({groupBy:key.split(".")[1]});
    else if(key.startsWith("Expand."))desk.set({expandMode:key.split(".")[1]});
    else if(key.startsWith("IconPack."))desk.set({stackStyle:"CategoryIcon",iconPack:key.split(".")[1]});
    else if(key.startsWith("Sort.")&&stack){const mode=key.split(".")[1];if(mode==="Manual"&&!desk.layout.manual[stack.key])desk.layout.manual[stack.key]=stack.items.map(it=>it.id);desk.layout.sort[stack.key]=mode;desk.rebuild();}
    else if(key==="Menu.SortReverse"&&stack){desk.layout.reverse[stack.key]=!(desk.layout.reverse[stack.key]??desk.settings.sortReverse);desk.rebuild();}
    else if(key==="Menu.SortDefault"&&stack){delete desk.layout.sort[stack.key];delete desk.layout.reverse[stack.key];desk.rebuild();}
    else if(key==="Color.Default"&&stack){delete desk.layout.colors[stack.key];desk.rebuild();}
    else if(palette[key]&&stack){desk.layout.colors[stack.key]=palette[key];desk.rebuild();}
    else if((key==="Menu.MoveEarlier"||key==="Menu.MoveLater")&&stack){const order=desk.stackOrder.slice(),i=order.indexOf(stack.key),j=i+(key==="Menu.MoveEarlier"?-1:1);if(j>=0&&j<order.length){[order[i],order[j]]=[order[j],order[i]];desk.layout.order=order;desk.rebuild();}}
    else if(key==="Menu.HideStack"&&stack){desk.collapseAll();desk.layout.hidden.push(stack.key);desk.rebuild();}
    else if(key==="Menu.UnhideAll"){desk.layout.hidden=[];desk.layout.hiddenItems=[];desk.rebuild();}
    else if(key==="Menu.HideInStacks"&&target&&target.item){desk.layout.hiddenItems.push(target.item.id);desk.rebuild();}
    else if(key==="Menu.ResetPlacement"&&target&&target.item){delete desk.layout.assignments[target.item.id];delete desk.layout.categoryAssignments[target.item.id];desk.rebuild();}
    else if(key.startsWith("Group.")&&command.menu.startsWith("item-sub-0")&&target&&target.item){const assignments=desk.settings.groupBy==="Category"?desk.layout.categoryAssignments:desk.layout.assignments;assignments[target.item.id]=key.slice(6);desk.rebuild();}
    else if(key==="StackStyle.Pile")desk.set({stackStyle:"Pile"});
    else if(key==="Settings.SingleClick")desk.set({singleClickOpen:!desk.settings.singleClickOpen});
    else if(key==="Menu.Refresh")desk.rebuild();
    else window.dispatchEvent(new CustomEvent("lunadock:menu-action",{detail:{...command,key}}));
    updateControls();
  }

  async function start() {
    const data = await loadJson(capture||params.get("reference")==="1"?"data/desktop.json":"data/showcase.json");
    const [en, tr] = await Promise.all([loadJson("i18n/en.json"), loadJson("i18n/tr.json")]);
    i18n.en = en; i18n.tr = tr;
    const initial=LANGS.includes(params.get("lang"))?params.get("lang"):document.documentElement.lang||"tr";
    language=LANGS.includes(initial)?initial:"en";
    if(!i18n[language])i18n[language]=await loadJson(`i18n/${language}.json`);
    desk = window.LDesktop.create(data);
    desk.setLanguage(language, i18n[language], en);
    desk.rebuild();
    updateControls();
    const menuData = await loadJson("data/menus.json");
    menus = window.LMenus.create(menuData,desk,menuAction,menuState);
    menus.setLanguage(language);
    await menus.preload();
    wallpaper = new Image();
    await new Promise((ok,reject) => {
      wallpaper.onload=ok;wallpaper.onerror=()=>reject(new Error("Masaüstü arka planı yüklenemedi."));
      wallpaper.src="data/wallpaper.jpg";
    });
    // Simge yazı tipi ve ikon görselleri
    try { await document.fonts.load('28px "Segoe Fluent Icons"'); await document.fonts.load("12px \"Segoe UI\""); } catch (e) { /* yok */ }
    document.querySelector("aside").inert=false;
    document.getElementById("load-status").hidden=true;
    ready=true;for(const state of pendingWebsiteStates.splice(0))window.LunaDockDemo.set(state);
    if (capture) return runCapture(capture);
    resize();
    window.addEventListener("resize", resize);
    bindPointer();
    document.getElementById("preview-close").onclick=closePreview;
    document.getElementById("preview-prev").onclick=()=>stepPreview(-1);
    document.getElementById("preview-next").onclick=()=>stepPreview(1);
    let last = 0, acc = 0;
    function frame(ts) {
      const dt = last ? Math.min(0.1, (ts - last) / 1000) : DT; last = ts;
      acc += dt;
      while (acc >= DT) { desk.step(DT); acc -= DT; }
      render();
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  let scale = 1;
  function resize() {
    const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.height * dpr);
    scale = cv.width / 1920;
  }

  function render() {
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    ctx.clearRect(0, 0, 1920, 1080);
    if (wallpaper && wallpaper.naturalWidth) ctx.drawImage(wallpaper, 0, 0, 1920, 1080);
    desk.draw(ctx);
    // Görev çubuğu şeridi (karşılaştırma görüntüsündeki ile aynı düz şerit)
    ctx.fillStyle = "rgba(28,28,28,0.9216)";
    ctx.fillRect(0, window.LDesktop.WORK_H, 1920, 1080 - window.LDesktop.WORK_H);
    if (menus) menus.draw(ctx);
  }

  function bindPointer() {
    let down=null, dragging=false;
    function activate(result){if(result?.preview||result?.open)showPreview(result.preview||result.open);}
    const toDesk = (e) => { const r = cv.getBoundingClientRect(); return [((e.clientX - r.left) / r.width) * 1920, ((e.clientY - r.top) / r.height) * 1080]; };
    cv.addEventListener("pointermove", (e) => { const p = toDesk(e);if(down&&Math.hypot(p[0]-down[0],p[1]-down[1])>6&&!dragging)dragging=desk.beginDrag(...down);if(dragging){desk.moveDrag(...p);return;} if (!menus.pointerMove(...p)) desk.pointerMove(p[0], p[1]); });
    cv.addEventListener("pointerleave", () => desk.pointerMove(null));
    cv.addEventListener("pointerdown", (e) => { if(e.button!==0)return; const p = toDesk(e); if(!menus.click(...p)){down=p;cv.setPointerCapture(e.pointerId);} });
    cv.addEventListener("pointerup",e=>{if(e.button!==0)return;const p=toDesk(e);if(dragging)desk.endDrag();else if(down)activate(desk.click(...p));down=null;dragging=false;});
    cv.addEventListener("pointercancel",()=>{desk.endDrag(false);down=null;dragging=false;});
    cv.addEventListener("contextmenu", (e) => {e.preventDefault();const p=toDesk(e),h=desk.hit(...p); menus.open(h&&h.t?(h.t.type==="stack"?(h.t.stack.expanded?"stack-open":"stack"):"item"):"desktop",...p,h&&h.t);});
    window.addEventListener("keydown",e=>{if(!document.getElementById("quick-look").hidden){if(e.key==="Escape"){closePreview();e.preventDefault();}else if(e.key==="ArrowLeft"||e.key==="ArrowRight"){stepPreview(e.key==="ArrowRight"?1:-1);e.preventDefault();}return;}if(menus.keydown(e.key))e.preventDefault();else if(e.code==="Space"&&desk.focused){showPreview(desk.focused.item);e.preventDefault();}});
    cv.addEventListener("wheel", (e) => { const p = toDesk(e); if (menus.wheel(...p,e.deltaY)||desk.wheel(p[0], p[1], e.deltaY)) e.preventDefault(); }, { passive: false });
  }

  // ───────── Senaryolar (Views/DesktopRenderer.cs ile aynı adlar ve ayarlar) ─────────
  function scenarios() {
    const base = { language: "tr", dock: "Top", iconSize: 48, stackStyle: "Pile", expandMode: "Auto", panelOverflow: "Deck",
      groupBy: "Kind", sortMode: "DateModified", backgroundOpacity: 0, groupSystemIcons: true, marginLeft: 12, marginTop: 12, marginRight: 12, marginBottom: 12 };
    const list = {};
    for (const dock of ["Right", "Left", "Top", "Bottom"]) list["dock-" + dock.toLowerCase()] = { s: { ...base, dock } };
    for (const size of [48, 56, 64, 80]) list["size-" + size] = { s: { ...base, iconSize: size } };
    for (const pack of window.LDesktop.ICON_PACKS) list["pack-" + pack.toLowerCase()] = { s: { ...base, stackStyle: "CategoryIcon", iconPack: pack } };
    list["group-date"] = { s: { ...base, groupBy: "Date" } };
    list["background-dark"] = { s: { ...base, backgroundColor: "#000000", backgroundOpacity: 0.4 } };
    for (const ov of ["Wrap", "Scroll", "Deck"]) list["open-panel-" + ov.toLowerCase()] = { s: { ...base, panelOverflow: ov }, expand: ["Images"] };
    list["open-inline"] = { s: { ...base, expandMode: "Inline" }, expand: ["Images"] };
    for (const dock of ["Right", "Left", "Bottom"]) list["open-panel-deck-" + dock.toLowerCase()] = { s: { ...base, dock }, expand: ["Images"] };
    return list;
  }

  function play(name) {
    const sc = scenarios()[name];
    if (!sc) throw new Error("senaryo yok: " + name);
    desk.set(sc.s);
    for (let i = 0; i < 150; i++) desk.step(DT);              // 2.5 sn (DesktopRenderer: Wait(2500))
    for (const key of sc.expand || []) { desk.expand(key); for (let i = 0; i < 72; i++) desk.step(DT); } // 1.2 sn
  }

  async function runCapture(name) {
    cv.width = 1920; cv.height = 1080; scale = 1;
    const srcs = [];
    desk.data.items.forEach((it) => Object.values(it.icons).forEach((src) => srcs.push("data/" + src)));
    await K.preload(srcs);
    if (name.startsWith("menu-")) {
      const model=menus.scene(name);if(!model)throw new Error("menu scenario missing: "+name);
      await window.Live.language(model.language);
      play("dock-top");
      if(model.name.startsWith("stack-open")){desk.expand("Images");for(let i=0;i<72;i++)desk.step(DT);}
      menus.capture(name);
    } else play(name);
    // Görsellerin yüklenmesini bekle (aynı kareyi yeniden çizer; zaman ilerlemez)
    for (let i = 0; i < 40; i++) { render(); await new Promise((r) => setTimeout(r, 50)); }
    render();
    document.title = "ready:" + name;
  }

  window.Live = {
    get desk() { return desk; },
    get menus() {return menus;},
    set(patch) { desk.set(patch); updateControls(); },
    expand(key) { desk.expand(key); },
    collapse() { desk.collapseAll(); },
    preview(key,index=0) { const item=desk.stacks.get(key)?.items[index];if(item)showPreview(item); },
    dismissPreview:closePreview,
    async language(code) {
      if (!i18n[code]) i18n[code] = await loadJson(`i18n/${code}.json`);
      desk.setLanguage(code, i18n[code], i18n.en); desk.rebuild();
      language=code;if(menus)menus.setLanguage(code);
      updateControls();if(previewItem)showPreview(previewItem);
    },
    scenarios: () => [...Object.keys(scenarios()),...menus.scenarios()],
    play,
    /** Video: t saniyedeki kare, her zaman aynı (sıfırdan 1/60 adımla). */
    renderAt(name, t) { play(name); for (let i = 0; i < Math.round(t / DT); i++) desk.step(DT); render(); },
    LANGS,
  };
  // Compatibility with the published site's feature explorer / scroll-story controls.
  window.LunaDockDemo={
    set(options){
      if(!ready){pendingWebsiteStates.push(options);return;}
      const patch={},cap=v=>v[0].toUpperCase()+v.slice(1);
      if(options.edge)patch.dock=cap(options.edge);
      if(options.group)patch.groupBy=({kind:"Kind",date:"Date",category:"Category"})[options.group];
      if(options.style)patch.stackStyle=options.style==="pile"?"Pile":"CategoryIcon";
      if(options.pack)patch.iconPack=options.pack;
      if(options.overflow)patch.panelOverflow=cap(options.overflow);
      for(const key of ["centerStacks","iconSize","expandMode"])if(options[key]!==undefined)patch[key]=options[key];
      if(Object.keys(patch).length)window.Live.set(patch);
      if(options.open===null)desk.collapseAll();
      else if(options.open){const key=({images:"Images",documents:"Documents",games:"Games",music:"Music",folders:"Folders",today:"Today"})[options.open]||options.open;desk.expand(key);}
      if(options.deck!==undefined&&desk.panel){desk.step(DT);desk.panel.deckTarget=K.clamp(options.deck*desk.panel.deckTile,0,desk.panel.deckMax||0);}
    },
    getState:()=>desk?{...desk.settings}:null
  };
  function boot(){start().catch(error=>{
    console.error(error);
    const status=document.getElementById("load-status");status.hidden=false;
    status.textContent="Mockup yüklenemedi. "+error.message;
    document.documentElement.dataset.loadState="error";
  });}
  if (document.readyState === "loading") window.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
