/*
 * Native menu mockup. Sources: Themes/Menus.xaml, MainWindow.BuildStackMenu/BuildBackgroundEntries/BuildItemEntries,
 * App.BuildTrayMenu, Interop/WpfShellMenu.cs, AcrylicPopups.cs. Geometry/row measurements are exported by
 * Views/MenuRenderer.cs and MockupVector.cs from those actual controls; no replacement icon library is used.
 */
(function () {
  "use strict";
  const K = window.LKit;
  function create(data, desk, action, resolveRow) {
    const paths = new Map();
    const chain = [];
    const backdrop=document.createElement("canvas"), blurred=document.createElement("canvas");
    backdrop.width=blurred.width=1920;backdrop.height=blurred.height=1080;
    const backdropContext=backdrop.getContext("2d"),blurContext=blurred.getContext("2d");
    let language = "tr", context = null, captureMode = false;
    function state(model, row, target=context) {
      return { checked: row.isChecked, enabled: row.enabled, ...(captureMode || !resolveRow ? {} : resolveRow(model, row, target)) };
    }
    function path(id) {
      if (!paths.has(id)) {
        const source = data.paths[id] || id || "";
        const match = /^F([01])\s*/.exec(source);
        paths.set(id, { shape: new Path2D(source.replace(/^F[01]\s*/, "")), rule: match && match[1] === "0" ? "evenodd" : "nonzero" });
      }
      return paths.get(id);
    }
    function brush(c, b) { return b && b.color ? K.wpfColor(b.color).css : "transparent"; }
    function vector(c, node) {
      if (!node) return;
      c.save();
      if (node.matrix) c.transform(...node.matrix);
      c.globalAlpha *= node.opacity === undefined ? 1 : node.opacity;
      if (node.clip) { const p = path(node.clip); c.clip(p.shape, p.rule); }
      if (node.type === "group") (node.children || []).forEach(n => vector(c, n));
      else if (node.type === "path") {
        const p = path(node.path);
        if (node.fill) { c.save(); c.globalAlpha *= node.fill.opacity === undefined ? 1 : node.fill.opacity; c.fillStyle = brush(c, node.fill); c.fill(p.shape, p.rule); c.restore(); }
        if (node.stroke && node.thickness) {
          c.strokeStyle = brush(c, node.stroke); c.lineWidth = node.thickness;
          if (node.dash) c.setLineDash(node.dash.map(v => v * node.thickness));
          c.lineDashOffset = (node.dashOffset || 0) * node.thickness; c.stroke(p.shape);
        }
      } else if (node.type === "image") {
        const image = K.img("data/" + node.src); if (image) c.drawImage(image, ...node.rect);
      }
      c.restore();
    }
    function scene(name) { return data.scenes[name] || null; }
    function root(kind) { return scene(`menu-${kind}-${language}`) || scene(`menu-${kind}-en`); }
    function close() { chain.length = 0; }
    function open(kind, x, y, target) {
      close(); captureMode = false; context = target || null;
      desk.pointerMove(null);
      const model = root(kind); if (!model) return false;
      chain.push({ model, x: K.clamp(x, 0, 1920-model.width), y: K.clamp(y, 0, 1032-model.height), hover: -1, scroll:0 });
      return true;
    }
    function at(x, y) {
      for (let i = chain.length-1; i >= 0; i--) {
        const m = chain[i];
        if (x >= m.x && x < m.x+m.model.width && y >= m.y && y < m.y+m.model.height) {
          const v=m.model.viewport||[0,0,m.model.width,m.model.height];
          const row = y-m.y<v[1]||y-m.y>=v[1]+v[3] ? null : m.model.rows.find(r => x-m.x >= r.rect[0] && x-m.x < r.rect[0]+r.rect[2] && y-m.y+(m.scroll||0) >= r.rect[1] && y-m.y+(m.scroll||0) < r.rect[1]+r.rect[3]);
          return { m, row, level: i };
        }
      }
      return null;
    }
    function pointerMove(x,y) {
      if (!chain.length) return false;
      const h = at(x,y); if (!h) return true;
      const row = h.row;
      const current = row && state(h.m.model,row);
      h.m.hover = row && !row.separator && current.enabled ? row.index : -1;
      if (row && row.hasItems && current.enabled) {
        const sub = scene(`menu-${h.m.model.name}-sub-${row.index}-${h.m.model.language}`);
        if (sub && (!chain[h.level+1] || chain[h.level+1].model !== sub)) {
          chain.length = h.level+1;
          let sx = h.m.x+h.m.model.width+4;
          if (sx+sub.width>1920) sx=h.m.x-sub.width-4;
          chain.push({ model:sub,x:sx,y:K.clamp(h.m.y+row.rect[1]-(h.m.scroll||0)-5,0,1032-sub.height),hover:-1,scroll:0 });
        }
      } else if (row) chain.length = h.level+1;
      return true;
    }
    function wheel(x,y,delta) {
      if(!chain.length)return false;
      const h=at(x,y);
      if(h){h.m.scroll=K.clamp((h.m.scroll||0)+Math.sign(delta)*90,0,h.m.model.scrollMax||0);chain.length=h.level+1;pointerMove(x,y);}
      return true;
    }
    function keydown(key) {
      if(!chain.length)return false;
      if(key==="Escape"){close();return true;}
      if(key==="ArrowLeft"){if(chain.length>1)chain.pop();return true;}
      const m=chain[chain.length-1], rows=m.model.rows.filter(r=>!r.separator&&state(m.model,r).enabled);
      if(key==="ArrowDown"||key==="ArrowUp"){
        const index=rows.findIndex(r=>r.index===m.hover),step=key==="ArrowDown"?1:-1;
        const r=rows[(index<0?(step>0?0:rows.length-1):(index+step+rows.length)%rows.length)];
        if(!r)return true;
        m.hover=r.index;
        const v=m.model.viewport||[0,0,m.model.width,m.model.height];
        if(r.rect[1]-(m.scroll||0)<v[1])m.scroll=r.rect[1]-v[1];
        else if(r.rect[1]+r.rect[3]-(m.scroll||0)>v[1]+v[3])m.scroll=r.rect[1]+r.rect[3]-v[1]-v[3];
        m.scroll=K.clamp(m.scroll||0,0,m.model.scrollMax||0);
        return true;
      }
      if(key==="Enter"||key==="ArrowRight"){
        const row=rows.find(r=>r.index===m.hover);
        if(row){const x=m.x+row.rect[0]+5,y=m.y+row.rect[1]-(m.scroll||0)+row.rect[3]/2;if(key==="Enter")click(x,y);else if(row.hasItems)pointerMove(x,y);}
        return true;
      }
      return false;
    }
    function click(x,y) {
      if (!chain.length) return false;
      const h = at(x,y);
      if (!h) { close(); return true; }
      const current = h.row && state(h.m.model,h.row);
      if (h.row && !h.row.separator && current.enabled && !h.row.hasItems) {
        const selected = { text:h.row.text,checked:current.checked,key:current.key,menu:h.m.model.name,language:h.m.model.language,target:context };
        close(); if (action) action(selected);
      } else pointerMove(x,y);
      return true;
    }
    function draw(c) {
      if(chain.length&&!captureMode){
        // Freeze the current composed desktop before drawing any popup. Menu motion must not expose an old fixture.
        backdropContext.clearRect(0,0,1920,1080);backdropContext.drawImage(c.canvas,0,0,1920,1080);
        blurContext.clearRect(0,0,1920,1080);blurContext.filter="blur(10px)";blurContext.drawImage(backdrop,0,0);blurContext.filter="none";
      }
      for (const m of chain) {
        c.save(); c.translate(m.x,m.y);
        K.roundRect(c,0,0,m.model.width,m.model.height,8); c.clip();
        const bg=captureMode?K.img("data/"+m.model.blurSrc):blurred;
        if (bg) c.drawImage(bg,-m.x,-m.y,1920,1080);
        c.fillStyle=K.wpfColor(m.model.tint).css; c.fillRect(0,0,m.model.width,m.model.height);
        vector(c,m.model.body);
        const thumb=m.model.scrollThumb;
        if(thumb){c.save();c.translate(thumb.origin[0],thumb.origin[1]+thumb.travel*(m.scroll||0)/m.model.scrollMax);vector(c,thumb.drawing);c.restore();}
        c.save(); const viewport=m.model.viewport||[0,0,m.model.width,m.model.height];c.beginPath();c.rect(...viewport);c.clip();c.translate(0,-(m.scroll||0));
        for (const row of m.model.rows) {
          const current = state(m.model,row);
          if (row.index === m.hover && current.enabled && !row.separator) {
            c.fillStyle="rgba(255,255,255,0.12156862745)"; K.roundRect(c,...row.rect,5); c.fill();
          }
          const drawing = captureMode || row.separator ? row.normal : row.states?.[`e${+!!current.enabled}c${+!!current.checked}`] || row.normal;
          c.save(); c.translate(...row.origin);
          if(current.label!==undefined&&row.withoutHeader){
            vector(c,row.withoutHeader);
            c.font=K.font(row.header.fontSize,current.checked?600:400);c.textBaseline="alphabetic";c.textAlign="left";
            c.fillStyle=current.enabled?"#FFFFFF":"rgba(168,168,176,0.6)";
            c.fillText(current.label,row.header.point[0],row.header.point[1]+12.95);
          }else vector(c,drawing);
          c.restore();
        }
        c.restore();
        c.restore();
      }
    }
    const sources = new Set();
    function collect(n) { if (!n || typeof n !== "object") return; if (n.src) sources.add("data/"+n.src); for (const v of Object.values(n)) { if (Array.isArray(v)) v.forEach(collect); else if (v && typeof v === "object") collect(v); } }
    Object.values(data.scenes).forEach(s => { sources.add("data/"+s.blurSrc); collect(s.body); s.rows.forEach(collect); });
    return { draw,open,close,click,pointerMove,scene,wheel,keydown,rowState:state,
      get isOpen() {return chain.length>0;},
      setLanguage(code) {language=code;close();},
      capture(id) {const m=scene(id);close();captureMode=true;if(m)chain.push({model:m,x:m.x,y:m.y,hover:-1});return !!m;},
      scenarios:()=>Object.keys(data.scenes), preload:()=>K.preload([...sources]),
      get chain(){return chain;}, vector };
  }
  window.LMenus={create};
})();
