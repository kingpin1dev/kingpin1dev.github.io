/*
 * LunaDock masaüstü (yığınlar) — window.LDesktop
 * Kaynaklar (sayılar koddan birebir):
 *   MainWindow.xaml           kutucuk şablonları (TileRoot 8 px köşe, 4 px kenar, yazı 12 px + gölge 1/4/0.9,
 *                             ikon gölgesi 2/6/0.45, üst üste ikonlar ve fare üstü yelpaze animasyonu,
 *                             açık yığının "kapat" kutusu, fare üstü #1FFFFFFF, bırakma hedefi #8840A0FF)
 *   MainWindow.xaml.cs        ApplyAppearance (kutucuk ölçüleri), ApplyDock, UpdateMargins, Rebuild/RefreshTiles,
 *                             PositionPanel (kenar 4, kaydırma çubuğu 18), AnimatePanel (0.85↔1, 180/120 ms CubicEase),
 *                             ItemTile_Loaded (14 ms aralık, en fazla 280 ms, 180 ms, 0.6→1), CollapseAsync (120 ms, 0.7),
 *                             Kaydır modu (0.2 yaklaşma, 36 px solma)
 *   Views/AvoidingWrapPanel.cs dizilim (widget engeli yok: mockup'ta masaüstü widget'ı yok)
 *   Views/DeckPanel.cs        deste (kart aralığı 7, derinlik 4, ölçek 0.07, solma 0.15, 0.2 yay)
 *   Services/MarginFit.cs     kenar boşluğu sığdırma
 *   Services/Grouping.cs, ItemSorter.cs  gruplama ve sıralama
 *   Services/IconPacks.cs     kategori ikonu görünümleri (25 paket)
 * Tüm ölçüler masaüstü pikseli (WPF DIP, %100). Pencere = çalışma alanı 1920 × 1032 (görev çubuğu 48).
 */
