/*
 * LunaDock mockup ortak yardımcıları (window.LKit).
 * - WPF'nin yumuşatma eğrileri (CubicEase), DoubleAnimation benzeri zaman çizelgesi
 * - Tohumlu rastgelelik (mulberry32): video kareleri her seferinde aynı çıksın
 * - Canvas çizim yardımcıları: köşesi yuvarlak dikdörtgen, gölgeli yazı, satır kaydırma + üç nokta
 * Masaüstü pikseli = WPF DIP (1920 × 1080, %100 ölçek).
 */
(function () {
  "use strict";

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;

  // WPF CubicEase: EaseIn = t³, EaseOut = 1 − (1 − t)³, EaseInOut parçalı.
  const ease = {
    linear: (t) => t,
    cubicIn: (t) => t * t * t,
    cubicOut: (t) => 1 - Math.pow(1 - t, 3),
    cubicInOut: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  };

  /**
   * DoubleAnimation benzeri: from → to, süre (sn), gecikme (sn), eğri. value(now) zamana göre değer verir.
   * "from" verilmezse animasyon başladığı andaki değerden başlar (WPF'de From'suz animasyon gibi).
   */
  function Anim(value) {
    let from = value, to = value, start = 0, dur = 0, delay = 0, fn = ease.linear;
    return {
      get to() { return to; },
      set(v) { from = to = v; dur = 0; },
      go(now, target, seconds, curve, opts) {
        from = opts && opts.from !== undefined ? opts.from : this.value(now);
        to = target; start = now; dur = seconds; delay = (opts && opts.delay) || 0; fn = curve || ease.linear;
      },
      value(now) {
        if (dur <= 0) return to;
        const t = (now - start - delay) / dur;
        if (t <= 0) return from;
        if (t >= 1) return to;
        return lerp(from, to, fn(t));
      },
      done(now) { return dur <= 0 || now - start - delay >= dur; },
    };
  }

  // mulberry32
  function rng(seed) {
    return () => {
      seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function roundRect(c, x, y, w, h, r) {
    const rr = Array.isArray(r) ? r : [r, r, r, r]; // sol üst, sağ üst, sağ alt, sol alt (WPF CornerRadius sırası)
    const m = Math.min(w, h) / 2;
    const [a, b, d, e] = rr.map((v) => clamp(v, 0, m));
    c.beginPath();
    c.moveTo(x + a, y);
    c.lineTo(x + w - b, y); c.arcTo(x + w, y, x + w, y + b, b);
    c.lineTo(x + w, y + h - d); c.arcTo(x + w, y + h, x + w - d, y + h, d);
    c.lineTo(x + e, y + h); c.arcTo(x, y + h, x, y + h - e, e);
    c.lineTo(x, y + a); c.arcTo(x, y, x + a, y, a);
    c.closePath();
  }

  // WPF varsayılanı (MainWindow kutucuk yazıları FontFamily belirtmez): Segoe UI
  const UI_FONT = '"Segoe UI", system-ui, sans-serif';
  const font = (px, weight) => `${weight || 400} ${px}px ${UI_FONT}`;
  const ICON_FONT = '"Segoe Fluent Icons", "Segoe MDL2 Assets"';

  const measureCtx = document.createElement("canvas").getContext("2d");
  // WPF metin genişlikleri harf aralığı düzeltmesi (kerning) olmadan: FormattedText ölçümleriyle 0,01 px içinde aynı.
  measureCtx.fontKerning = "none";
  function measure(text, px, weight) { measureCtx.font = font(px, weight); return measureCtx.measureText(text).width; }

  /**
   * WPF TextBlock: TextWrapping=Wrap + TextTrimming=CharacterEllipsis + MaxHeight.
   * Sözcük sınırında kırar; sözcük satıra sığmazsa harf harf kırar (WPF gibi). Görünen son satırdan sonra metin
   * kalıyorsa son satır "…" ile biter; "metin + …" o satırın kendi doğal genişliğine (sondaki boşluk dahil) sığmalıdır,
   * kutunun genişliğine değil (gerçek uygulamayla ölçülerek bulundu: "görüntüs…", "görüntüsü…" değil).
   */
  function wrapLines(text, px, maxWidth, maxLines, weight) {
    const ell = "…";
    const words = text.split(/(\s+)/).filter((w) => w.length);
    const lines = []; // { text, raw }: raw sondaki boşluğu da içerir
    let line = "";
    const fits = (s) => measure(s, px, weight) <= maxWidth + 0.01;
    for (let i = 0; i < words.length; i++) {
      const w = words[i];
      if (/^\s+$/.test(w)) { line += w; continue; }
      const candidate = line + w;
      if (fits(candidate)) { line = candidate; continue; }
      if (line.trim().length) { lines.push({ text: line.trimEnd(), raw: line }); line = ""; }
      // sözcük tek başına sığmıyor: harf harf
      let part = "";
      for (const ch of w) {
        if (fits(part + ch)) part += ch;
        else { lines.push({ text: part, raw: part }); part = ch; }
      }
      line = part;
    }
    if (line.trim().length) lines.push({ text: line.trimEnd(), raw: line });
    if (lines.length <= maxLines) return lines.map((l) => l.text);
    const kept = lines.slice(0, maxLines).map((l) => l.text);
    const limit = Math.min(maxWidth, measure(lines[maxLines - 1].raw, px, weight)) + 0.01;
    let last = lines[maxLines - 1].text;
    while (last.length && measure(last + ell, px, weight) > limit) last = last.slice(0, -1);
    kept[maxLines - 1] = last.trimEnd() + ell;
    return kept;
  }

  /** Tek satır, sığmazsa "…" (TextWrapping=NoWrap + CharacterEllipsis). */
  function ellipsize(text, px, maxWidth, weight) {
    if (measure(text, px, weight) <= maxWidth) return text;
    let s = text;
    while (s.length && measure(s + "…", px, weight) > maxWidth) s = s.slice(0, -1);
    return s + "…";
  }

  /**
   * DropShadowEffect (Direction 315°, yani sağ alt): ShadowDepth → kayma, BlurRadius → bulanıklık.
   * WPF'nin BlurRadius'u Canvas'taki shadowBlur'un yaklaşık iki katı (karşılaştırmayla ayarlandı: shadowBlur = BlurRadius × 0.7).
   */
  const SHADOW_K = +(new URLSearchParams(location.search).get("sk") || 0.7);
  function shadow(c, depth, blurRadius, opacity, color) {
    const k = Math.SQRT1_2;
    c.shadowOffsetX = depth * k;
    c.shadowOffsetY = depth * k;
    c.shadowBlur = blurRadius * SHADOW_K;
    c.shadowColor = `rgba(${color || "0,0,0"},${opacity})`;
  }
  function noShadow(c) { c.shadowColor = "transparent"; c.shadowBlur = 0; c.shadowOffsetX = c.shadowOffsetY = 0; }

  // Görseller: yüklenince yeniden çizilsin diye bekleyenlere haber verilir.
  const images = new Map();
  let onImage = null;
  function img(src) {
    if (!src) return null;
    let e = images.get(src);
    if (!e) {
      e = new Image();
      e.onload = () => onImage && onImage();
      e.src = src;
      images.set(src, e);
    }
    return e.complete && e.naturalWidth ? e : null;
  }

  /** "#AARRGGBB" ya da "#RRGGBB" (WPF) → CSS rgba. */
  function wpfColor(hex) {
    let h = hex.replace("#", "");
    let a = 255;
    if (h.length === 8) { a = parseInt(h.slice(0, 2), 16); h = h.slice(2); }
    const r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
    return { r, g, b, a: a / 255, css: `rgba(${r},${g},${b},${(a / 255).toFixed(4)})` };
  }

  /** Görselleri önceden yükler (karşılaştırma karesi alınmadan önce). */
  function preload(srcs) {
    return Promise.all(srcs.map((src) => new Promise((ok) => {
      img(src);
      const e = images.get(src);
      if (e.complete) return ok();
      e.addEventListener("load", ok); e.addEventListener("error", ok);
    })));
  }

  /** WPF yerleşim yuvarlaması (Math.Round, yarımlar çifte: 12.5 → 12, 13.5 → 14). */
  function wpfRound(v) {
    const f = Math.floor(v), d = v - f;
    if (Math.abs(d - 0.5) < 1e-9) return f % 2 === 0 ? f : f + 1;
    return Math.round(v);
  }

  window.LKit = { preload, wpfRound, clamp, lerp, ease, Anim, rng, roundRect, font, UI_FONT, ICON_FONT, measure, wrapLines, ellipsize, shadow, noShadow, img, wpfColor,
    set onImage(f) { onImage = f; } };
})();