(function () {
  "use strict";
  const K = window.LKit;
  const { clamp, ease, Anim, roundRect, font, ICON_FONT, measure, wrapLines, ellipsize, shadow, noShadow, img, wpfColor, wpfRound } = K;

  /**
   * Segoe Fluent Icons tek karakter: satır yüksekliği = genişlik = taban çizgisi = yazı boyutu (WPF FormattedText ile
   * ölçüldü). TextBlock kutuda ortalanır, konum yerleşim yuvarlamasıyla tam piksele oturur.
   */
  function iconGlyph(c, glyph, x, y, box, size) {
    c.font = `${size}px ${ICON_FONT}`;
    c.textAlign = "left"; c.textBaseline = "alphabetic";
    c.fillText(glyph, x + wpfRound((box - size) / 2), y + wpfRound((box - size) / 2) + size);
  }

  const WORK_W = 1920, WORK_H = 1032;
  const ICON_SIZES = [48, 56, 64, 80];

  // ───────────────────────── Ayarlar (Services/AppSettings.cs varsayılanları) ─────────────────────────
  function defaultSettings() {
    return {
      language: "tr", dock: "Top", iconSize: 48, stackStyle: "Pile", iconPack: "Fluent",
      expandMode: "Auto", panelOverflow: "Deck", groupBy: "Kind", sortMode: "DateModified", sortReverse: false,
      backgroundColor: "#000000", backgroundOpacity: 0, groupSystemIcons: true, centerStacks: false,
      marginLeft: 12, marginTop: 12, marginRight: 12, marginBottom: 12, singleClickOpen: true,
    };
  }

  // ───────────────────────── Çeviriler (Services/L.cs: eksik anahtar İngilizceden) ─────────────────────────
  const I18N = { dict: {}, en: {} };
  const T = (key) => (I18N.dict[key] !== undefined ? I18N.dict[key] : I18N.en[key] !== undefined ? I18N.en[key] : key);
  const F = (key, ...args) => T(key).replace(/\{(\d+)\}/g, (_, i) => String(args[+i]));

  // ───────────────────────── Gruplama (Services/Grouping.cs) ─────────────────────────
  const DATE_ORDER = ["Today", "Yesterday", "Previous7Days", "Previous30Days", "ThisYear", "Older"];
  function dateBucket(modified, now) {
    const day = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
    const today = day(now), m = day(modified), D = 86400000;
    if (m >= today) return "Today";
    if (m === today - D) return "Yesterday";
    if (m > today - 7 * D) return "Previous7Days";
    if (m > today - 30 * D) return "Previous30Days";
    if (modified.getFullYear() === now.getFullYear()) return "ThisYear";
    return "Older";
  }
  function keyFor(item, mode, now) {
    if (item.kind === "System") return "System";
    if (mode === "Date") return dateBucket(item.modifiedDate, now);
    if (mode === "Category") return item.category || item.kind;
    return item.kind;
  }
  const nameCompare = (a, b) => a.localeCompare(b, I18N.locale || "tr", { sensitivity: "accent" });

  // ItemSorter.Sort: tarih/boyutta en yeni/büyük önce, ad/türde A→Z; ters çevrilebilir; ThenBy ad.
  function sortItems(list, mode, reverse) {
    const by = {
      Name: (a, b) => nameCompare(a.name, b.name),
      Kind: (a, b) => a.ext.localeCompare(b.ext) || nameCompare(a.name, b.name),
      Size: (a, b) => b.size - a.size,
      DateCreated: (a, b) => b.createdDate - a.createdDate,
      DateModified: (a, b) => b.modifiedDate - a.modifiedDate,
    }[mode] || ((a, b) => b.modifiedDate - a.modifiedDate);
    const sign = reverse ? -1 : 1;
    return list.slice().sort((a, b) => sign * by(a, b) || nameCompare(a.name, b.name));
  }

  // ───────────────────────── İkon paketleri (Services/IconPacks.cs) ─────────────────────────
  const C = (r, g, b, a) => ({ r, g, b, a: a === undefined ? 1 : a });
  const css = (c) => `rgba(${c.r},${c.g},${c.b},${c.a.toFixed(4)})`;
  const mix = (a, b, t) => C(Math.trunc(a.r + (b.r - a.r) * t), Math.trunc(a.g + (b.g - a.g) * t), Math.trunc(a.b + (b.b - a.b) * t));
  const WHITE = C(255, 255, 255), BLACK = C(0, 0, 0);
  const solid = (c) => ({ kind: "solid", c });
  const argb = (a, r, g, b) => solid(C(r, g, b, a / 255));
  // LinearGradientBrush(c1, c2, açı): StartPoint (0,0), EndPoint (cos, sin) — kutuya göre.
  const angled = (c1, c2, deg) => ({ kind: "linear", x0: 0, y0: 0, x1: Math.cos(deg * Math.PI / 180), y1: Math.sin(deg * Math.PI / 180), stops: [[0, c1], [1, c2]] });
  const vertical = (top, bottom) => ({ kind: "linear", x0: 0, y0: 0, x1: 0, y1: 1, stops: [[0, top], [1, bottom]] });
  const diagonal = (a, b, c) => ({ kind: "linear", x0: 0, y0: 0, x1: 1, y1: 1, stops: [[0, a], [0.6, b], [1, c]] });
  const glossy = (c) => ({ kind: "linear", x0: 0, y0: 0, x1: 0, y1: 1, stops: [[0, mix(c, WHITE, 0.45)], [0.48, mix(c, WHITE, 0.15)], [0.52, c], [1, mix(c, BLACK, 0.2)]] });
  const hex = (h) => { const w = wpfColor(h); return C(w.r, w.g, w.b, w.a); };

  const GlassFill = argb(0x38, 255, 255, 255), GlassBorder = argb(0x70, 255, 255, 255);
  const LightFill = argb(0xF2, 255, 255, 255), LightBorder = argb(0x22, 0, 0, 0);
  const DarkFill = solid(C(0x1F, 0x24, 0x2E)), NeonFill = argb(0xE6, 0x0E, 0x10, 0x18);
  const GlossyBorder = argb(0x99, 255, 255, 255), MonoGlyph = solid(C(0x1A, 0x1A, 0x1A));
  const FrostedFill = argb(0x8C, 0x10, 0x12, 0x18), FrostedBorder = argb(0x59, 255, 255, 255);
  const MidnightFill = solid(C(0x0F, 0x17, 0x2A)), ClayBorder = argb(0xB3, 255, 255, 255);
  const RetroFill = solid(C(0xF4, 0xEB, 0xD0)), RetroInk = solid(C(0x4A, 0x34, 0x28));
  const TRANSPARENT = argb(0, 0, 0, 0);

  const ICON_PACKS = ["Fluent", "Glass", "Light", "Circle", "Gradient", "Minimal", "Outline", "Neon", "Pastel", "Dark", "Duotone", "Glossy",
    "Mono", "Leaf", "Drop", "Sharp", "Ring", "Sunset", "Ocean", "Aurora", "Frosted", "Midnight", "Clay", "Retro", "ColorGlyph"];

  /** IconPacks.Create: arka plan, simge rengi, kenar, kenar kalınlığı, köşeler (sol üst, sağ üst, sağ alt, sol alt). */
  function packLook(pack, color, size) {
    const corner = Math.round(size * 0.25);
    const all = (r) => [r, r, r, r];
    const L = (bg, fg, border, th, cr) => ({ bg, fg, border, th, cr });
    switch (pack) {
      case "Glass": return L(GlassFill, solid(WHITE), GlassBorder, 1, all(corner));
      case "Light": return L(LightFill, solid(color), LightBorder, 1, all(corner));
      case "Circle": return L(solid(color), solid(WHITE), TRANSPARENT, 0, all(size / 2));
      case "Gradient": return L(angled(mix(color, WHITE, 0.35), mix(color, BLACK, 0.25), 45), solid(WHITE), TRANSPARENT, 0, all(corner * 1.2));
      case "Minimal": return L(TRANSPARENT, solid(WHITE), TRANSPARENT, 0, all(0));
      case "Outline": return L(argb(0x26, 0, 0, 0), solid(mix(color, WHITE, 0.15)), solid(mix(color, WHITE, 0.15)), 2, all(corner));
      case "Neon": return L(NeonFill, solid(mix(color, WHITE, 0.25)), solid(mix(color, WHITE, 0.25)), 1.5, all(corner));
      case "Pastel": return L(solid(mix(color, WHITE, 0.65)), solid(mix(color, BLACK, 0.35)), TRANSPARENT, 0, all(corner));
      case "Dark": return L(DarkFill, solid(mix(color, WHITE, 0.2)), TRANSPARENT, 0, all(corner));
      case "Duotone": return L(solid(C(color.r, color.g, color.b, 0x55 / 255)), solid(mix(color, WHITE, 0.3)), TRANSPARENT, 0, all(corner));
      case "Glossy": return L(glossy(color), solid(WHITE), GlossyBorder, 1, all(corner));
      case "Mono": return L(LightFill, MonoGlyph, LightBorder, 1, all(corner));
      case "Leaf": return L(solid(color), solid(WHITE), TRANSPARENT, 0, [size * 0.45, 2, size * 0.45, 2]);
      case "Drop": return L(solid(color), solid(WHITE), TRANSPARENT, 0, [size / 2, size / 2, 3, size / 2]);
      case "Sharp": return L(solid(color), solid(WHITE), TRANSPARENT, 0, all(2));
      case "Ring": return L(argb(0x33, 0, 0, 0), solid(mix(color, WHITE, 0.2)), solid(mix(color, WHITE, 0.2)), 2.5, all(size / 2));
      case "Sunset": return L(diagonal(color, C(0xFF, 0x7A, 0x59), C(0xE1, 0x3D, 0x7A)), solid(WHITE), TRANSPARENT, 0, all(corner));
      case "Ocean": return L(vertical(mix(color, WHITE, 0.2), C(0x1E, 0x3A, 0x8A)), solid(WHITE), TRANSPARENT, 0, all(corner));
      case "Aurora": return L(diagonal(color, C(0x14, 0xB8, 0xA6), C(0x7C, 0x3A, 0xED)), solid(WHITE), TRANSPARENT, 0, all(corner));
      case "Frosted": return L(FrostedFill, solid(WHITE), FrostedBorder, 1, all(corner));
      case "Midnight": return L(MidnightFill, solid(mix(color, WHITE, 0.25)), solid(C(color.r, color.g, color.b, 0x80 / 255)), 1, all(corner));
      case "Clay": return L(vertical(mix(color, WHITE, 0.55), mix(color, WHITE, 0.35)), solid(mix(color, BLACK, 0.3)), ClayBorder, 2, all(corner * 1.4));
      case "Retro": return L(RetroFill, RetroInk, RetroInk, 2.5, all(4));
      case "ColorGlyph": return L(TRANSPARENT, solid(mix(color, WHITE, 0.15)), TRANSPARENT, 0, all(0));
      default: return L(solid(color), solid(WHITE), TRANSPARENT, 0, all(corner));
    }
  }
  function paint(c, brush, x, y, w, h) {
    if (brush.kind === "solid") return css(brush.c);
    const g = c.createLinearGradient(x + brush.x0 * w, y + brush.y0 * h, x + brush.x1 * w, y + brush.y1 * h);
    brush.stops.forEach(([o, col]) => g.addColorStop(o, css(col)));
    return g;
  }

  // ───────────────────────── Deste (Views/DeckPanel.cs Compute) ─────────────────────────
  const CARD_SPACING = 7, PILE_DEPTH = 4;
  function deckCompute(count, tile, length, offset) {
    const cards = new Array(count);
    if (count === 0 || tile <= 0) return { cards, band: 0, maxOffset: 0 };
    if (count * tile <= length + 0.5) {
      for (let i = 0; i < count; i++) cards[i] = { pos: i * tile, depth: 0 };
      return { cards, band: 0, maxOffset: 0 };
    }
    const band = Math.min(CARD_SPACING * PILE_DEPTH, Math.max(0, (length - tile) / 2));
    const maxOffset = Math.max(0, count * tile + band - length);
    offset = clamp(offset, 0, maxOffset);
    const ws = band * Math.min(1, offset / tile);
    const we = length - band * Math.min(1, (maxOffset - offset) / tile);
    for (let i = 0; i < count; i++) {
      const x = ws + i * tile - offset;
      if (x < ws - 0.01) { const d = (ws - x) / tile; cards[i] = { pos: Math.max(0, ws - CARD_SPACING * d), depth: -d }; }
      else if (x + tile > we + 0.01) { const d = (x + tile - we) / tile; cards[i] = { pos: Math.min(length - tile, we - tile + CARD_SPACING * d), depth: d }; }
      else cards[i] = { pos: x, depth: 0 };
    }
    return { cards, band, maxOffset };
  }

  // Kare hızından bağımsız yaklaşma: kalan yolun %20'si / 60 Hz kare (DeckPanel.OnFrame, OnPanelScrollFrame).
  const approach = (cur, target, dt) => cur + (target - cur) * (1 - Math.pow(0.8, clamp(dt / (1 / 60), 0.25, 4)));

  // ───────────────────────── MarginFit ─────────────────────────
  function fit(a, b, max) {
    a = Math.max(0, a); b = Math.max(0, b); max = Math.max(0, max);
    let excess = a + b - max;
    if (excess <= 0) return [a, b];
    const first = Math.min(excess, Math.abs(a - b));
    if (a >= b) a -= first; else b -= first;
    excess -= first;
    return [Math.max(0, a - excess / 2), Math.max(0, b - excess / 2)];
  }

  // ───────────────────────── Masaüstü ─────────────────────────
  function create(data) {
    const S = defaultSettings();
    const D = {
      data, settings: S, now: 0, nowDate: new Date(2026, 11, 3, 12, 0, 0),
      layout: { order: [], expanded: [], colors: {}, sort: {}, reverse: {}, manual: {}, hidden: [], hiddenItems: [], assignments: {}, categoryAssignments: {} },
      stacks: new Map(), stackOrder: [], tiles: [], panelTiles: [], itemTiles: new Map(),
      panel: null, pointer: null, hover: null, pressed: null,
    };

    const items = data.items.map((it) => Object.assign({}, it, {
      modifiedDate: new Date(it.modified), createdDate: new Date(it.created),
      ext: it.file && !it.isDirectory ? (it.file.match(/\.[^.]+$/) || [""])[0].toLowerCase() : "",
    }));

    const metrics = () => {
      const size = S.iconSize;
      return { size, box: size + 8, tw: size + 40, th: size + 62, glyph: Math.round(size * 0.48) };
    };
    // MainWindow.IconPixelSize = ⌈IconSize × DPI ölçeği⌉: ekran ölçeğine göre 1x ya da 2x varlık. O boyut Windows'tan
    // gelmediyse aynı ölçekte bir büyüğe, sonra diğer ölçeğe düşülür.
    const iconOf = (item, size) => {
      const icons = item.icons, scale = (window.devicePixelRatio || 1) > 1 ? 2 : 1, other = 3 - scale;
      const pick = (sc) => ICON_SIZES.filter((s) => s >= size).map((s) => icons[`${s}@${sc}x`]).find(Boolean);
      const rel = pick(scale) || pick(other) || Object.values(icons)[0];
      return rel ? "data/" + rel : null;
    };
    const stackColor = (key) => {
      const custom = D.layout.colors[key];
      if (custom) return hex(custom);
      const s = data.stacks[key];
      return hex(s ? s.color : "#6B7280");
    };
    const stackTitle = (key) => T("Group." + key);
    const stackSubtitle = (n) => (n === 1 ? T("Stack.OneItem") : F("Stack.Items", n));
    const usePanel = () => S.expandMode !== "Inline";
    const panelDirection = () => (S.expandMode !== "Auto" ? S.expandMode
      : { Left: "Right", Top: "Down", Bottom: "Up", Right: "Left" }[S.dock]);

    // Rebuild: grupla, sırala (Grouping.Group + ItemSorter.Sort)
    function rebuild() {
      const groups = new Map();
      for (const it of items) {
        if(D.layout.hiddenItems.includes(it.id))continue;
        const assignments=S.groupBy==="Category"?D.layout.categoryAssignments:D.layout.assignments;
        const key = assignments[it.id] || keyFor(it, S.groupBy, D.nowDate);
        if (!groups.has(key)) groups.set(key, []);
        groups.get(key).push(it);
      }
      const orderOf = (key) => { const i = D.layout.order.indexOf(key); return i >= 0 ? i : 100000 + defaultOrder(key); };
      const keys = [...groups.keys()].filter(key => !D.layout.hidden.includes(key)).sort((a, b) => orderOf(a) - orderOf(b) || (a < b ? -1 : a > b ? 1 : 0));
      D.stackOrder = keys;
      const alive = new Set();
      for (const key of keys) {
        alive.add(key);
        let st = D.stacks.get(key);
        if (!st) {
          st = { key, expanded: false, rot2: Anim(0), move2: Anim(4.5), rot3: Anim(0), move3: Anim(9), hoverOver: Anim(0) };
          D.stacks.set(key, st);
        }
        const mode = D.layout.sort[key] || S.sortMode;
        const manual=D.layout.manual[key]||[];
        st.items = mode === "Manual" ? groups.get(key).slice().sort((a,b)=>(manual.indexOf(a.id)<0?1e6:manual.indexOf(a.id))-(manual.indexOf(b.id)<0?1e6:manual.indexOf(b.id))) : sortItems(groups.get(key), mode, D.layout.reverse[key] ?? S.sortReverse);
      }
      for (const k of [...D.stacks.keys()]) if (!alive.has(k)) D.stacks.delete(k);
      refreshTiles();
    }
    function defaultOrder(key) {
      const s = data.stacks[key];
      if (s && s.order < 2147483647) return s.order;
      const i = DATE_ORDER.indexOf(key);
      return i >= 0 ? i : 2147483647;
    }

    function itemTile(it, stackKey) {
      let t = D.itemTiles.get(it.id);
      if (!t) { t = { type: "item", item: it, stackKey, opacity: Anim(1), scale: Anim(1) }; D.itemTiles.set(it.id, t); }
      t.stackKey = stackKey;
      return t;
    }

    // RefreshTiles: kapalı/açık yığınlar ve panel içeriği
    function refreshTiles(animateKey) {
      const desired = [], panel = [];
      let panelStack = null;
      for (const key of D.stackOrder) {
        const st = D.stacks.get(key);
        if (key === "System" && !S.groupSystemIcons) { st.items.forEach((it) => desired.push(itemTile(it, key))); continue; }
        desired.push({ type: "stack", stack: st });
        if (!st.expanded) continue;
        if (usePanel()) {
          if (panelStack) { st.expanded = false; continue; }
          panelStack = st;
        }
        const target = usePanel() ? panel : desired;
        st.items.forEach((it, index) => {
          const t = itemTile(it, key);
          if (key === animateKey) {
            // ItemTile_Loaded: 14 ms arayla (en fazla 280 ms) 180 ms içinde 0→1 opaklık, 0.6→1 ölçek, CubicEase EaseOut
            const delay = Math.min(index * 0.014, 0.28);
            t.opacity.go(D.now, 1, 0.18, ease.cubicOut, { from: 0, delay });
            t.scale.go(D.now, 1, 0.18, ease.cubicOut, { from: 0.6, delay });
          }
          target.push(t);
        });
      }
      D.tiles = desired;
      D.panelTiles = panel;
      updatePanel(panelStack, !!panelStack && panelStack.key === animateKey);
      if(D.panel)D.panel.reverseApplied=false;
    }

    // ───────── Panel durumu (UpdatePanel, AnimatePanel, deste/kaydırma) ─────────
    function updatePanel(stack, animate) {
      if (!stack) { if (D.panel && !D.panel.closing) D.panel = null; return; }
      if (!D.panel || D.panel.stack !== stack) D.panel = { stack, deckOffset: 0, deckTarget: 0, scroll: 0, scrollTarget: null, opacity: Anim(1), scale: Anim(1) };
      D.panel.closing = false;
      if (animate) {
        D.panel.opacity.go(D.now, 1, 0.18, ease.cubicOut, { from: 0 });
        D.panel.scale.go(D.now, 1, 0.18, ease.cubicOut, { from: 0.85 });
      }
    }

    function toggleStack(st) {
      if (st.expanded && st.collapsing) { st.collapsing = false; return cancelCollapse(st); }
      if (st.expanded) return collapse([st]);
      if (usePanel()) { for (const o of D.stacks.values()) { o.expanded = false; o.collapsing = false; } D.panel = null; }
      st.collapsing = false;
      st.expanded = true;
      refreshTiles(st.key);
    }
    function cancelCollapse(st) {
      if (D.panel && D.panel.stack === st) { D.panel.opacity.set(1); D.panel.scale.set(1); D.panel.closing = false; }
      for (const t of D.tiles) if (t.type === "item" && t.stackKey === st.key) { t.opacity.set(1); t.scale.set(1); }
    }
    // CollapseAsync: panel 120 ms CubicEase EaseIn 1→0.85 + solma; satır içi öğeler 120 ms (doğrusal) solar, 0.7'ye küçülür.
    function collapse(list) {
      const open = list.filter((s) => s.expanded);
      if (!open.length) return;
      const gen = (D.collapseGen = (D.collapseGen || 0) + 1);
      open.forEach((s) => { s.collapsing = gen; });
      if (D.panel && open.includes(D.panel.stack)) {
        D.panel.closing = true;
        D.panel.opacity.go(D.now, 0, 0.12, ease.cubicIn, { from: 1 });
        D.panel.scale.go(D.now, 0.85, 0.12, ease.cubicIn, { from: 1 });
      }
      for (const t of D.tiles) if (t.type === "item" && open.some((s) => s.key === t.stackKey)) {
        t.opacity.go(D.now, 0, 0.12); t.scale.go(D.now, 0.7, 0.12);
      }
      D.pending = D.pending || [];
      D.pending.push({ at: D.now + 0.14, run: () => {
        const done = open.filter((s) => s.collapsing === gen);
        if (!done.length) return;
        done.forEach((s) => { s.collapsing = false; s.expanded = false; });
        if (D.panel && done.includes(D.panel.stack)) D.panel = null;
        for (const t of D.itemTiles.values()) { t.opacity.set(1); t.scale.set(1); }
        refreshTiles();
      } });
    }
    const collapseAll = () => collapse([...D.stacks.values()]);

    // ───────── Yerleşim ─────────
    let L = null; // son yerleşim: kutucuk dikdörtgenleri
    function layoutTiles() {
      const m = metrics();
      const cw = m.tw + 8, ch = m.th + 8;
      const columns = S.dock === "Right" || S.dock === "Left";
      // UpdateMargins + MarginFit.Clamp (kapalı yığınların hepsi tek sıraya sığsın)
      let ml = S.marginLeft, mt = S.marginTop, mr = S.marginRight, mb = S.marginBottom;
      if (S.centerStacks) { if (columns) { mt = 0; mb = 0; } else { ml = 0; mr = 0; } }
      const count = Math.max(1, D.stackOrder.reduce((n, k) => n + (k === "System" && !S.groupSystemIcons ? D.stacks.get(k).items.length : 1), 0));
      const reqW = columns ? cw : count * cw, reqH = columns ? count * ch : ch;
      [ml, mr] = fit(ml, mr, WORK_W - Math.min(reqW, WORK_W));
      [mt, mb] = fit(mt, mb, WORK_H - Math.min(reqH, WORK_H));
      const vw = WORK_W - ml - mr, vh = WORK_H - mt - mb;

      // AvoidingWrapPanel (engel yok): sıra boyunca dizer, sığmayınca yeni satır/sütun.
      const extent = columns ? vh : vw;
      let start = 0;
      if (S.centerStacks) {
        const along = D.tiles.length * (columns ? ch : cw);
        start = Math.max(0, (extent - along) / 2);
      }
      const slots = [];
      let line = 0, pos = start, thick = 0;
      const along = columns ? ch : cw, across = columns ? cw : ch;
      for (let i = 0; i < D.tiles.length; i++) {
        if (pos > 0 && pos + along > extent) { line += Math.max(thick, across); pos = 0; thick = 0; }
        slots.push(columns ? { x: line, y: pos } : { x: pos, y: line });
        pos += along; thick = Math.max(thick, across);
      }
      if(S.centerStacks){
        const lines=new Map();for(const slot of slots){const key=columns?slot.x:slot.y;if(!lines.has(key))lines.set(key,[]);lines.get(key).push(slot);}
        for(const list of lines.values()){
          const axis=columns?"y":"x",lo=Math.min(...list.map(v=>v[axis])),hi=Math.max(...list.map(v=>v[axis]+along)),offset=(extent-(hi-lo))/2-lo;
          for(const slot of list)slot[axis]+=offset;
        }
      }
      const contentH = columns ? vh : line + thick;
      // Kaydırıcı: sağ kenarda sağdan sola (FlowDirection), alt kenarda içerik alta yaslı.
      const originY = S.dock === "Bottom" ? WORK_H - mb - contentH : mt;
      const rects = D.tiles.map((t, i) => {
        let x = ml + slots[i].x;
        if (S.dock === "Right") x = WORK_W - mr - slots[i].x - cw;
        return { t, x, y: originY + slots[i].y, w: cw, h: ch };
      });
      L = { m, cw, ch, rects, panel: null };
      if (D.panel) layoutPanel();
      return L;
    }

    // PositionPanel
    function layoutPanel() {
      const P = D.panel, m = L.m;
      const anchorRect = L.rects.find((r) => r.t.type === "stack" && r.t.stack === P.stack);
      if (!anchorRect) return;
      let dir = panelDirection();
      const safe={left:4,top:4,right:WORK_W-4,bottom:WORK_H-4};
      // Explicit directions get their own lane, rather than being clamped over the adjacent dock stacks.
      if(S.expandMode!=="Auto"){
        const anchors=L.rects.filter(r=>r.t.type==="stack");
        if(S.dock==="Top")safe.top=Math.max(...anchors.map(r=>r.y+r.h))+4;
        if(S.dock==="Bottom")safe.bottom=Math.min(...anchors.map(r=>r.y))-4;
        if(S.dock==="Left")safe.left=Math.max(...anchors.map(r=>r.x+r.w))+4;
        if(S.dock==="Right")safe.right=Math.min(...anchors.map(r=>r.x))-4;
        if(dir==="Up"&&anchorRect.y-safe.top<m.th+8)dir="Down";
        if(dir==="Down"&&safe.bottom-anchorRect.y-anchorRect.h<m.th+8)dir="Up";
        if(dir==="Left"&&anchorRect.x-safe.left<m.tw+8)dir="Right";
        if(dir==="Right"&&safe.right-anchorRect.x-anchorRect.w<m.tw+8)dir="Left";
      }
      const ov = S.panelOverflow, vert = dir === "Up" || dir === "Down";
      const reverse=dir==="Up"&&ov!=="Deck";
      if(!!P.reverseApplied!==reverse){D.panelTiles.reverse();P.reverseApplied=reverse;}
      const edge = 4, scrollBar = 18, tileW = m.tw + 8, tileH = m.th + 8, count = Math.max(1, D.panelTiles.length);
      const a = { left: anchorRect.x, top: anchorRect.y, right: anchorRect.x + anchorRect.w, bottom: anchorRect.y + anchorRect.h };
      let availW = dir === "Left" ? a.left - edge : dir === "Right" ? WORK_W - a.right - edge : WORK_W - 2 * edge;
      let availH = dir === "Up" ? a.top - edge : dir === "Down" ? WORK_H - a.bottom - edge : WORK_H - 2 * edge;
      availW = Math.max(availW, tileW); availH = Math.max(availH, tileH);
      const maxW = safe.right-safe.left, maxH = safe.bottom-safe.top;
      availW=Math.min(availW,maxW);availH=Math.min(availH,maxH);
      let pw, ph, columns = 1, rows = 1;
      if (ov !== "Wrap") {
        pw = vert ? tileW : Math.min(count * tileW, Math.min(availW, maxW));
        ph = vert ? Math.min(count * tileH, Math.min(availH, maxH)) : tileH;
      } else {
        if (vert) { rows = Math.min(count, Math.max(1, Math.floor(availH / tileH))); columns = Math.ceil(count / rows); }
        else { columns = Math.min(count, Math.max(1, Math.floor(availW / tileW))); rows = Math.ceil(count / columns); }
        const across = vert ? columns * tileW > maxW : rows * tileH > maxH;
        pw = Math.min(columns * tileW + (across && !vert ? scrollBar : 0), maxW);
        ph = Math.min(rows * tileH + (across && vert ? scrollBar : 0), maxH);
      }
      let x = dir === "Left" ? a.left - pw : dir === "Right" ? a.right : a.left;
      let y = dir === "Up" ? a.top - ph : dir === "Down" ? a.bottom : a.top;
      x = clamp(x, safe.left, Math.max(safe.left, safe.right - pw));
      y = clamp(y, safe.top, Math.max(safe.top, safe.bottom - ph));
      const ox = clamp((a.left + anchorRect.w / 2 - x) / pw, 0, 1), oy = clamp((a.top + anchorRect.h / 2 - y) / ph, 0, 1);
      L.panel = { x, y, w: pw, h: ph, ox, oy, dir, ov, vert, tileW, tileH, columns, rows, cells: [] };

      // İçerik dizilimi (panel koordinatlarında)
      const n = D.panelTiles.length, cells = L.panel.cells;
      const rtl = dir === "Left";
      if (ov === "Deck") {
        const tile = vert ? tileH : tileW, length = vert ? ph : pw;
        const lay = deckCompute(n, tile, length, P.deckOffset);
        P.deckMax = lay.maxOffset; P.deckBand = lay.band; P.deckTile = tile; P.deckLength = length;
        const reversed = dir === "Up";
        lay.cards.forEach((card, i) => {
          const depth = Math.abs(card.depth);
          const visible = depth <= PILE_DEPTH + 1;
          let along = reversed ? length - tile - card.pos : card.pos;
          const scale = 1 - 0.07 * Math.min(depth, PILE_DEPTH);
          const opacity = depth <= PILE_DEPTH ? 1 - 0.15 * depth : Math.max(0, 1 - 0.15 * PILE_DEPTH - (depth - PILE_DEPTH));
          let originAlong = card.depth < 0 ? 0 : card.depth > 0 ? 1 : 0.5;
          if (reversed) originAlong = 1 - originAlong;
          let cx = vert ? 0 : along, cy = vert ? along : 0;
          if (rtl && !vert) cx = pw - cx - tileW;
          cells.push({ t: D.panelTiles[i], x: cx, y: cy, w: tileW, h: tileH, visible, scale, opacity, z: 1000 - Math.round(depth * 10),
            origin: vert ? [0.5, originAlong] : [rtl ? 1 - originAlong : originAlong, 0.5], piled: depth > 0.01 });
        });
      } else if (ov === "Scroll") {
        D.panelTiles.forEach((t, i) => {
          let cx = vert ? 0 : i * tileW - P.scroll, cy = vert ? i * tileH - P.scroll : 0;
          if (rtl && !vert) cx = pw - cx - tileW;
          cells.push({ t, x: cx, y: cy, w: tileW, h: tileH, visible: true, scale: 1, opacity: 1, z: 0 });
        });
        P.scrollMax = Math.max(0, n * (vert ? tileH : tileW) - (vert ? ph : pw));
      } else {
        // WrapPanel: aşağı/yukarıda sütunlar (yükseklik sınırlı), sola/sağda satırlar
        const inner = vert ? ph - (columns * tileW > maxW ? scrollBar : 0) : pw - (rows * tileH > maxH ? scrollBar : 0);
        const per = Math.max(1, Math.floor(inner / (vert ? tileH : tileW)));
        D.panelTiles.forEach((t, i) => {
          const line = Math.floor(i / per), p = i % per;
          let cx = vert ? line * tileW - P.scroll : p * tileW, cy = vert ? p * tileH : line * tileH - P.scroll;
          if (rtl) cx = pw - cx - tileW;
          cells.push({ t, x: cx, y: cy, w: tileW, h: tileH, visible: true, scale: 1, opacity: 1, z: 0 });
        });
        const contentAcross = (vert ? Math.ceil(n / per) * tileW : Math.ceil(n / per) * tileH);
        P.scrollMax = Math.max(0, contentAcross - (vert ? pw : ph));
      }
    }

    // ───────── Adım ─────────
    function step(dt) {
      D.now += dt;
      if (D.pending) {
        const due = D.pending.filter((p) => p.at <= D.now);
        D.pending = D.pending.filter((p) => p.at > D.now);
        due.forEach((p) => p.run());
      }
      const P = D.panel;
      if (P) {
        if(D.drag&&L?.panel){
          const p=L.panel, position=p.vert?D.drag.y-p.y:D.drag.x-p.x, length=p.vert?p.h:p.w;
          let direction=position<32?-1:position>length-32?1:0;
          if(p.dir==="Up"||p.dir==="Left")direction=-direction;
          if(p.ov==="Deck")P.deckTarget=clamp(P.deckTarget+direction*300*dt,0,P.deckMax||0);
          else if(p.ov==="Scroll")P.scroll=clamp(P.scroll+direction*300*dt,0,P.scrollMax||0);
        }
        if (P.deckTarget !== P.deckOffset) {
          P.deckOffset = approach(P.deckOffset, P.deckTarget, dt);
          if (Math.abs(P.deckTarget - P.deckOffset) < 0.3) P.deckOffset = P.deckTarget;
        }
        if (P.scrollTarget !== null) {
          P.scroll = approach(P.scroll, P.scrollTarget, dt);
          if (Math.abs(P.scrollTarget - P.scroll) < 0.5) { P.scroll = P.scrollTarget; P.scrollTarget = null; }
        }
      }
      layoutTiles();
      updateHover();
      if(D.drag)moveDrag(D.drag.x,D.drag.y);
    }

    // ───────── Fare ─────────
    function hit(px, py) {
      if (!L) return null;
      if (L.panel && D.panel && !D.panel.closing) {
        const p = L.panel;
        if (px >= p.x && px < p.x + p.w && py >= p.y && py < p.y + p.h) {
          const lx = px - p.x, ly = py - p.y;
          const cells = p.cells.filter((c) => c.visible && c.opacity > 0.05).sort((a, b) => b.z - a.z);
          for (const c of cells) {
            // kutucuk kenar boşluğu (Margin 4) içindeki kök
            if (lx >= c.x + 4 && lx < c.x + c.w - 4 && ly >= c.y + 4 && ly < c.y + c.h - 4) return { where: "panel", cell: c, t: c.t };
          }
          return { where: "panelEmpty" };
        }
      }
      for (const r of L.rects) {
        if (px >= r.x + 4 && px < r.x + r.w - 4 && py >= r.y + 4 && py < r.y + r.h - 4) return { where: "desk", rect: r, t: r.t };
      }
      return null;
    }
    function updateHover() {
      const h = D.pointer ? hit(D.pointer[0], D.pointer[1]) : null;
      const t = h && h.t ? h.t : null;
      if (t !== D.hover) {
        // Yelpaze: MouseEnter 0.15 sn, MouseLeave 0.2 sn (Storyboard, doğrusal)
        if (D.hover && D.hover.type === "stack") fan(D.hover.stack, false);
        if (t && t.type === "stack") fan(t.stack, true);
        D.hover = t;
      }
    }
    function fan(st, open) {
      const d = open ? 0.15 : 0.2;
      st.rot3.go(D.now, open ? 10 : 0, d); st.move3.go(D.now, open ? 14 : 9, d);
      st.rot2.go(D.now, open ? 5 : 0, d); st.move2.go(D.now, open ? 7 : 4.5, d);
    }
    function pointerMove(x, y) { D.pointer = x === null ? null : [x, y]; }
    function click(x, y) {
      const h = hit(x, y);
      if (!h) return collapseAll();          // Background_MouseDown
      if (h.where === "panelEmpty") return;   // ExpandPanel_MouseDown: boş alan yığını kapatmaz
      if (h.t.type === "stack") return toggleStack(h.t.stack);
      D.focused=h.t;
      if(canPreview(h.t.item)){
        const r=h.where==="panel"?{x:L.panel.x+h.cell.x,y:L.panel.y+h.cell.y,w:h.cell.w}:h.rect;
        if(x>=r.x+r.w-28&&y<=r.y+30)return {preview:h.t.item};
      }
      if (h.where === "panel" && S.panelOverflow === "Deck" && h.cell.piled) return bringIntoView(D.panelTiles.indexOf(h.t));
      return { open: h.t.item };
    }
    function canPreview(item){return !!item.preview||/\.(jpg|jpeg|png|webp|pdf|txt|md|js|json|css|ts)$/i.test(item.file||"");}
    function beginDrag(x,y){
      const h=hit(x,y);if(!h?.t||h.t.type!=="item")return false;
      D.drag={tile:h.t,x,y,target:null};return true;
    }
    function moveDrag(x,y){
      const drag=D.drag;if(!drag)return;
      drag.x=x;drag.y=y;
      const p=L.panel;
      if(p&&(x<p.x-16||x>p.x+p.w+16||y<p.y-16||y>p.y+p.h+16)){drag.target=null;return;}
      let candidates=p&&D.panel.stack.key===drag.tile.stackKey?p.cells.filter(cl=>cl.visible).map(cl=>({t:cl.t,x:p.x+cl.x,y:p.y+cl.y,w:cl.w,h:cl.h})):L.rects.filter(r=>r.t.type==="item"&&r.t.stackKey===drag.tile.stackKey);
      candidates=candidates.filter(r=>r.t!==drag.tile&&r.x+r.w>0&&r.y+r.h>0);
      if(candidates.length){
        const r=candidates.reduce((a,b)=>Math.hypot(x-a.x-a.w/2,y-a.y-a.h/2)<Math.hypot(x-b.x-b.w/2,y-b.y-b.h/2)?a:b);
        const vertical=p?p.vert:S.dock==="Left"||S.dock==="Right";
        const after=vertical?y>r.y+r.h/2:x>r.x+r.w/2;
        drag.target={...r,after:(p?.dir==="Up"||p?.dir==="Left")?!after:after,vertical};
      }
    }
    function endDrag(commit=true){
      const drag=D.drag;D.drag=null;
      if(commit&&drag?.target){
        const key=drag.tile.stackKey, order=D.stacks.get(key).items.map(it=>it.id).filter(id=>id!==drag.tile.item.id);
        const index=order.indexOf(drag.target.t.item.id)+(drag.target.after?1:0);
        order.splice(index,0,drag.tile.item.id);D.layout.manual[key]=order;D.layout.sort[key]="Manual";rebuild();
      }
    }
    function wheel(x, y, deltaY) {
      const h = hit(x, y);
      if (!h || (h.where !== "panel" && h.where !== "panelEmpty")) return false;
      const P = D.panel, steps = deltaY < 0 ? -1 : 1, p = L.panel;
      if (S.panelOverflow === "Deck") {
        const s = p.dir === "Up" ? -steps : steps;
        P.deckTarget = clamp(P.deckTarget + s * P.deckTile, 0, P.deckMax || 0);
      } else if (S.panelOverflow === "Scroll") {
        const stepPx = (p.vert ? L.m.th : L.m.tw) + 8;
        P.scrollTarget = clamp((P.scrollTarget ?? P.scroll) + steps * stepPx, 0, P.scrollMax || 0);
      } else {
        P.scroll = clamp(P.scroll + steps * 48, 0, P.scrollMax || 0);
      }
      return true;
    }
    function bringIntoView(index) {
      const P = D.panel;
      if (index < 0 || !P.deckTile) return;
      const band = deckCompute(D.panelTiles.length, P.deckTile, P.deckLength, P.deckTarget).band;
      const start = index * P.deckTile;
      if (start < P.deckTarget) P.deckTarget = clamp(start, 0, P.deckMax);
      else if (start + P.deckTile + 2 * band - P.deckLength > P.deckTarget) P.deckTarget = clamp(start + P.deckTile + 2 * band - P.deckLength, 0, P.deckMax);
    }

    // ───────── Çizim ─────────
    function tileBrush() {
      if (S.backgroundOpacity > 0) { const c = hex(S.backgroundColor); return css(C(c.r, c.g, c.b, Math.round(S.backgroundOpacity * 255) / 255)); }
      return null; // HitTestBrush (#01FFFFFF): görünmez
    }
    function itemBrush(stackKey) {
      const custom = D.layout.colors[stackKey];
      if (custom) { const c = hex(custom); return css(C(c.r, c.g, c.b, 80 / 255)); }
      if (S.backgroundOpacity > 0) { const c = hex(S.backgroundColor), a = Math.round(S.backgroundOpacity * 255); return css(C(c.r, c.g, c.b, Math.max(0x1A, a * 0.6) / 255)); }
      return null;
    }
    function stackBrush(key) {
      const custom = D.layout.colors[key];
      if (custom) { const c = hex(custom); return css(C(c.r, c.g, c.b, 150 / 255)); }
      return tileBrush();
    }

    const BASELINE = +(new URLSearchParams(location.search).get("by") || 12.95);
    const TEXT_ALPHA = +(new URLSearchParams(location.search).get("ta") || 1);
    /** box: öğe adı gibi LabelBox içinde, çok satırlı ortalanan TextBlock (yığın başlıkları satır satır yuvarlanır). */
    function label(c, text, cx, top, maxW, maxLines, alpha, box = false) {
      // TileTitle: 12 px beyaz, ortalı, gölge (ShadowDepth 1, BlurRadius 4, Opacity 0.9)
      c.save();
      c.globalAlpha *= alpha;
      c.font = font(12);
      c.fontKerning = "none";
      c.textAlign = "left"; c.textBaseline = "alphabetic";
      shadow(c, 1, 4, 0.9);
      c.fillStyle = `rgba(255,255,255,${TEXT_ALPHA})`;
      const lines = maxLines === 1 ? [ellipsize(text, 12, maxW)] : wrapLines(text, 12, maxW, maxLines);
      // UseLayoutRounding: satırın sol kenarı ve üstü tam piksele yuvarlanır; taban çizgisi satır üstünden 12.95 px
      // (Segoe UI 12 px, FormattedText.Baseline), satır yüksekliği 15.96 px.
      // TextBlock (LabelBox Border içinde, yatayda ortalı): kutu genişliği en geniş satır, sol kenarı yuvarlanır;
      // TextAlignment=Center ile daha kısa satırlar kutu içinde kesirli kaydırmayla ortalanır.
      const widths = lines.map((ln) => measure(ln, 12)), W = Math.max(...widths);
      const Wr = wpfRound(W), left = wpfRound(cx - Wr / 2);
      lines.forEach((ln, i) => {
        const x = box ? left + (Wr - widths[i]) / 2 : wpfRound(cx - widths[i] / 2);
        c.fillText(ln, x, wpfRound(top + i * 15.96) + BASELINE);
      });
      c.restore();
      return lines.length;
    }

    function drawStateOverlay(c, x, y, w, h, hover, drop) {
      if (!hover && !drop) return;
      roundRect(c, x, y, w, h, 8);
      c.fillStyle = drop ? "rgba(64,160,255,0.5333)" : "rgba(255,255,255,0.1216)";
      c.fill();
      if (drop) { roundRect(c, x + 0.5, y + 0.5, w - 1, h - 1, 7.5); c.strokeStyle = "#fff"; c.lineWidth = 1; c.stroke(); }
    }

    function drawItemTile(c, t, x, y) {
      const m = L.m, it = t.item;
      const rx = x + 4, ry = y + 4; // TileRoot Margin 4
      const bg = itemBrush(t.stackKey);
      if (bg) { roundRect(c, rx, ry, m.tw, m.th, 8); c.fillStyle = bg; c.fill(); }
      drawStateOverlay(c, rx, ry, m.tw, m.th, D.hover === t, t.drop);
      const im = img(iconOf(it, m.size));
      const ix = rx + 4 + (m.tw - 8 - m.size) / 2, iy = ry + 4 + 6;
      if (im) { c.save(); shadow(c, 2, 6, 0.45); drawFit(c, im, ix, iy, m.size, m.size); c.restore(); }
      label(c, it.name, rx + m.tw / 2, iy + m.size + 6 + 1, m.tw - 8 - 8, 2, 1, true);
      if(D.hover===t&&canPreview(it)){
        roundRect(c,x+m.tw-18,y+4,22,22,11);c.fillStyle="rgba(30,31,36,0.85)";c.fill();c.strokeStyle="rgba(255,255,255,.4)";c.lineWidth=1;c.stroke();
        c.fillStyle="white";iconGlyph(c,"\uE740",x+m.tw-18,y+4,22,10);
      }
    }

    function drawStackTile(c, st, x, y) {
      const m = L.m;
      const rx = x + 4, ry = y + 4, now = D.now;
      const bg = stackBrush(st.key);
      if (bg) { roundRect(c, rx, ry, m.tw, m.th, 8); c.fillStyle = bg; c.fill(); }
      drawStateOverlay(c, rx, ry, m.tw, m.th, D.hover && D.hover.stack === st, st.drop);
      const bx = rx + 4 + (m.tw - 8 - m.box) / 2, by = ry + 4 + 2; // ikon kutusu (IconBox), Margin 0,2,0,4
      const cx = bx + m.box / 2, cy = by + m.box / 2;
      if (st.expanded) {
        // Açık yığın: Margin 6, köşe 12, #40FFFFFF + #33FFFFFF kenar, ChevronDown (E70D)
        const s = m.box - 12;
        roundRect(c, bx + 6, by + 6, s, s, 12); c.fillStyle = "rgba(255,255,255,0.251)"; c.fill();
        roundRect(c, bx + 6.5, by + 6.5, s - 1, s - 1, 11.5); c.strokeStyle = "rgba(255,255,255,0.2)"; c.lineWidth = 1; c.stroke();
        c.fillStyle = "#fff";
        iconGlyph(c, "", bx + 6, by + 6, s, m.glyph);
      } else {
        const showGlyph = S.stackStyle === "CategoryIcon" || st.items.length === 0;
        if (showGlyph) drawGlyph(c, st, bx + 4, by + 4, m.size);
        else drawPile(c, st, cx, cy, now);
      }
      const titleTop = by + m.box + 4 + 1;
      c.save(); c.font = font(12);
      label(c, stackTitle(st.key), rx + m.tw / 2, titleTop, m.tw - 8 - 8, 1, 1);
      label(c, stackSubtitle(st.items.length), rx + m.tw / 2, titleTop + 15.96, m.tw - 8 - 8, 2, 0.9);
      c.restore();
    }

    function drawPile(c, st, cx, cy, now) {
      const m = L.m, size = m.size;
      const its = st.items;
      const layers = [
        { it: its[2], s: 0.84, rot: st.rot3.value(now), tx: st.move3.value(now), ty: -8, a: 0.85 },
        { it: its[1], s: 0.92, rot: st.rot2.value(now), tx: st.move2.value(now), ty: -4, a: 0.92 },
        { it: its[0], s: 1, rot: 0, tx: -3, ty: 3, a: 1 },
      ];
      // MainWindow.xaml: Effect = IconShadow üç katmanı taşıyan Grid'e uygulanır; katmanlar ayrı tuvalde birleşir,
      // gölge bütünden düşer (arka kartın gölgesi öndeki kartın üstüne binmez).
      const k = c.getTransform().a || 1, half = size * 1.5, n = Math.ceil(half * 2 * k);
      const off = glyphCanvas(n), o = off.getContext("2d");
      o.setTransform(1, 0, 0, 1, 0, 0); o.clearRect(0, 0, off.width, off.height);
      let any = false;
      for (const ly of layers) {
        if (!ly.it) continue;
        const im = img(iconOf(ly.it, size));
        if (!im) continue;
        any = true;
        o.setTransform(k, 0, 0, k, 0, 0);
        o.globalAlpha = ly.a;
        o.translate(half + ly.tx, half + ly.ty);
        o.rotate(ly.rot * Math.PI / 180);
        o.scale(ly.s, ly.s);
        drawFit(o, im, -size / 2, -size / 2, size, size);
      }
      o.globalAlpha = 1;
      if (!any) return;
      c.save();
      shadow(c, 2, 6, 0.45);
      c.drawImage(off, 0, 0, n, n, cx - half, cy - half, n / k, n / k);
      c.restore();
    }

    /** WPF Image (Stretch=Uniform): oran korunur, kutuda ortalanır (fotoğraf küçük resimleri 3:2). */
    function drawFit(c, im, x, y, w, h) {
      const k = Math.min(w / im.naturalWidth, h / im.naturalHeight);
      const dw = im.naturalWidth * k, dh = im.naturalHeight * k;
      c.drawImage(im, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh);
    }

    function drawGlyph(c, st, x, y, size) {
      const color = stackColor(st.key);
      const look = packLook(S.iconPack, color, S.iconSize);
      const glyph = (data.stacks[st.key] || {}).glyph || "";
      // MainWindow.xaml: Effect="{StaticResource IconShadow}" bütün Border'a (arka plan + kenar + simge) uygulanır,
      // bu yüzden kutu önce ayrı bir tuvale çizilir, gölge o bütünden düşer.
      const k = c.getTransform().a || 1, n = Math.ceil(size * k);
      const off = glyphCanvas(n), o = off.getContext("2d");
      o.setTransform(1, 0, 0, 1, 0, 0); o.clearRect(0, 0, off.width, off.height); o.setTransform(k, 0, 0, k, 0, 0);
      // WPF Border.Radii: dış köşe = r + kalınlık/2, iç köşe = r − kalınlık/2 (r = 0 ise dış da 0).
      // UseLayoutRounding: Border kalınlığı tam piksele yuvarlanır (Retro 2.5 → 2, Neon 1.5 → 2).
      const th = wpfRound(look.th), inner = look.cr.map((r) => Math.max(0, r - th / 2)), outer = look.cr.map((r) => (r > 0 ? r + th / 2 : 0));
      roundRect(o, th, th, size - 2 * th, size - 2 * th, inner);
      o.fillStyle = paint(o, look.bg, 0, 0, size, size);
      o.fill();
      if (th > 0) {
        const band = new Path2D(); roundPath(band, 0, 0, size, size, outer); roundPath(band, th, th, size - 2 * th, size - 2 * th, inner);
        o.fillStyle = paint(o, look.border, 0, 0, size, size);
        o.fill(band, "evenodd");
      }
      o.fillStyle = paint(o, look.fg, 0, 0, size, size);
      iconGlyph(o, glyph, 0, 0, size, L.m.glyph);
      c.save();
      shadow(c, 2, 6, 0.45);
      c.drawImage(off, 0, 0, n, n, x, y, n / k, n / k);
      c.restore();
    }

    let _glyphCanvas = null;
    function glyphCanvas(n) {
      if (!_glyphCanvas) _glyphCanvas = document.createElement("canvas");
      if (_glyphCanvas.width < n || _glyphCanvas.height < n) _glyphCanvas.width = _glyphCanvas.height = Math.max(n, _glyphCanvas.width, _glyphCanvas.height);
      return _glyphCanvas;
    }

    /** Path2D'ye köşesi yuvarlak dikdörtgen (köşe sırası WPF: sol üst, sağ üst, sağ alt, sol alt). */
    function roundPath(p, x, y, w, h, r) {
      const m = Math.min(w, h) / 2, [a, b, d, e] = r.map((v) => clamp(v, 0, m));
      p.moveTo(x + a, y); p.lineTo(x + w - b, y); p.arcTo(x + w, y, x + w, y + b, b);
      p.lineTo(x + w, y + h - d); p.arcTo(x + w, y + h, x + w - d, y + h, d);
      p.lineTo(x + e, y + h); p.arcTo(x, y + h, x, y + h - e, e);
      p.lineTo(x, y + a); p.arcTo(x, y, x + a, y, a); p.closePath();
    }

    function drawTileAnimated(c, t, x, y, w, h) {
      const a = t.opacity ? t.opacity.value(D.now) : 1, s = t.scale ? t.scale.value(D.now) : 1;
      if (a <= 0.001) return;
      c.save();
      c.globalAlpha *= a;
      if (s !== 1) { c.translate(x + w / 2, y + h / 2); c.scale(s, s); c.translate(-(x + w / 2), -(y + h / 2)); }
      if (t.type === "stack") drawStackTile(c, t.stack, x, y); else drawItemTile(c, t, x, y);
      c.restore();
    }

    function drawPanel(c) {
      const p = L.panel, P = D.panel;
      if (!p || !P) return;
      const a = P.opacity.value(D.now), s = P.scale.value(D.now);
      if (a <= 0.001) return;
      c.save();
      c.globalAlpha *= a;
      const ox = p.x + p.w * p.ox, oy = p.y + p.h * p.oy;
      c.translate(ox, oy); c.scale(s, s); c.translate(-ox, -oy);
      c.beginPath(); c.rect(p.x, p.y, p.w, p.h); c.clip();
      const cells = p.cells.filter((cl) => cl.visible).sort((a1, b1) => a1.z - b1.z);
      for (const cl of cells) {
        if (cl.x + cl.w < -1 || cl.x > p.w + 1 || cl.y + cl.h < -1 || cl.y > p.h + 1) continue;
        c.save();
        c.globalAlpha *= cl.opacity;
        const gx = p.x + cl.x, gy = p.y + cl.y;
        if (cl.scale !== 1) {
          const px0 = gx + cl.w * cl.origin[0], py0 = gy + cl.h * cl.origin[1];
          c.translate(px0, py0); c.scale(cl.scale, cl.scale); c.translate(-px0, -py0);
        }
        drawTileAnimated(c, cl.t, gx, gy, cl.w, cl.h);
        c.restore();
      }
      // Kaydır modu: uçlarda solma (UpdatePanelFade)
      if (p.ov === "Scroll" && P.scrollMax > 0.5) {
        const len = p.vert ? p.h : p.w, fade = Math.min(0.4, 36 / len);
        const sa = 1 - clamp(P.scroll / 36, 0, 1), ea = 1 - clamp((P.scrollMax - P.scroll) / 36, 0, 1);
        const g = p.vert ? c.createLinearGradient(0, p.y, 0, p.y + p.h) : c.createLinearGradient(p.x, 0, p.x + p.w, 0);
        g.addColorStop(0, `rgba(0,0,0,${sa})`); g.addColorStop(fade, "rgba(0,0,0,1)"); g.addColorStop(1 - fade, "rgba(0,0,0,1)"); g.addColorStop(1, `rgba(0,0,0,${ea})`);
        c.globalCompositeOperation = "destination-in";
        c.fillStyle = g; c.fillRect(p.x, p.y, p.w, p.h);
        c.globalCompositeOperation = "source-over";
      }
      // Sar modu: ince masaüstü kaydırma çubuğu (12 px, kenardan 3 px, başparmak beyaz %45, köşe 3)
      if (p.ov === "Wrap" && P.scrollMax > 0.5) {
        const horiz = p.vert, track = horiz ? p.w - 12 : p.h - 12, view = horiz ? p.w : p.h;
        const thumb = Math.max(16, track * view / (view + P.scrollMax)), t0 = (track - thumb) * (P.scroll / P.scrollMax);
        c.save(); shadow(c, 0, 4, 0.6);
        c.fillStyle = "rgba(255,255,255,0.45)";
        if (horiz) roundRect(c, p.x + 6 + t0, p.y + p.h - 9, thumb, 6, 3); else roundRect(c, p.x + p.w - 9, p.y + 6 + t0, 6, thumb, 3);
        c.fill(); c.restore();
      }
      c.restore();
    }

    function draw(c) {
      if (!L) layoutTiles();
      for (const r of L.rects) drawTileAnimated(c, r.t, r.x, r.y, r.w, r.h);
      drawPanel(c);
      if(D.drag?.target){
        const t=D.drag.target, reverse=L.panel?.dir==="Up"||L.panel?.dir==="Left",after=reverse?!t.after:t.after;
        c.save();c.strokeStyle="#60CDFF";c.lineWidth=3;c.beginPath();
        if(t.vertical){const y=t.y+(after?t.h:0);c.moveTo(t.x+4,y);c.lineTo(t.x+t.w-4,y);}else{const x=t.x+(after?t.w:0);c.moveTo(x,t.y+4);c.lineTo(x,t.y+t.h-4);}c.stroke();c.restore();
      }
      if(D.drag){const im=img(iconOf(D.drag.tile.item,48));c.save();c.globalAlpha=.8;if(im)drawFit(c,im,D.drag.x+12,D.drag.y+12,32,32);c.font=font(12);c.fillStyle="white";shadow(c,1,4,.9);c.fillText(D.drag.tile.item.name,D.drag.x+50,D.drag.y+33);c.restore();}
    }

    function setLanguage(lang, dict, en) {
      I18N.dict = dict; I18N.en = en; I18N.locale = lang; S.language = lang;
      const system={"20D04FE0":"ThisPC","F02C1A0D":"Network","645FF040":"RecycleBin","5399E694":"ControlPanel","59031A47":"UserFiles"};
      for(const it of items)if(it.kind==="System"){const id=Object.keys(system).find(id=>(it.virtual||"").includes(id));if(id)it.name=T("SystemIcon."+system[id]);}
    }
    function set(patch) {
      Object.assign(S, patch);
      if (patch.expandMode !== undefined || patch.panelOverflow !== undefined || patch.dock !== undefined) {
        for (const st of D.stacks.values()) { st.expanded = false; st.collapsing = false; }
        D.panel = null;
      }
      rebuild();
    }
    function expand(key) { const st = D.stacks.get(key); if (st && !st.expanded) toggleStack(st); }

    rebuild();
    Object.defineProperty(D,"stackKeys",{get:()=>D.stackOrder.slice()});
    return Object.assign(D, { step, draw, pointerMove, click, wheel, set, expand, collapseAll, setLanguage, rebuild, hit, beginDrag,moveDrag,endDrag,canPreview, ICON_PACKS,
      getPanel:()=>L?.panel, getRects:()=>L?.rects||[] });
  }

  window.LDesktop = { create, WORK_W, WORK_H, ICON_PACKS, defaultSettings };
})();
