"""Builds the per-app sites served on <slug>.kingpindev.com.

    python tools/build_app_sites.py

Writes sites/<slug>/index.html (English), sites/<slug>/tr/index.html (Turkish),
sites/<slug>/robots.txt and sites/<slug>/sitemap.xml. Shared styles and script live
in app-sites/. nginx maps each subdomain onto its sites/<slug> folder and lets the
shared folders (img, app-sites, *-demo) through; see the server's kingpindev-apps.conf.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import app_pages as _ap
import hub_concept as _hub  # redesigned home + side pages for the apps listed in _ap.SLUGS (Mixora, LunaDock)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sites"
LASTMOD = "2026-10-21"

# Lucide icons (24x24, stroke) used on the feature cards.
ICONS = {
    "layers": "M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83ZM22 17.65l-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65M22 12.65l-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65",
    "calendar": "M8 2v4M16 2v4M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM3 10h18",
    "sort": "M3 6h18M7 12h10M10 18h4",
    "move": "M5 9l-3 3 3 3M9 5l3-3 3 3M15 19l-3 3-3-3M19 9l3 3-3 3M2 12h20M12 2v20",
    "palette": "M12 22a1 1 0 0 1 0-20 10 9 0 0 1 10 9 5 5 0 0 1-5 5h-2.25a1.75 1.75 0 0 0-1.4 2.8l.3.4a1.75 1.75 0 0 1-1.4 2.8zM13.5 6.5h.01M17.5 10.5h.01M6.5 12.5h.01M8.5 7.5h.01",
    "monitor": "M4 3h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM8 21h8M12 17v4",
    "mouse": "M12 2a6 6 0 0 1 6 6v8a6 6 0 0 1-12 0V8a6 6 0 0 1 6-6ZM12 6v4",
    "eye": "M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0M9 12a3 3 0 1 0 6 0 3 3 0 1 0-6 0Z",
    "globe": "M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0ZM12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20M2 12h20",
    "power": "M12 2v10M18.4 6.6a9 9 0 1 1-12.77.04",
    "sliders": "M21 4h-7M10 4H3M21 12h-9M8 12H3M21 20h-5M12 20H3M14 2v4M8 10v4M16 18v4",
    "pointer": "M22 14a8 8 0 0 1-8 8M18 11v-1a2 2 0 0 0-2-2a2 2 0 0 0-2 2M14 10V9a2 2 0 0 0-2-2a2 2 0 0 0-2 2v1M10 9.5V4a2 2 0 0 0-2-2a2 2 0 0 0-2 2v10M18 11a2 2 0 1 1 4 0v3a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15",
    "headphones": "M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3",
    "speaker": "M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2ZM12 6h.01M8 14a4 4 0 1 0 8 0 4 4 0 1 0-8 0ZM12 14h.01",
    "keyboard": "M10 8h.01M12 12h.01M14 8h.01M16 12h.01M18 8h.01M6 8h.01M7 16h10M8 12h.01M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z",
    "gauge": "M12 14l4-4M3.34 19a10 10 0 1 1 17.32 0",
    "tray": "M22 12h-6l-2 3h-4l-2-3H2M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11Z",
    "feather": "M12.67 19a2 2 0 0 0 1.416-.588l6.154-6.172a6 6 0 0 0-8.49-8.49L5.586 9.914A2 2 0 0 0 5 11.328V18a1 1 0 0 0 1 1zM16 8 2 22M17.5 15H9",
    "equalizer": "M2 10v3M6 6v11M10 3v18M14 8v7M18 5v13M22 10v3",
    "bulb": "M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5M9 18h6M10 22h4",
    "bubble": "M7.9 20A9 9 0 1 0 4 16.1L2 22Z",
    "toggle": "M9 5h6a7 7 0 0 1 0 14H9A7 7 0 0 1 9 5ZM15 12a3 3 0 1 0 0-.01",
    "refresh": "M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8M21 3v5h-5M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16M8 16H3v5",
    "folder": "M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z",
    "grid": "M4 3h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM15 3h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM15 14h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1v-5a1 1 0 0 1 1-1ZM4 14h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-5a1 1 0 0 1 1-1Z",
    "undo": "M3 7v6h6M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13",
    "progress": "M22 12h-4l-3 9L9 3l-3 9H2",
    "moon": "M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z",
    "list": "M3 5h.01M3 12h.01M3 19h.01M8 5h13M8 12h13M8 19h13",
    "radio": "M4.9 19.1C1 15.2 1 8.8 4.9 4.9M7.8 16.2c-2.3-2.3-2.3-6.1 0-8.5M16.2 7.8c2.3 2.3 2.3 6.1 0 8.5M19.1 4.9C23 8.8 23 15.1 19.1 19M10 12a2 2 0 1 0 4 0 2 2 0 1 0-4 0Z",
    "search": "M3 11a8 8 0 1 0 16 0 8 8 0 1 0-16 0ZM21 21l-4.3-4.3",
    "music": "M9 18V5l12-2v13M3 18a3 3 0 1 0 6 0 3 3 0 1 0-6 0ZM15 16a3 3 0 1 0 6 0 3 3 0 1 0-6 0Z",
    "heart": "M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z",
    "maximize": "M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7",
    "discord": "M8 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0M14 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0M15.5 17.5 17 20c3-1 5-3 5-6.5 0-3-1.2-6.5-3-8.5-1.5-1-3-1.5-4.5-1.5l-1 2a10 10 0 0 0-3 0l-1-2c-1.5 0-3 .5-4.5 1.5-1.8 2-3 5.5-3 8.5 0 3.5 2 5.5 5 6.5l1.5-2.5",
    "shield": "M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z",
    "check": "M20 6 9 17l-5-5",
}

STORE = "https://apps.microsoft.com/detail/{}"

APPS: dict[str, dict] = {
    "lunadock": {
        "name": "LunaDock", "icon": "/img/lunadock.png", "store": "9NZKGTR475CG", "accent": "#7dd3fc", "accent2": "#a78bfa",
        "category": "UtilitiesApplication", "demo": {"kind": "frame", "src": "/luna-demo/studio/index.html?v=20261203c", "w": 1100, "h": 600, "lang": True},
        "privacy": "https://kingpindev.com/lunadock-privacy-policy",
        "en": {
            "title": "LunaDock: tidy desktop stacks for Windows",
            "desc": "LunaDock sorts the files, folders and shortcuts on your Windows desktop into tidy stacks. Click a stack to fan it open; your files never move.",
            "eyebrow": "Desktop organizer for Windows",
            "h1": "Your desktop, sorted into tidy stacks.",
            "lead": "LunaDock gathers the files, folders and shortcuts on your Windows desktop into neat stacks: images, movies, music, documents, games, apps and more. Click a stack to fan it open, grab what you need, and click again to tuck it away. Your files stay exactly where they are.",
            "facts": ["Windows 10 and 11", "16 languages", "No account", "Files never move"],
            "demo_title": "Try it here",
            "demo_note": "Try LunaDock in your browser: open a stack, scroll through the files, drag to reorder, preview photos and documents, or change the layout and grouping. The apps and files are examples; nothing on your computer is changed.",
            "features_title": "Everything on your desktop, in the right place",
            "features": [
                ("layers", "Automatic stacks", "Images, movies, music, documents, games, apps and more each get their own stack. Anything new you save to the desktop lands in the right one by itself."),
                ("calendar", "By type or by date", "Group by file type, or by date to see what is new at a glance: Today, Yesterday, Previous 7 Days and older."),
                ("sort", "Sorted your way", "Sort inside each stack by name, date, size or type, and drag and drop to reorder stacks or move items between them."),
                ("palette", "20+ icon packs", "Classic piles that show your files' own icons, or colorful category icons in more than 20 packs, from Fluent and Glass to Neon, Pastel and Aurora. Any stack can take your own icon or image."),
                ("monitor", "Any edge, any monitor", "Place the stacks on the top, bottom, left or right edge of the screen, with multi-monitor support. Adjust icon size, margins and background to match your wallpaper."),
                ("mouse", "Works like Windows", "Open, rename and delete with the familiar Windows right-click menu, and get a quick preview for files."),
                ("eye", "Out of the way", "The original desktop icons are hidden while LunaDock runs and come back when it closes. Stacks open inline or in a panel next to the stack."),
                ("globe", "Made for Windows 11", "A translucent settings window with a live preview, a guided welcome tour, light and dark mode, and 16 languages."),
            ],
            "steps_title": "How it works",
            "steps": [("Install it", "Get LunaDock from the Microsoft Store and open it. A short welcome tour walks you through the options."),
                      ("Watch it tidy up", "Your desktop is gathered into stacks by type. New files join the right stack automatically."),
                      ("Click to open", "Click a stack to fan it open, then click again to tuck it away.")],
            "details": [("Requires", "Windows 10 (version 2004) or Windows 11"), ("Languages", "16, including English, Türkçe, Español, Français, Deutsch, Português, Русский, 中文, 日本語, हिन्दी and العربية"),
                        ("Your files", "Never moved. LunaDock only shows them in stacks"), ("Privacy", "No account, analytics or tracking; everything stays on your PC")],
            "faq": [("Does LunaDock move or change my files?", "No. Your files stay where they are on the desktop. LunaDock only displays them in stacks, and it only renames or deletes something when you ask it to from its menu."),
                    ("What happens when I close LunaDock?", "The original desktop icons are hidden while LunaDock runs and come back as soon as it closes."),
                    ("Can I use my own icons?", "Yes. Choose from more than 20 icon packs, or give any stack its own icon or image."),
                    ("Does it work with more than one monitor?", "Yes, LunaDock supports multiple monitors, and the stacks can sit on any edge of the screen."),
                    ("Does it start with Windows?", "It can. Starting with Windows is an option in the settings.")],
        },
        "tr": {
            "title": "LunaDock: Windows masaüstü için düzenli yığınlar",
            "desc": "LunaDock, Windows masaüstünüzdeki dosya, klasör ve kısayolları düzenli yığınlara ayırır. Yığına tıklayınca açılır; dosyalarınız yerinden oynamaz.",
            "eyebrow": "Windows için masaüstü düzenleyici",
            "h1": "Masaüstünüz, düzenli yığınlar halinde.",
            "lead": "LunaDock, Windows masaüstünüzdeki dosya, klasör ve kısayolları düzenli yığınlarda toplar: resimler, videolar, müzik, belgeler, oyunlar, uygulamalar ve daha fazlası. Bir yığına tıklayınca açılır, işinizi görüp tekrar tıklayınca toplanır. Dosyalarınız olduğu yerde kalır.",
            "facts": ["Windows 10 ve 11", "16 dil", "Hesap gerekmez", "Dosyalar yerinden oynamaz"],
            "demo_title": "Burada deneyin",
            "demo_note": "LunaDock'u tarayıcınızda deneyin: yığınları açın, dosyalarda gezinin, sürükleyerek sıralayın, fotoğraf ve belgelere önizleme ile bakın veya yerleşimi ve gruplamayı değiştirin. Uygulamalar ve dosyalar örnektir; bilgisayarınızdaki hiçbir şey değişmez.",
            "features_title": "Masaüstündeki her şey doğru yerde",
            "features": [
                ("layers", "Otomatik yığınlar", "Resimler, videolar, müzik, belgeler, oyunlar, uygulamalar ve daha fazlası kendi yığınına girer. Masaüstüne kaydettiğiniz her yeni dosya kendiliğinden doğru yığına yerleşir."),
                ("calendar", "Türe ya da tarihe göre", "Dosya türüne göre gruplayın ya da neyin yeni olduğunu tek bakışta görmek için tarihe göre: Bugün, Dün, Son 7 Gün ve daha eskiler."),
                ("sort", "İstediğiniz sırayla", "Her yığının içini ada, tarihe, boyuta ya da türe göre sıralayın; sürükleyip bırakarak yığınların yerini değiştirin ya da öğeleri yığınlar arasında taşıyın."),
                ("palette", "20'den fazla ikon paketi", "Dosyalarınızın kendi ikonlarını gösteren klasik yığınlar ya da Fluent ve Glass'tan Neon, Pastel ve Aurora'ya 20'den fazla pakette renkli kategori ikonları. Her yığına kendi ikonunuzu ya da resminizi verebilirsiniz."),
                ("monitor", "Her kenarda, her monitörde", "Yığınları ekranın üst, alt, sol ya da sağ kenarına yerleştirin; birden fazla monitör desteklenir. İkon boyutunu, kenar boşluklarını ve arka planı duvar kağıdınıza göre ayarlayın."),
                ("mouse", "Windows gibi çalışır", "Tanıdık Windows sağ tık menüsüyle açın, yeniden adlandırın, silin; dosyalara hızlıca önizleme ile bakın."),
                ("eye", "Ayak altında dolaşmaz", "LunaDock çalışırken masaüstünün kendi ikonları gizlenir, kapanınca geri gelir. Yığınlar yerinde ya da yanında açılan bir panelde açılır."),
                ("globe", "Windows 11 için tasarlandı", "Canlı önizlemeli yarı saydam ayarlar penceresi, rehberli bir karşılama turu, açık ve koyu tema ve 16 dil."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Kurun", "LunaDock'u Microsoft Store'dan indirip açın. Kısa bir karşılama turu seçenekleri tanıtır."),
                      ("Toparlanmasını izleyin", "Masaüstünüz türe göre yığınlarda toplanır. Yeni dosyalar kendiliğinden doğru yığına girer."),
                      ("Tıklayıp açın", "Bir yığına tıklayınca açılır, tekrar tıklayınca toplanır.")],
            "details": [("Gereksinim", "Windows 10 (2004 sürümü) ya da Windows 11"), ("Diller", "Türkçe, English, Español, Français, Deutsch, Português, Русский, 中文, 日本語, हिन्दी ve العربية dahil 16 dil"),
                        ("Dosyalarınız", "Hiç taşınmaz; LunaDock onları yalnızca yığınlarda gösterir"), ("Gizlilik", "Hesap, analiz ya da takip yok; her şey bilgisayarınızda kalır")],
            "faq": [("LunaDock dosyalarımı taşıyor ya da değiştiriyor mu?", "Hayır. Dosyalarınız masaüstünde olduğu yerde kalır. LunaDock onları yalnızca yığınlarda gösterir; bir şeyi ancak siz menüsünden isterseniz yeniden adlandırır ya da siler."),
                    ("LunaDock'u kapatınca ne olur?", "LunaDock çalışırken gizlenen masaüstü ikonları, kapandığı anda geri gelir."),
                    ("Kendi ikonlarımı kullanabilir miyim?", "Evet. 20'den fazla ikon paketinden seçebilir ya da her yığına kendi ikonunuzu veya resminizi verebilirsiniz."),
                    ("Birden fazla monitörle çalışır mı?", "Evet, birden fazla monitör desteklenir ve yığınlar ekranın istediğiniz kenarında durabilir."),
                    ("Windows ile birlikte açılır mı?", "İsterseniz. Windows ile başlatma ayarlardan açılıp kapatılabilir.")],
        },
    },
    "mixora": {
        "name": "Mixora", "icon": "/img/FluentMixer.png", "store": "9NN5W7D23VLJ", "accent": "#a78bfa", "accent2": "#ff8a4c",
        "category": "UtilitiesApplication", "demo": {"kind": "script", "src": "/mixora-demo/mixora-demo.js?v=20261110", "api": "MixoraDemo", "opts": {"logo": "/img/FluentMixer.png"}, "lang": True},
        "en": {
            "title": "Mixora: control app audio by groups on Windows",
            "desc": "Mixora puts your Windows apps into Game, Chat, Media and Aux groups: volume, mute, equalizer and auto-lowering per group, with no virtual driver.",
            "eyebrow": "Volume mixer and equalizer for Windows",
            "h1": "Control app audio by groups.",
            "lead": "Instead of hunting through the Windows volume mixer one app at a time, assign your running apps to Game, Chat, Media and Aux, then control each group's volume and mute together. Give each group its own equalizer, lower the game when a friend speaks, balance game and chat with ChatMix and change it all from the tray or with a hotkey. No virtual audio driver.",
            "facts": ["Windows 10 and 11", "No drivers or virtual devices", "Equalizer per group", "Lives in the tray"],
            "demo_title": "Try it here",
            "demo_note": "A live copy of Mixora on a small desktop. Drag apps between groups, open the equalizer and drag its curve, change settings, click the tray icon or press a hotkey. Apps and presets are examples, and the app ships with 389 equalizer profiles.",
            "features_title": "Grouped audio, fast",
            "features": [
                ("sliders", "Four group sliders", "Game, Chat, Media and Aux, each with its own volume and mute. A group's level applies to every app in it, including ones you open later."),
                ("pointer", "Drag or click to assign", "Running apps show up as you start them. Drag one onto a group or click it to choose."),
                ("equalizer", "An equalizer for each group", "A parametric curve you can drag, 389 ready profiles for games, music and voice, favourites and your own, plus bass, voice and treble tone sliders and a preamp. Games can switch to their own profile automatically."),
                ("gauge", "Compressor, surround and noise cancellation", "Hold loud peaks under control, add virtual surround with tuning and distance for headphones, and clean up incoming voice chat with AI noise cancellation on the Chat group."),
                ("progress", "Auto-lowering", "When a friend speaks in Discord, the groups you choose are turned down and then come back smoothly. Pick the trigger group, how much to lower and how sensitive it is."),
                ("headphones", "ChatMix", "Balance game and chat audio from a single slider. Put each group on the game or the chat side and shift the balance from the tray or with a hotkey."),
                ("speaker", "Per-group output devices", "Route each group to its own device, for example game audio to a headset and chat to speakers. No virtual devices or extra drivers."),
                ("keyboard", "Hotkeys and an interactive overlay", "Global hotkeys for group volume, mute, ChatMix, microphone and profiles. A small pop-up shows the new level and you can drag its slider."),
            ],
            "steps_title": "How it works",
            "steps": [("Open Mixora", "Apps that play sound, like games, Discord or Spotify, appear in the detected apps list."),
                      ("Assign them", "Drag each app onto Game, Chat, Media or Aux, or click it and pick a group."),
                      ("Control by group", "Move one slider or press one hotkey and the whole group follows. Shape the sound with the equalizer.")],
            "details": [("Requires", "Windows 10 (version 1809) or Windows 11"), ("Audio", "Uses Windows' own audio sessions; no virtual devices or drivers"),
                        ("Works with", "Any app that plays sound: games, voice chat, music, browsers"), ("Runs", "In the system tray, optionally at startup")],
            "faq": [("Do I need virtual audio devices or extra drivers?", "No. Mixora works with Windows' own per-app audio, and per-group output devices use your existing devices."),
                    ("What about apps I open later?", "A group's volume and mute apply to every app assigned to it, including ones that start after you set the level."),
                    ("Do the hotkeys work while I'm in a game?", "Yes, they are global hotkeys. F13 to F24 work on their own; other keys need Ctrl, Alt or Shift."),
                    ("What is ChatMix?", "One slider that trades game volume for chat volume. Each group sits on the game side or the chat side, and moving the slider fades one side as the other gets louder."),
                    ("Was Mixora called something else?", "Yes. It used to be called Groupy. It is the same app, now with an equalizer, auto-lowering and more.")],
        },
        "tr": {
            "title": "Mixora: Windows'ta uygulama seslerini gruplarla yönetin",
            "desc": "Mixora, Windows uygulamalarınızı Oyun, Sohbet, Medya ve Aux gruplarına ayırır: grup başına ses, sessize alma, ekolayzır ve otomatik kısma, sanal sürücü yok.",
            "eyebrow": "Windows için ses mikseri ve ekolayzır",
            "h1": "Uygulama seslerini gruplarla yönetin.",
            "lead": "Windows ses mikserinde uygulamaları tek tek aramak yerine çalışan uygulamalarınızı Oyun, Sohbet, Medya ve Aux gruplarına atayın, sonra her grubun sesini ve sessize almasını birlikte yönetin. Her gruba ayrı ekolayzır verin, arkadaşınız konuşunca oyunu kısın, ChatMix ile oyun ve sohbeti dengeleyin ve hepsini tepsiden ya da bir kısayolla değiştirin. Sanal ses sürücüsü gerekmez.",
            "facts": ["Windows 10 ve 11", "Sürücü ya da sanal cihaz yok", "Grup başına ekolayzır", "Tepsiden çalışır"],
            "demo_title": "Burada deneyin",
            "demo_note": "Küçük bir masaüstünde Mixora'nın canlı kopyası. Uygulamaları gruplar arasında sürükleyin, ekolayzırı açıp eğrisini sürükleyin, ayarları değiştirin, tepsi simgesine tıklayın ya da bir kısayola basın. Uygulamalar ve profiller örnektir; uygulamada 389 ekolayzır profili var.",
            "features_title": "Gruplanmış ses, hızlıca",
            "features": [
                ("sliders", "Dört grup kaydırıcısı", "Oyun, Sohbet, Medya ve Aux; her birinin kendi sesi ve sessize alması var. Grubun seviyesi içindeki tüm uygulamalara, sonradan açılanlara da uygulanır."),
                ("pointer", "Sürükleyin ya da tıklayın", "Ses çıkaran uygulamalar açıldıkça listede görünür. Birini bir gruba sürükleyin ya da tıklayıp grubunu seçin."),
                ("equalizer", "Her gruba bir ekolayzır", "Sürükleyebileceğiniz parametrik eğri, oyun, müzik ve ses için 389 hazır profil, favoriler ve kendi profilleriniz; ayrıca bas, ses ve tiz ton kaydırıcıları ve ön kazanç. Oyunlar kendi profiline kendiliğinden geçebilir."),
                ("gauge", "Kompresör, surround ve gürültü azaltma", "Yüksek tepeleri kontrol altında tutun, kulaklık için ayar ve mesafeli sanal surround ekleyin, Sohbet grubunda yapay zekâ gürültü azaltmayla gelen sesli sohbeti temizleyin."),
                ("progress", "Otomatik kısma", "Discord'da arkadaşınız konuşunca seçtiğiniz gruplar kısılır, sonra yumuşakça geri gelir. Tetikleyici grubu, ne kadar kısılacağını ve hassasiyeti siz seçersiniz."),
                ("headphones", "ChatMix", "Oyun ve sohbet sesini tek kaydırıcıyla dengeleyin. Her grubu oyun ya da sohbet tarafına koyun, dengeyi tepsiden ya da bir kısayolla değiştirin."),
                ("speaker", "Gruba özel çıkış cihazı", "Her grubu kendi cihazına gönderin; örneğin oyun sesi kulaklığa, sohbet hoparlöre. Sanal cihaz ya da ek sürücü gerekmez."),
                ("keyboard", "Kısayollar ve etkileşimli gösterge", "Grup sesi, sessize alma, ChatMix, mikrofon ve profiller için genel kısayollar. Küçük bir pencere yeni seviyeyi gösterir ve kaydırıcısını sürükleyebilirsiniz."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Mixora'yı açın", "Oyunlar, Discord ya da Spotify gibi ses çıkaran uygulamalar algılanan uygulamalar listesinde görünür."),
                      ("Gruplara atayın", "Her uygulamayı Oyun, Sohbet, Medya ya da Aux'a sürükleyin ya da tıklayıp bir grup seçin."),
                      ("Grupla yönetin", "Tek kaydırıcıyı oynatın ya da tek kısayola basın, bütün grup birlikte değişsin. Sesi ekolayzırla şekillendirin.")],
            "details": [("Gereksinim", "Windows 10 (1809 sürümü) ya da Windows 11"), ("Ses", "Windows'un kendi uygulama ses oturumlarını kullanır; sanal cihaz ya da sürücü yok"),
                        ("Uyumlu", "Ses çıkaran her uygulama: oyunlar, sesli sohbet, müzik, tarayıcılar"), ("Çalışma", "Sistem tepsisinde, isterseniz açılışta")],
            "faq": [("Sanal ses cihazı ya da ek sürücü gerekiyor mu?", "Hayır. Mixora Windows'un kendi uygulama başına ses yönetimiyle çalışır; gruba özel çıkış da mevcut cihazlarınızı kullanır."),
                    ("Sonradan açtığım uygulamalar ne olacak?", "Bir grubun sesi ve sessize alması o gruba atanan tüm uygulamalara, seviyeyi ayarladıktan sonra açılanlara da uygulanır."),
                    ("Kısayollar oyundayken çalışır mı?", "Evet, kısayollar geneldir. F13-F24 tek başına çalışır; diğer tuşlar için Ctrl, Alt ya da Shift gerekir."),
                    ("ChatMix nedir?", "Oyun sesiyle sohbet sesini birbirine karşı dengeleyen tek bir kaydırıcı. Her grup oyun ya da sohbet tarafındadır; kaydırıcıyı oynattıkça bir taraf kısılır, diğeri yükselir."),
                    ("Mixora'nın eski adı neydi?", "Groupy. Aynı uygulama; artık ekolayzır, otomatik kısma ve daha fazlasıyla.")],
        },
    },
    "vicesonar": {
        "name": "VICE Sonar", "icon": "/img/vice-sonar.png", "store": "9P40TMPLQB43", "accent": "#38bdf8", "accent2": "#a855f7",
        "category": "UtilitiesApplication", "demo": {"kind": "script", "src": "/sonar-demo/sonar-demo.js", "api": "SonarDemo", "opts": {"logo": "/img/vice-sonar.png"}, "lang": False},
        "en": {
            "title": "VICE Sonar: SteelSeries Sonar widget for Windows",
            "desc": "A SteelSeries Sonar widget for Windows: control every channel's volume, ChatMix, EQ profiles and RGB from a floating bubble or tray popup, without opening GG.",
            "eyebrow": "Companion app for SteelSeries GG Sonar",
            "h1": "The SteelSeries Sonar widget, one click away.",
            "lead": "VICE Sonar is a lightweight widget for SteelSeries GG Sonar. Change every channel's volume, route audio to different devices, balance game and chat, switch EQ profiles and set your RGB lighting from a floating bubble or a quick popup above the tray, without opening the full GG app.",
            "facts": ["Windows 10 and 11", "7 languages", "Needs SteelSeries GG with Sonar"],
            "demo_title": "Try it here",
            "demo_note": "A live copy of the VICE Sonar tray popup. Move the sliders, switch tabs, pick an EQ profile or a colour, or open Settings to assign a hotkey. Device names are examples.",
            "features_title": "All of Sonar, without opening GG",
            "features": [
                ("sliders", "Every channel", "Volume and mute for Master, Game, Chat, Media and Aux."),
                ("speaker", "Output routing", "Send each channel to a different output device right from the popup."),
                ("headphones", "ChatMix", "Balance game and chat audio with one slider."),
                ("equalizer", "EQ profiles", "Switch the EQ profile of each device in a couple of clicks."),
                ("bulb", "RGB lighting", "Set your lighting colour through GameSense, for all SteelSeries device types."),
                ("bubble", "Bubble or popup", "Use a floating Bubble widget or a compact popup above the tray, and choose which tabs each one shows."),
                ("keyboard", "Volume hotkeys", "Hold a key and use the scroll wheel or the arrow keys to change a channel; click the wheel to mute."),
                ("palette", "Themes and languages", "Several glassmorphic themes and 7 languages that switch instantly."),
                ("gauge", "Headset battery", "See your headset's battery level on supported wireless headsets, over the USB dongle or Bluetooth."),
                ("maximize", "Open GG in one click", "A button in the tray popup brings up the full SteelSeries GG window when you need it."),
            ],
            "steps_title": "How it works",
            "steps": [("Run SteelSeries GG", "VICE Sonar finds Sonar on its own and notices when GG starts or stops."),
                      ("Click the tray icon", "The popup opens above the tray with your channels, EQ and RGB."),
                      ("Or float the bubble", "Keep the Bubble widget on screen for one-click control while you play.")],
            "details": [("Requires", "Windows 10 or 11 and SteelSeries GG with the Sonar app installed and running"), ("Languages", "7, with instant switching"),
                        ("Runs", "In the system tray, no taskbar clutter"), ("Note", "An independent app; not made by or affiliated with SteelSeries")],
            "faq": [("Do I need SteelSeries GG?", "Yes. VICE Sonar controls Sonar, so SteelSeries GG with the Sonar app has to be installed and running."),
                    ("Does it replace the GG app?", "No, it works alongside it. It gives you quick access to the controls you change most, without opening the full app."),
                    ("Which devices does the RGB control support?", "Lighting is set through GameSense, which covers all SteelSeries device types."),
                    ("Is VICE Sonar made by SteelSeries?", "No. It is an independent app by Kingpindev and is not affiliated with SteelSeries."),
                    ("Is there a widget for SteelSeries Sonar on Windows?", "Yes. VICE Sonar is a small Windows widget for SteelSeries GG Sonar. It shows every channel's volume and mute, ChatMix, EQ profiles and RGB in a floating bubble or a popup above the tray, so you do not have to open the GG window."),
                    ("Can I change Sonar volume while I am in a game?", "Yes. Keep the bubble on screen, or hold a hotkey and use the scroll wheel or arrow keys to change a channel, and click the wheel to mute it. SteelSeries GG also has its own Sonar shortcuts; VICE Sonar adds a visible panel with ChatMix, EQ and RGB next to them.")],
        },
        "tr": {
            "title": "VICE Sonar: Windows için SteelSeries Sonar widget'ı",
            "desc": "Windows için SteelSeries Sonar widget'ı: kanal sesi, ChatMix, EQ profilleri ve RGB'yi yüzen baloncuktan ya da tepsiden yönetin, GG'yi açmadan.",
            "eyebrow": "SteelSeries GG Sonar için yardımcı uygulama",
            "h1": "SteelSeries Sonar widget'ı bir tık uzağınızda.",
            "lead": "VICE Sonar, SteelSeries GG Sonar için hafif bir widget. Her kanalın sesini değiştirin, sesi farklı cihazlara yönlendirin, oyunla sohbeti dengeleyin, EQ profilini değiştirin ve RGB ışığınızı ayarlayın; hepsi yüzen bir baloncuktan ya da tepsinin üstünde açılan küçük bir pencereden, tam GG uygulamasını açmadan.",
            "facts": ["Windows 10 ve 11", "7 dil", "SteelSeries GG ve Sonar gerekir"],
            "demo_title": "Burada deneyin",
            "demo_note": "VICE Sonar tepsi penceresinin canlı kopyası. Kaydırıcıları oynatın, sekmeleri değiştirin, bir EQ profili ya da renk seçin veya kısayol atamak için Settings'i açın. Cihaz adları örnektir.",
            "features_title": "GG'yi açmadan bütün Sonar",
            "features": [
                ("sliders", "Bütün kanallar", "Master, Game, Chat, Media ve Aux için ses ve sessize alma."),
                ("speaker", "Çıkış yönlendirme", "Her kanalı doğrudan pencereden farklı bir çıkış cihazına gönderin."),
                ("headphones", "ChatMix", "Oyun ve sohbet sesini tek kaydırıcıyla dengeleyin."),
                ("equalizer", "EQ profilleri", "Her cihazın EQ profilini birkaç tıkla değiştirin."),
                ("bulb", "RGB aydınlatma", "Işık rengini GameSense üzerinden, bütün SteelSeries cihaz türleri için ayarlayın."),
                ("bubble", "Baloncuk ya da pencere", "Yüzen Bubble widget'ını ya da tepsinin üstündeki küçük pencereyi kullanın; her birinde hangi sekmelerin görüneceğini seçin."),
                ("keyboard", "Ses kısayolları", "Bir tuşu basılı tutup fare tekerleği ya da ok tuşlarıyla kanalı değiştirin; tekerleğe tıklayınca sessize alır."),
                ("palette", "Temalar ve diller", "Cam görünümlü birkaç tema ve anında değişen 7 dil."),
                ("gauge", "Kulaklık pili", "Desteklenen kablosuz kulaklıklarda şarj düzeyini USB alıcı ya da Bluetooth üzerinden görün."),
                ("maximize", "GG'yi tek tıkla açın", "Tepsi penceresindeki bir düğme, ihtiyacınız olduğunda tam SteelSeries GG penceresini açar."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("SteelSeries GG'yi açın", "VICE Sonar, Sonar'ı kendisi bulur; GG açılıp kapandığında bunu fark eder."),
                      ("Tepsi simgesine tıklayın", "Kanallar, EQ ve RGB ile pencere tepsinin üstünde açılır."),
                      ("Ya da baloncuğu kullanın", "Oyun oynarken tek tıkla kontrol için Bubble widget'ını ekranda tutun.")],
            "details": [("Gereksinim", "Windows 10 ya da 11 ve kurulu, çalışan SteelSeries GG (Sonar ile)"), ("Diller", "7, anında değişir"),
                        ("Çalışma", "Sistem tepsisinde, görev çubuğunu kalabalıklaştırmaz"), ("Not", "Bağımsız bir uygulamadır; SteelSeries tarafından yapılmamıştır ve onunla bağlantılı değildir")],
            "faq": [("SteelSeries GG gerekiyor mu?", "Evet. VICE Sonar, Sonar'ı yönettiği için SteelSeries GG ve Sonar uygulaması kurulu ve açık olmalı."),
                    ("GG uygulamasının yerini mi alıyor?", "Hayır, onunla birlikte çalışır. En sık değiştirdiğiniz kontrollere tam uygulamayı açmadan hızlıca ulaşmanızı sağlar."),
                    ("RGB kontrolü hangi cihazları destekliyor?", "Işık GameSense üzerinden ayarlanır; bütün SteelSeries cihaz türlerini kapsar."),
                    ("VICE Sonar'ı SteelSeries mi yaptı?", "Hayır. Kingpindev'in bağımsız bir uygulamasıdır ve SteelSeries ile bağlantılı değildir."),
                    ("Windows için SteelSeries Sonar widget'ı var mı?", "Evet. VICE Sonar, SteelSeries GG Sonar için küçük bir Windows widget'ıdır. Her kanalın sesini ve sessize almasını, ChatMix'i, EQ profillerini ve RGB'yi yüzen bir baloncukta ya da tepsinin üstündeki pencerede gösterir; GG penceresini açmanız gerekmez."),
                    ("Oyundayken Sonar sesini değiştirebilir miyim?", "Evet. Baloncuğu ekranda tutun ya da bir tuşu basılı tutup fare tekerleği veya ok tuşlarıyla kanalı değiştirin, tekerleğe tıklayarak sessize alın. SteelSeries GG'nin kendi Sonar kısayolları da var; VICE Sonar bunların yanına ChatMix, EQ ve RGB içeren görünür bir panel ekler.")],
        },
    },
    "vorganizer": {
        "name": "vOrganizer", "icon": "/img/Vorganizer.png", "store": "9PKDPQDF6ZJL", "accent": "#3b9dff", "accent2": "#ff9500",
        "category": "UtilitiesApplication", "demo": {"kind": "frame", "src": "/vorganizer-demo/index.html", "w": 860, "h": 780},
        "en": {
            "title": "vOrganizer: sort messy folders on Windows in seconds",
            "desc": "vOrganizer sorts the files in your Downloads, Desktop or any folder into Images, Documents, Videos, Audio and more. Preview first, undo any time.",
            "eyebrow": "File organizer for Windows",
            "h1": "Messy folders, sorted in seconds.",
            "lead": "Point vOrganizer at your Downloads, Desktop, Documents or any folder and it sorts the files by type: images, documents, videos, audio, archives, code, installers and fonts each go to their own folder. See what will move before it happens, and undo the last run with one click.",
            "facts": ["Windows 10 and 11", "Works offline", "Undo any time"],
            "demo_title": "Try it here",
            "demo_note": "The real vOrganizer interface running in your browser on example folders. Pick a folder, press Preview, then Organize Now and Undo. Nothing on your computer is touched.",
            "features_title": "Order, without the busywork",
            "features": [
                ("grid", "Eight categories", "Images, Documents, Videos, Audio, Archives, Code, Executables and Fonts, recognised by dozens of file extensions."),
                ("folder", "Any folder", "One-click shortcuts for Downloads, Desktop and Documents, or choose any folder you like."),
                ("eye", "Preview first", "See which files will go where before anything moves."),
                ("progress", "Live progress", "Watch each file move with a progress bar and an activity log."),
                ("undo", "Undo", "Changed your mind? Undo puts the files from the last run back where they were."),
                ("check", "Pick what to sort", "Turn categories on or off, so only the kinds of files you choose are moved."),
                ("moon", "Light and dark", "A clean interface with a light and a dark theme."),
                ("shield", "Stays on your PC", "Everything happens locally; no account and no uploads."),
            ],
            "steps_title": "How it works",
            "steps": [("Pick a folder", "Downloads, Desktop, Documents, or any folder with Custom."),
                      ("Preview", "Check the list of files grouped by category."),
                      ("Organize", "Files move into a vOrganizer folder inside it, one subfolder per category.")],
            "details": [("Requires", "Windows 10 (version 1809) or Windows 11"), ("Where files go", "Into a vOrganizer folder inside the folder you sort, one subfolder per category; files that fit no category go to Others"),
                        ("Subfolders", "Only the files directly in the chosen folder are sorted"), ("Undo", "Restores the last organize run")],
            "faq": [("Does vOrganizer delete anything?", "No. It only moves files into category folders, and Undo moves them back."),
                    ("Where do my files end up?", "In a folder named vOrganizer inside the folder you sorted, with one subfolder per category, such as vOrganizer\\Images."),
                    ("Does it touch files in subfolders?", "No, only the files that sit directly in the folder you chose."),
                    ("Can I sort only some file types?", "Yes. Untick the categories you want to leave alone before you press Organize Now.")],
        },
        "tr": {
            "title": "vOrganizer: Windows'ta dağınık klasörleri saniyeler içinde düzenleyin",
            "desc": "vOrganizer, İndirilenler, Masaüstü ya da herhangi bir klasördeki dosyaları Görseller, Belgeler, Videolar gibi klasörlere ayırır. Önce önizleyin, geri alın.",
            "eyebrow": "Windows için dosya düzenleyici",
            "h1": "Dağınık klasörler, saniyeler içinde düzende.",
            "lead": "vOrganizer'a İndirilenler, Masaüstü, Belgeler ya da istediğiniz bir klasörü gösterin, dosyaları türüne göre ayırsın: görseller, belgeler, videolar, ses dosyaları, arşivler, kodlar, kurulum dosyaları ve yazı tipleri kendi klasörlerine gider. Neyin nereye taşınacağını önceden görün, son işlemi tek tıkla geri alın.",
            "facts": ["Windows 10 ve 11", "İnternetsiz çalışır", "İstediğiniz zaman geri alın"],
            "demo_title": "Burada deneyin",
            "demo_note": "Gerçek vOrganizer arayüzü, örnek klasörlerle tarayıcınızda çalışıyor. Bir klasör seçin, Preview'a, sonra Organize Now ve Undo'ya basın. Bilgisayarınızdaki hiçbir şeye dokunulmaz.",
            "features_title": "Uğraşmadan düzen",
            "features": [
                ("grid", "Sekiz kategori", "Görseller, Belgeler, Videolar, Ses, Arşivler, Kod, Çalıştırılabilir dosyalar ve Yazı tipleri; onlarca dosya uzantısıyla tanınır."),
                ("folder", "Her klasör", "İndirilenler, Masaüstü ve Belgeler için tek tıklık kısayollar ya da istediğiniz herhangi bir klasör."),
                ("eye", "Önce önizleme", "Hiçbir şey taşınmadan hangi dosyanın nereye gideceğini görün."),
                ("progress", "Canlı ilerleme", "Her dosyanın taşınmasını ilerleme çubuğu ve işlem kaydıyla izleyin."),
                ("undo", "Geri al", "Fikrinizi mi değiştirdiniz? Geri al, son işlemdeki dosyaları eski yerlerine koyar."),
                ("check", "Neyin ayrılacağını seçin", "Kategorileri açıp kapatın; yalnızca seçtiğiniz türdeki dosyalar taşınsın."),
                ("moon", "Açık ve koyu", "Açık ve koyu temalı sade bir arayüz."),
                ("shield", "Bilgisayarınızda kalır", "Her şey yerelde olur; hesap yok, yükleme yok."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Klasör seçin", "İndirilenler, Masaüstü, Belgeler ya da Custom ile herhangi bir klasör."),
                      ("Önizleyin", "Kategoriye göre gruplanmış dosya listesine bakın."),
                      ("Düzenleyin", "Dosyalar klasörün içindeki vOrganizer klasörüne, her kategori için bir alt klasöre taşınır.")],
            "details": [("Gereksinim", "Windows 10 (1809 sürümü) ya da Windows 11"), ("Dosyalar nereye gider", "Düzenlenen klasörün içindeki vOrganizer klasörüne, her kategori için bir alt klasöre; hiçbir kategoriye uymayanlar Others'a"),
                        ("Alt klasörler", "Yalnızca seçilen klasörde doğrudan duran dosyalar ayrılır"), ("Geri al", "Son düzenleme işlemini geri getirir")],
            "faq": [("vOrganizer bir şey siliyor mu?", "Hayır. Dosyaları yalnızca kategori klasörlerine taşır; Undo onları geri taşır."),
                    ("Dosyalarım nereye gidiyor?", "Düzenlediğiniz klasörün içinde vOrganizer adlı bir klasöre, her kategori için bir alt klasöre; örneğin vOrganizer\\Images."),
                    ("Alt klasörlerdeki dosyalara dokunuyor mu?", "Hayır, yalnızca seçtiğiniz klasörde doğrudan duran dosyalara."),
                    ("Sadece bazı dosya türlerini ayırabilir miyim?", "Evet. Organize Now'a basmadan önce dokunulmasını istemediğiniz kategorilerin işaretini kaldırın.")],
        },
    },
    "aurora": {
        "name": "Aurora Radios", "icon": "/img/Aurora.png", "store": "9NXLD94RQV1Z", "accent": "#f472b6", "accent2": "#8b5cf6",
        "category": "MultimediaApplication", "demo": {"kind": "frame", "src": "/aurora-demo/index.html", "w": 1080, "h": 720},
        "en": {
            "title": "Aurora Radios: live internet radio for Windows",
            "desc": "Aurora Radios is an internet radio player for Windows. Find live stations by mood, genre or country, see the song that's playing and keep favourites.",
            "eyebrow": "Internet radio for Windows",
            "h1": "Live radio from around the world, by mood.",
            "lead": "Discover thousands of live stations by mood, genre or country and start listening with a single click. Pick a vibe like Chill, Focus or Late Night, see the song that is playing right now, save your favourite stations and keep the music going from the tray while you work.",
            "facts": ["Windows 10 and 11", "No account", "No ads"],
            "demo_title": "Try it here",
            "demo_note": "The real Aurora Radios interface running in your browser with live stations. Pick a mood, genre or country, or search, then press play.",
            "features_title": "Radio, the way you feel",
            "features": [
                ("radio", "By mood, genre or country", "Chill, Focus, Energetic, Late Night and more, any genre, or stations from over 200 countries."),
                ("search", "Live search", "Search across thousands of stations as you type."),
                ("music", "What's playing", "See the current artist and title on supported stations."),
                ("heart", "Liked songs", "Like songs to keep them in your own list, then open them on Spotify, Apple Music or YouTube Music."),
                ("check", "Favourite stations", "Save the stations you love for quick access."),
                ("maximize", "Now playing view", "A full-screen view with album art and a live equalizer."),
                ("moon", "Two themes", "A deep animated Aurora theme, or a Windows 11 Mica theme."),
                ("discord", "Tray and Discord", "Keeps playing from the system tray after you close the window, with optional Discord Rich Presence."),
            ],
            "steps_title": "How it works",
            "steps": [("Pick a vibe", "Choose a mood, a genre or a country, or search by name."),
                      ("Press play", "The station starts right away; the current song shows where available."),
                      ("Keep it", "Save the station to Favourites and like the songs you want to find again.")],
            "details": [("Requires", "Windows 10 (version 1809) or Windows 11 and an internet connection"), ("Account", "Not needed"),
                        ("Ads", "None"), ("In the background", "Keeps playing from the system tray")],
            "faq": [("Do I need an account?", "No. Open the app and start listening."),
                    ("Are there ads?", "No, Aurora Radios shows no ads."),
                    ("Can I see which song is playing?", "Yes, for stations that share it, the artist and title appear in the player."),
                    ("Does it keep playing when I close the window?", "Yes, it keeps playing from the system tray until you stop it.")],
        },
        "tr": {
            "title": "Aurora Radios: Windows için canlı internet radyosu",
            "desc": "Aurora Radios, Windows için bir internet radyosu. Canlı istasyonları ruh hali, tür ya da ülkeye göre bulun, çalan şarkıyı görün, favorilerinizi saklayın.",
            "eyebrow": "Windows için internet radyosu",
            "h1": "Dünyanın dört bir yanından canlı radyo, ruh halinize göre.",
            "lead": "Binlerce canlı istasyonu ruh hali, tür ya da ülkeye göre keşfedin ve tek tıkla dinlemeye başlayın. Chill, Focus ya da Late Night gibi bir hava seçin, şu an çalan şarkıyı görün, sevdiğiniz istasyonları kaydedin ve çalışırken müziği tepsiden sürdürün.",
            "facts": ["Windows 10 ve 11", "Hesap gerekmez", "Reklam yok"],
            "demo_title": "Burada deneyin",
            "demo_note": "Gerçek Aurora Radios arayüzü, canlı istasyonlarla tarayıcınızda çalışıyor. Bir ruh hali, tür ya da ülke seçin veya arayın, sonra çal'a basın.",
            "features_title": "Ruh halinize göre radyo",
            "features": [
                ("radio", "Ruh hali, tür ya da ülke", "Chill, Focus, Energetic, Late Night ve daha fazlası, her tür ya da 200'den fazla ülkeden istasyonlar."),
                ("search", "Canlı arama", "Yazdıkça binlerce istasyon arasında arayın."),
                ("music", "Ne çalıyor", "Destekleyen istasyonlarda çalan sanatçı ve şarkıyı görün."),
                ("heart", "Beğenilen şarkılar", "Şarkıları beğenip kendi listenizde tutun, sonra Spotify, Apple Music ya da YouTube Music'te açın."),
                ("check", "Favori istasyonlar", "Sevdiğiniz istasyonları hızlıca ulaşmak için kaydedin."),
                ("maximize", "Şimdi çalıyor ekranı", "Albüm kapağı ve canlı ekolayzerli tam ekran görünüm."),
                ("moon", "İki tema", "Derin, hareketli Aurora teması ya da Windows 11 Mica teması."),
                ("discord", "Tepsi ve Discord", "Pencereyi kapatınca tepsiden çalmaya devam eder; isterseniz Discord'da ne dinlediğinizi gösterir."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Havayı seçin", "Bir ruh hali, tür ya da ülke seçin veya adıyla arayın."),
                      ("Çal'a basın", "İstasyon hemen başlar; destekleniyorsa çalan şarkı görünür."),
                      ("Saklayın", "İstasyonu Favorilere ekleyin, yeniden bulmak istediğiniz şarkıları beğenin.")],
            "details": [("Gereksinim", "Windows 10 (1809 sürümü) ya da Windows 11 ve internet bağlantısı"), ("Hesap", "Gerekmez"),
                        ("Reklam", "Yok"), ("Arka planda", "Sistem tepsisinden çalmaya devam eder")],
            "faq": [("Hesap gerekiyor mu?", "Hayır. Uygulamayı açın ve dinlemeye başlayın."),
                    ("Reklam var mı?", "Hayır, Aurora Radios reklam göstermez."),
                    ("Hangi şarkının çaldığını görebilir miyim?", "Evet, bu bilgiyi paylaşan istasyonlarda sanatçı ve şarkı adı oynatıcıda görünür."),
                    ("Pencereyi kapatınca çalmaya devam ediyor mu?", "Evet, siz durdurana kadar sistem tepsisinden çalmaya devam eder.")],
        },
    },
    "spotidrop": {
        "name": "SpotiDrop", "icon": "/img/SpotiDrop.png", "accent": "#1ed760", "accent2": "#22d3ee",
        "category": "MultimediaApplication", "demo": {"kind": "frame", "src": "/spotidrop-demo/index.html", "w": 1180, "h": 800},
        "cta": {"url": "https://kingpindev.com/spotidrop/SpotiDrop-Setup-0.6.0.exe", "download": True,
                "en": "Download for Windows (122 MB)", "tr": "Windows için indir (122 MB)", "en_short": "Download", "tr_short": "İndir",
                "en_text": "Download the installer and set it up in a minute. Use it only for content you have the right to download.",
                "tr_text": "Yükleyiciyi indirin, bir dakikada kurun. Yalnızca indirme hakkına sahip olduğunuz içerikler için kullanın."},
        "en": {
            "title": "SpotiDrop: music into Spotify Local Files, tagged",
            "desc": "SpotiDrop downloads music from YouTube, SoundCloud and Bandcamp, tags it with cover art and drops it into Spotify's Local Files folder.",
            "eyebrow": "Music downloader for Windows",
            "h1": "Any link in, tagged music out.",
            "lead": "Paste a YouTube, SoundCloud or Bandcamp link, search for a track, or read a Spotify album or playlist. SpotiDrop downloads the audio, adds the title, artist, album and cover art, and saves it where Spotify's Local Files picks it up. yt-dlp and ffmpeg come bundled, so there is nothing else to install.",
            "facts": ["Windows 10 and 11", "No account", "MP3 · 44.1 kHz", "yt-dlp + ffmpeg included"],
            "demo_title": "Try it here",
            "demo_note": "The real SpotiDrop interface running in your browser. It reads a made-up Spotify album and fakes the downloads, so nothing is saved. Press Download on a track.",
            "features_title": "From link to Local Files",
            "features": [
                ("music", "Spotify tab", "Paste a track, album or playlist link. SpotiDrop reads the public track list and cover, then finds the audio on YouTube or SoundCloud."),
                ("search", "Search and links", "Search for a song, or paste a link from YouTube, SoundCloud, Bandcamp and other supported sites, playlists included."),
                ("check", "Tags and cover art", "Title, artist, album, track number and cover art are written into every file."),
                ("folder", "Spotify Local Files", "Files are saved straight into your Local Files folder, ready to play in Spotify."),
                ("list", "Queue", "Download whole albums at once. Several tracks run in parallel with live progress."),
                ("grid", "Tag files you own", "Already have the audio? Point SpotiDrop at a folder and it matches and tags the files with Spotify's metadata."),
                ("refresh", "Updates itself", "The yt-dlp engine can be refreshed from inside the app, and a new version shows a banner."),
                ("shield", "No account", "Nothing to sign in to. Audio is never taken from Spotify; only its public metadata is read."),
            ],
            "steps_title": "How it works",
            "steps": [("Paste a link", "A Spotify, YouTube, SoundCloud or Bandcamp link, or search by name."),
                      ("Press Download", "SpotiDrop finds the audio, converts it and writes the tags and cover."),
                      ("Play in Spotify", "The files appear in Local Files, and in the app's Library tab.")],
            "details": [("Requires", "Windows 10 or Windows 11 and an internet connection"), ("Version", "0.6.0, about 122 MB"),
                        ("Account", "Not needed"), ("Included", "yt-dlp and ffmpeg")],
            "faq": [("Does it download audio from Spotify?", "No. Spotify is only read for track names, artists and cover art. The audio comes from YouTube or SoundCloud."),
                    ("Is it free?", "Yes, and there is no account to create."),
                    ("Which formats can I get?", "MP3 at 44.1 kHz by default, with FLAC and other formats in Settings."),
                    ("What may I download?", "Only content you have the right to download. Please respect each platform's terms.")],
        },
        "tr": {
            "title": "SpotiDrop: müzikler etiketli Spotify Yerel Dosyalar'a",
            "desc": "SpotiDrop, YouTube, SoundCloud ve Bandcamp'ten müzik indirir, kapak ve etiket ekler, Spotify'ın Yerel Dosyalar klasörüne koyar.",
            "eyebrow": "Windows için müzik indirici",
            "h1": "Link girsin, etiketli müzik çıksın.",
            "lead": "YouTube, SoundCloud ya da Bandcamp linkini yapıştırın, bir şarkı arayın veya bir Spotify albümünü ya da çalma listesini okutun. SpotiDrop sesi indirir, başlık, sanatçı, albüm ve kapak görselini ekler, Spotify'ın Yerel Dosyalar'ının göreceği yere kaydeder. yt-dlp ve ffmpeg içinde gelir, ayrıca bir şey kurmanız gerekmez.",
            "facts": ["Windows 10 ve 11", "Hesap gerekmez", "MP3 · 44.1 kHz", "yt-dlp + ffmpeg dahil"],
            "demo_title": "Burada deneyin",
            "demo_note": "Gerçek SpotiDrop arayüzü tarayıcınızda çalışıyor. Uydurma bir Spotify albümünü okur, indirmeleri taklit eder; hiçbir şey kaydedilmez. Bir parçada İndir'e basın.",
            "features_title": "Linkten Yerel Dosyalar'a",
            "features": [
                ("music", "Spotify sekmesi", "Bir şarkı, albüm ya da çalma listesi linki yapıştırın. SpotiDrop herkese açık parça listesini ve kapağı okur, sesi YouTube ya da SoundCloud'da bulur."),
                ("search", "Arama ve linkler", "Bir şarkı arayın ya da YouTube, SoundCloud, Bandcamp ve diğer desteklenen sitelerden link yapıştırın, çalma listeleri dahil."),
                ("check", "Etiket ve kapak", "Başlık, sanatçı, albüm, parça numarası ve kapak görseli her dosyaya yazılır."),
                ("folder", "Spotify Yerel Dosyalar", "Dosyalar doğrudan Yerel Dosyalar klasörünüze kaydedilir, Spotify'da çalmaya hazırdır."),
                ("list", "Kuyruk", "Albümleri toplu indirin. Birkaç parça aynı anda, canlı ilerlemeyle iner."),
                ("grid", "Kendi dosyalarınızı etiketleyin", "Ses dosyası zaten sizde mi? Bir klasör gösterin, SpotiDrop dosyaları eşleştirip Spotify bilgileriyle etiketler."),
                ("refresh", "Kendini günceller", "yt-dlp motoru uygulamadan yenilenebilir, yeni sürüm olunca bir bildirim çıkar."),
                ("shield", "Hesap yok", "Giriş yapılacak bir şey yok. Ses Spotify'dan alınmaz, yalnızca herkese açık bilgileri okunur."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Link yapıştırın", "Spotify, YouTube, SoundCloud ya da Bandcamp linki veya adıyla arama."),
                      ("İndir'e basın", "SpotiDrop sesi bulur, dönüştürür, etiket ve kapağı yazar."),
                      ("Spotify'da çalın", "Dosyalar Yerel Dosyalar'da ve uygulamanın Kütüphane sekmesinde görünür.")],
            "details": [("Gereksinim", "Windows 10 ya da Windows 11 ve internet bağlantısı"), ("Sürüm", "0.6.0, yaklaşık 122 MB"),
                        ("Hesap", "Gerekmez"), ("Dahil", "yt-dlp ve ffmpeg")],
            "faq": [("Spotify'dan ses indiriyor mu?", "Hayır. Spotify'dan yalnızca parça adı, sanatçı ve kapak okunur. Ses YouTube ya da SoundCloud'dan gelir."),
                    ("Ücretsiz mi?", "Evet, hesap açmanız da gerekmez."),
                    ("Hangi formatları alabilirim?", "Varsayılan 44.1 kHz MP3; Ayarlar'dan FLAC ve diğer formatlar seçilebilir."),
                    ("Ne indirebilirim?", "Yalnızca indirme hakkına sahip olduğunuz içerikler. Lütfen her platformun kullanım şartlarına uyun.")],
        },
    },
    "hotpad": {
        "name": "Hotpad", "icon": "/img/Hotpad.png", "accent": "#60cdff", "accent2": "#8b7bff",
        "category": "UtilitiesApplication", "demo": {"kind": "frame", "src": "/hotpad-demo/index.html?v=20261118-story2", "w": 1080, "h": 780, "lang": True},
        "cta": {"url": "https://kingpindev.com/hotpad/Hotpad-Setup-latest.exe", "download": True,
                "en": "Download for Windows", "tr": "Windows için indir", "en_short": "Download", "tr_short": "İndir",
                "en_text": "Download the installer and set it up in a minute. A second keyboard is all you need.",
                "tr_text": "Yükleyiciyi indirin, bir dakikada kurun. İhtiyacınız olan tek şey ikinci bir klavye."},
        "en": {
            "title": "Hotpad: turn a second keyboard into a macro keyboard",
            "desc": "Hotpad turns a spare keyboard into a dedicated macro keyboard for Windows: open apps, type text, send shortcuts and run sequences with one key.",
            "eyebrow": "Macro keyboard for Windows",
            "h1": "Make every key count.",
            "lead": "Plug in a spare keyboard or a small keypad and Hotpad makes it yours alone. Its keys never reach Windows; they open programs, type text, send shortcuts, run step sequences and mute your microphone. Your main keyboard keeps working as usual.",
            "facts": ["Windows 10 and 11", "Free for personal use", "English and Turkish", "Live visual editor"],
            "demo_title": "Try it here",
            "demo_note": "The real Hotpad interface running in your browser. The keyboard and apps are made up, and nothing is saved or run. Click a key to see its macro.",
            "features_title": "One key, any job",
            "features": [
                ("keyboard", "A keyboard of its own", "Pick your second keyboard by pressing a key on it. Only that keyboard is captured; every other keyboard works exactly as before."),
                ("folder", "Open anything", "Launch a program, a file or a link from a list of your installed apps, or point to any path."),
                ("bubble", "Type text", "Send an email address, a reply or a signature in one press."),
                ("sliders", "Send shortcuts", "Ctrl+Shift+Esc, Win+Shift+S or F13 to F24: choose modifiers and a key from a list."),
                ("list", "Step sequences", "Chain shortcuts, text and delays into one macro and reorder the steps."),
                ("headphones", "Microphone control", "Mute, unmute or toggle your Windows microphone, even when a game is full screen."),
                ("layers", "Profiles", "A different set of keys for each game or job. Switch from the app, the tray or a key, and drag to reorder."),
                ("tray", "Lives in the tray", "Edits apply live, it can start with Windows and it keeps your profiles in a file you can export."),
            ],
            "steps_title": "How it works",
            "steps": [("Pick your keyboard", "Press Select keyboard, then tap any key on the small one."),
                      ("Give a key a job", "Click a key and choose what it does: open, type, send or run."),
                      ("Switch profiles", "Keep a set per game and change it from the tray or a key.")],
            "details": [("Requires", "Windows 10 or 11 (64-bit) and a second keyboard"), ("Version", "1.0.0, about 53 MB"),
                        ("Price", "Free for personal use"), ("Driver", "Optional Interception driver, installed on request")],
            "faq": [("Why does it need a driver?", "Windows sees all keyboards as one. The open-source Interception driver lets Hotpad tell your second keyboard apart. Setup installs it only if you tick the box."),
                    ("Will my main keyboard be affected?", "No. Only the keyboard you pick is captured. If Hotpad closes, keyboards go back to normal on their own."),
                    ("Can I use it in online games?", "Yes, but the responsibility is yours. Check the rules of every game you play before using a macro tool: some games and their anti-cheat systems restrict input drivers or automation. League of Legends now blocks macro programs at the kernel level, so Hotpad does not work in that game."),
                    ("Where are my settings?", "In %LOCALAPPDATA%\\Hotpad\\macros.json. Updates and uninstalling keep it.")],
        },
        "tr": {
            "title": "Hotpad: ikinci klavyenizi makro klavyeye çevirin",
            "desc": "Hotpad, boştaki bir klavyeyi Windows için özel bir makro klavyeye çevirir: tek tuşla uygulama açın, metin yazın, kısayol gönderin, dizi çalıştırın.",
            "eyebrow": "Windows için makro klavye",
            "h1": "Her tuş işe yarasın.",
            "lead": "Boştaki bir klavyeyi ya da küçük bir tuş takımını takın, Hotpad onu yalnızca sizin yapsın. Tuşları Windows'a hiç gitmez; program açar, metin yazar, kısayol gönderir, adım dizileri çalıştırır ve mikrofonunuzu kapatır. Ana klavyeniz her zamanki gibi çalışır.",
            "facts": ["Windows 10 ve 11", "Kişisel kullanım için ücretsiz", "İngilizce ve Türkçe", "Canlı görsel düzenleyici"],
            "demo_title": "Burada deneyin",
            "demo_note": "Gerçek Hotpad arayüzü tarayıcınızda çalışıyor. Klavye ve uygulamalar uydurmadır; hiçbir şey kaydedilmez ya da çalıştırılmaz. Makrosunu görmek için bir tuşa tıklayın.",
            "features_title": "Tek tuş, her iş",
            "features": [
                ("keyboard", "Kendine ait bir klavye", "İkinci klavyenizi üzerinde bir tuşa basarak seçin. Yalnızca o klavye yakalanır; diğer tüm klavyeler eskisi gibi çalışır."),
                ("folder", "Her şeyi açın", "Kurulu uygulamalarınızın listesinden bir program, dosya ya da bağlantı açın, ya da herhangi bir yolu gösterin."),
                ("bubble", "Metin yazın", "Bir e-posta adresini, bir yanıtı ya da imzayı tek basışla yazın."),
                ("sliders", "Kısayol gönderin", "Ctrl+Shift+Esc, Win+Shift+S ya da F13 - F24: değiştirici tuşları ve bir tuşu listeden seçin."),
                ("list", "Adım dizileri", "Kısayolları, metni ve beklemeleri tek bir makroda zincirleyin, adımları yeniden sıralayın."),
                ("headphones", "Mikrofon denetimi", "Oyun tam ekranken bile Windows mikrofonunuzu kapatın, açın ya da tersine çevirin."),
                ("layers", "Profiller", "Her oyun ya da iş için ayrı bir tuş kümesi. Uygulamadan, tepsiden ya da bir tuştan geçin; sürükleyerek sıralayın."),
                ("tray", "Tepside yaşar", "Düzenlemeler canlı uygulanır, Windows ile başlayabilir ve profilleriniz dışa aktarabileceğiniz bir dosyada durur."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Klavyenizi seçin", "Klavye seç'e basın, sonra küçük klavyede herhangi bir tuşa dokunun."),
                      ("Bir tuşa iş verin", "Bir tuşa tıklayın ve ne yapacağını seçin: aç, yaz, gönder ya da çalıştır."),
                      ("Profil değiştirin", "Her oyun için bir küme tutun ve tepsiden ya da bir tuştan değiştirin.")],
            "details": [("Gereksinim", "Windows 10 ya da 11 (64 bit) ve ikinci bir klavye"), ("Sürüm", "1.0.0, yaklaşık 53 MB"),
                        ("Fiyat", "Kişisel kullanım için ücretsiz"), ("Sürücü", "İsteğe bağlı Interception sürücüsü, istenirse kurulur")],
            "faq": [("Neden sürücü gerekiyor?", "Windows tüm klavyeleri tek görür. Açık kaynaklı Interception sürücüsü Hotpad'in ikinci klavyenizi ayırt etmesini sağlar. Kurulum onu yalnızca kutuyu işaretlerseniz kurar."),
                    ("Ana klavyem etkilenir mi?", "Hayır. Yalnızca seçtiğiniz klavye yakalanır. Hotpad kapanırsa klavyeler kendiliğinden normale döner."),
                    ("Çevrimiçi oyunlarda kullanabilir miyim?", "Evet, kullanabilirsiniz; ancak sorumluluk size aittir. Bir makro aracı kullanmadan önce oynadığınız her oyunun kurallarını kontrol edin: bazı oyunlar ve hile önleme sistemleri giriş sürücülerini ya da otomasyonu kısıtlar. League of Legends artık makro programlarını çekirdek (kernel) seviyesinde engelliyor; bu yüzden Hotpad bu oyunda çalışmıyor."),
                    ("Ayarlarım nerede?", "%LOCALAPPDATA%\\Hotpad\\macros.json içinde. Güncelleme ve kaldırma onu korur.")],
        },
    },
    "goliath": {
        "name": "Goliath", "icon": "/img/Goliath.png", "accent": "#5865f2", "accent2": "#eb459e", "os": "Discord",
        "category": "SocialNetworkingApplication", "demo": {"kind": "script", "src": "/goliath-demo/goliath-demo.js", "api": "GoliathDemo", "opts": {"img": "/img/"}, "lang": True},
        "by": {"en": "A Discord bot by", "tr": "Bir Kingpindev Discord botu:"},
        "extra_links": {"en": [("Bot page", "https://discordbotlist.com/bots/goliath")], "tr": [("Bot sayfası", "https://discordbotlist.com/bots/goliath")]},
        "cta": {"url": "https://discord.com/oauth2/authorize?client_id=827320438258532372", "nologo": True,
                "en": "Add to Discord", "tr": "Discord'a ekle", "en_short": "Add bot", "tr_short": "Botu ekle",
                "en_text": "Add Goliath to your server and type / to see every command.", "tr_text": "Goliath'ı sunucunuza ekleyin, tüm komutları görmek için / yazın."},
        "en": {
            "title": "Goliath: all-in-one Discord bot",
            "desc": "Goliath is a multi-purpose Discord bot: moderation, levels, music and radio, a help panel and handy tools for your server, all as slash commands.",
            "eyebrow": "Multi-purpose Discord bot",
            "h1": "One bot to keep your server in order.",
            "lead": "Goliath brings moderation, a level system, music and live radio, a browsable help panel and a set of everyday tools to your Discord server. Everything is a slash command, so there is nothing to memorise: type / and pick.",
            "facts": ["Slash commands", "Moderation", "Levels", "Music and radio"],
            "demo_title": "Try it here",
            "demo_note": "A live Discord channel with Goliath in it. Click a command or type / and run it: /help, /rank, /leaderboard, /play, /queue and /ban work. Members and songs are made up, and the bot replies in Turkish.",
            "features_title": "What Goliath does",
            "features": [
                ("shield", "Moderation", "Kick, ban, timeout, warn, clear messages, slow mode, lock and unlock channels, with a log channel you choose."),
                ("progress", "Levels and XP", "Members earn XP by chatting. /rank shows progress and /leaderboard ranks the server."),
                ("music", "Music", "Play from YouTube or Spotify with a queue, pause, skip, loop, shuffle, seek and volume."),
                ("radio", "Live radio", "Open a radio panel to tune into live stations in a voice channel."),
                ("list", "Help panel", "/help is a dropdown that walks through every category and command."),
                ("grid", "Roles and logs", "Give and take roles, look up role details and set where logs go."),
                ("bulb", "Handy tools", "Translate, calculate, search Wikipedia, shorten links, set reminders and go AFK."),
                ("discord", "Server info", "User, server, avatar, invite and member statistics in one command each."),
            ],
            "steps_title": "How it works",
            "steps": [("Add it", "Invite Goliath to your server with the button above."),
                      ("Type /", "Every command shows up with a description as you type."),
                      ("Set it up", "Choose a log channel and let levels, music and moderation do the rest.")],
            "details": [("Platform", "Discord, as slash commands"), ("Cost", "Free"), ("Language", "Replies in Turkish"), ("Permissions", "Asked when you invite it")],
            "faq": [("Is Goliath free?", "Yes."),
                    ("Do I need to learn commands?", "No. Type / in any channel and Discord lists them, or open /help."),
                    ("Can it play music?", "Yes, from YouTube or Spotify links and searches in a voice channel."),
                    ("Which language does it use?", "Goliath replies in Turkish.")],
        },
        "tr": {
            "title": "Goliath: hepsi bir arada Discord botu",
            "desc": "Goliath çok amaçlı bir Discord botudur: moderasyon, seviye sistemi, müzik ve radyo, yardım paneli ve işe yarar araçlar, hepsi slash komutlarıyla.",
            "eyebrow": "Çok amaçlı Discord botu",
            "h1": "Sunucunuzu düzende tutan tek bot.",
            "lead": "Goliath, Discord sunucunuza moderasyon, seviye sistemi, müzik ve canlı radyo, gezilebilir bir yardım paneli ve günlük araçlar getirir. Her şey slash komutu, ezberlenecek bir şey yok: / yazın ve seçin.",
            "facts": ["Slash komutları", "Moderasyon", "Seviye sistemi", "Müzik ve radyo"],
            "demo_title": "Burada deneyin",
            "demo_note": "İçinde Goliath olan canlı bir Discord kanalı. Bir komuta tıklayın ya da / yazıp çalıştırın: /help, /rank, /leaderboard, /play, /queue ve /ban çalışır. Üyeler ve şarkılar uydurmadır.",
            "features_title": "Goliath neler yapar",
            "features": [
                ("shield", "Moderasyon", "Atma, yasaklama, timeout, uyarı, mesaj silme, yavaş mod, kanal kilitleme ve açma; seçtiğiniz log kanalıyla."),
                ("progress", "Seviye ve XP", "Üyeler sohbet ederek XP kazanır. /rank ilerlemeyi gösterir, /leaderboard sunucuyu sıralar."),
                ("music", "Müzik", "YouTube ya da Spotify'dan kuyruk, duraklat, atla, tekrar, karıştır, sarma ve ses ayarıyla çalın."),
                ("radio", "Canlı radyo", "Ses kanalında canlı istasyonları dinlemek için radyo panelini açın."),
                ("list", "Yardım paneli", "/help, her kategoriyi ve komutu gezdiren bir açılır menüdür."),
                ("grid", "Roller ve loglar", "Rol verin ve alın, rol bilgisine bakın, logların nereye gideceğini seçin."),
                ("bulb", "Kullanışlı araçlar", "Çeviri, hesap makinesi, Wikipedia araması, link kısaltma, hatırlatıcı ve AFK modu."),
                ("discord", "Sunucu bilgisi", "Kullanıcı, sunucu, avatar, davet ve üye istatistikleri, her biri tek komutla."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Ekleyin", "Yukarıdaki düğmeyle Goliath'ı sunucunuza davet edin."),
                      ("/ yazın", "Yazarken her komut açıklamasıyla listelenir."),
                      ("Ayarlayın", "Bir log kanalı seçin; seviye, müzik ve moderasyon gerisini halleder.")],
            "details": [("Platform", "Discord, slash komutlarıyla"), ("Ücret", "Ücretsiz"), ("Dil", "Türkçe yanıt verir"), ("İzinler", "Davet ederken sorulur")],
            "faq": [("Goliath ücretsiz mi?", "Evet."),
                    ("Komut öğrenmem gerekiyor mu?", "Hayır. Herhangi bir kanalda / yazın, Discord listeler; ya da /help açın."),
                    ("Müzik çalabilir mi?", "Evet, ses kanalında YouTube ya da Spotify linkleri ve aramalarından."),
                    ("Hangi dili kullanıyor?", "Goliath Türkçe yanıt verir.")],
        },
    },
    "lolable": {
        "name": "Lolable", "icon": "/img/Lolable.png", "accent": "#0ac8b9", "accent2": "#c8aa6e", "os": "Discord",
        "category": "SocialNetworkingApplication", "demo": {"kind": "script", "src": "/lolable-demo/lolable-demo.js", "api": "LolableDemo", "opts": {"img": "/img/"}, "lang": True},
        "by": {"en": "A Discord bot by", "tr": "Bir Kingpindev Discord botu:"},
        "privacy": "https://kingpindev.com/lolable-privacy-policy",
        "extra_links": {"en": [("Terms of service", "https://kingpindev.com/lolable-terms-of-service")], "tr": [("Kullanım şartları", "https://kingpindev.com/lolable-terms-of-service")]},
        "cta": {"url": "https://discord.com/oauth2/authorize?client_id=973544925297799258", "nologo": True,
                "en": "Add to Discord", "tr": "Discord'a ekle", "en_short": "Add bot", "tr_short": "Botu ekle",
                "en_text": "Add Lolable to your server, link your Riot ID and run /profil.", "tr_text": "Lolable'ı sunucunuza ekleyin, Riot ID'nizi bağlayın ve /profil yazın."},
        "en": {
            "title": "Lolable: League of Legends bot for Discord",
            "desc": "Lolable shows League of Legends ranks, last-match breakdowns, live match scouting and server leaderboards for your Discord community.",
            "eyebrow": "League of Legends bot for Discord",
            "h1": "Your server's League stats, in Discord.",
            "lead": "Link a Riot ID and Lolable turns it into rank and LP cards, form and KDA, champion mastery and a coaching note. Check your last match page by page, scout a live game with ban suggestions, compare two players and see who leads your server.",
            "facts": ["Slash commands", "Rank and LP", "Live match report", "Server leaderboard"],
            "demo_title": "Try it here",
            "demo_note": "A live Discord channel with Lolable in it. Run /profil, /sonmac, /live, /compare, /gunluk, /championpool, /leaderboard or /duo. The players and numbers are made up, and the bot replies in Turkish.",
            "features_title": "What Lolable does",
            "features": [
                ("discord", "Riot ID linking", "/bagla links your Riot ID to your Discord account, with optional rank roles."),
                ("shield", "Rank and form", "/profil is a paged card: league, form, performance, champions and a coach note."),
                ("progress", "Last match", "/sonmac breaks your latest ranked game into summary, build, damage, economy and coach pages."),
                ("eye", "Live scouting", "/live shows both teams, risk tags, streaks and ban suggestions while a game is running."),
                ("sort", "Compare", "/compare puts rank, win rate, KDA, CS and gold side by side for two players."),
                ("calendar", "Daily summary", "/gunluk sums up the last 24 hours of ranked games with your best match."),
                ("heart", "Server leaderboard", "/leaderboard ranks linked players by SoloQ, and /duo finds partners in a similar league."),
                ("bubble", "Match feed", "/feed posts match results, rank changes and streaks to a channel you pick."),
            ],
            "steps_title": "How it works",
            "steps": [("Add it", "Invite Lolable to your server with the button above."),
                      ("Link your Riot ID", "Run /bagla with your Riot ID and tag."),
                      ("Check in", "Use /profil, /sonmac or /live whenever you want a read on a game.")],
            "details": [("Platform", "Discord, as slash commands"), ("Data", "Riot Games public API"), ("Language", "Replies in Turkish"),
                        ("Affiliation", "Not endorsed by Riot Games")],
            "faq": [("Do I need to link my account?", "Linking is needed for /me and the leaderboard. You can also look up any Riot ID with /profil."),
                    ("Where does the data come from?", "From Riot Games' public API."),
                    ("Is it affiliated with Riot Games?", "No. Lolable is not endorsed or supported by Riot Games."),
                    ("Which language does it use?", "Lolable replies in Turkish.")],
        },
        "tr": {
            "title": "Lolable: Discord için League of Legends botu",
            "desc": "Lolable, Discord topluluğunuz için League of Legends rank'ı, son maç analizi, canlı maç raporu ve sunucu liderlik tablosu sunar.",
            "eyebrow": "Discord için League of Legends botu",
            "h1": "Sunucunuzun League istatistikleri Discord'da.",
            "lead": "Bir Riot ID bağlayın, Lolable onu rank ve LP kartına, forma ve KDA'ya, şampiyon ustalıklarına ve bir koç notuna çevirsin. Son maçınızı sayfa sayfa inceleyin, canlı bir oyunu ban önerileriyle keşfedin, iki oyuncuyu karşılaştırın ve sunucunuzda kimin önde olduğunu görün.",
            "facts": ["Slash komutları", "Rank ve LP", "Canlı maç raporu", "Sunucu liderlik tablosu"],
            "demo_title": "Burada deneyin",
            "demo_note": "İçinde Lolable olan canlı bir Discord kanalı. /profil, /sonmac, /live, /compare, /gunluk, /championpool, /leaderboard ya da /duo çalıştırın. Oyuncular ve sayılar uydurmadır.",
            "features_title": "Lolable neler yapar",
            "features": [
                ("discord", "Riot ID bağlama", "/bagla, Riot ID'nizi Discord hesabınıza bağlar; isteğe bağlı rank rolleriyle."),
                ("shield", "Rank ve form", "/profil sayfalı bir karttır: lig, form, performans, şampiyonlar ve koç notu."),
                ("progress", "Son maç", "/sonmac son ranked oyununuzu özet, build, hasar, ekonomi ve koç sayfalarına ayırır."),
                ("eye", "Canlı scouting", "/live, oyun sürerken iki takımı, risk etiketlerini, serileri ve ban önerilerini gösterir."),
                ("sort", "Karşılaştırma", "/compare iki oyuncunun rank, win rate, KDA, CS ve altınını yan yana koyar."),
                ("calendar", "Günlük özet", "/gunluk son 24 saatteki ranked maçları en iyi maçınızla birlikte özetler."),
                ("heart", "Sunucu liderlik tablosu", "/leaderboard bağlı oyuncuları SoloQ'ya göre sıralar, /duo benzer ligde partner bulur."),
                ("bubble", "Maç akışı", "/feed maç sonuçlarını, rank değişimlerini ve serileri seçtiğiniz kanala gönderir."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Ekleyin", "Yukarıdaki düğmeyle Lolable'ı sunucunuza davet edin."),
                      ("Riot ID'nizi bağlayın", "Riot ID ve tag'inizle /bagla çalıştırın."),
                      ("Bakın", "Bir oyunu görmek istediğinizde /profil, /sonmac ya da /live kullanın.")],
            "details": [("Platform", "Discord, slash komutlarıyla"), ("Veri", "Riot Games herkese açık API'si"), ("Dil", "Türkçe yanıt verir"),
                        ("Bağlantı", "Riot Games tarafından onaylanmamıştır")],
            "faq": [("Hesabımı bağlamam gerekiyor mu?", "/me ve liderlik tablosu için bağlamak gerekir. /profil ile herhangi bir Riot ID'ye de bakabilirsiniz."),
                    ("Veriler nereden geliyor?", "Riot Games'in herkese açık API'sinden."),
                    ("Riot Games ile bağlantılı mı?", "Hayır. Lolable, Riot Games tarafından onaylanmış veya desteklenen bir proje değildir."),
                    ("Hangi dili kullanıyor?", "Lolable Türkçe yanıt verir.")],
        },
    },
    "glidesnap": {
        "name": "GlideSnap", "icon": "/img/GlideSnap.png", "store": "9PND7TH314ZD", "accent": "#70ffb2", "accent2": "#3b82f6",
        "category": "UtilitiesApplication", "demo": {"kind": "script", "src": "/glidesnap-demo/glidesnap-demo.js", "api": "GlideSnapDemo", "opts": {"img": "/img/"}, "lang": True},
        "en": {
            "title": "GlideSnap: move and resize any Windows window with Alt",
            "desc": "GlideSnap moves and resizes Windows windows from anywhere: hold Alt, drag, and snap them to edges and grids. Light, no account, from Microsoft Store.",
            "eyebrow": "Window manager for Windows",
            "h1": "Grab any window from anywhere.",
            "lead": "GlideSnap brings the window handling of Linux desktops to Windows. Hold Alt and drag a window by any part of it to move it, drag with the right button to resize from the nearest corner or edge, and drop it on an edge to snap it. No more aiming for the title bar.",
            "facts": ["Windows 10 and 11", "Alt + drag", "Snap and grid", "Lives in the tray"],
            "demo_title": "Try it here",
            "demo_note": "A small desktop running in your browser. Hold Alt, or tap the on-screen Alt key, then drag a window by its body. Right drag resizes, the wheel changes opacity, and dropping on an edge snaps it.",
            "features_title": "What GlideSnap does",
            "features": [
                ("move", "Move from anywhere", "Alt + left drag moves a window by any part of it, not just the title bar."),
                ("maximize", "Resize from any corner", "Alt + right drag resizes from the nearest corner or edge, so you always grab the right one."),
                ("grid", "Snap and grid", "Drop a window on an edge to maximize or tile it. Turn on 2x1, 3x1, 2x2 or 3x2 grids when you want them."),
                ("eye", "Opacity", "Alt + wheel makes a window see-through, handy for keeping an eye on what is behind it."),
                ("check", "Always on top", "Alt + middle click pins a window above the rest and unpins it again."),
                ("undo", "Back to its size", "Dragging a snapped window out gives it back its previous size."),
                ("keyboard", "Your own keys", "Choose Alt, Ctrl or Shift and what each mouse button does."),
                ("tray", "Stays out of the way", "Lives in the tray, can start with Windows and skips apps you exclude by title, class or .exe."),
            ],
            "steps_title": "How it works",
            "steps": [("Install it", "Get GlideSnap from Microsoft Store. It starts in the system tray."),
                      ("Hold Alt", "Drag any window by any part of it. Right drag resizes."),
                      ("Tune it", "Open the settings to change keys, snapping, grids and exclusions.")],
            "details": [("Platform", "Windows 10 and 11"), ("Account", "None"), ("Language", "English"), ("Where", "Microsoft Store")],
            "faq": [("Does it work on every window?", "On almost all of them. Windows does not let a normal app control elevated or protected windows."),
                    ("Can I change the Alt key?", "Yes. Pick Alt, Ctrl or Shift and set what each mouse button does."),
                    ("Can I exclude an app?", "Yes. Exclude by window title, window class or .exe name, or pause GlideSnap from the tray."),
                    ("Does it run at startup?", "Only if you turn that option on.")],
        },
        "tr": {
            "title": "GlideSnap: Alt ile her Windows penceresini taşıyın ve boyutlandırın",
            "desc": "GlideSnap, Alt'a basıp sürükleyerek pencereleri her yerinden taşır ve boyutlandırır, kenarlara ve ızgaraya oturtur. Hafif, hesapsız, Microsoft Store'dan.",
            "eyebrow": "Windows için pencere yöneticisi",
            "h1": "Pencereyi her yerinden tutun.",
            "lead": "GlideSnap, Linux masaüstlerindeki pencere yönetimini Windows'a getirir. Alt'ı basılı tutup pencerenin herhangi bir yerinden sürükleyerek taşıyın, sağ tuşla sürükleyerek en yakın köşeden ya da kenardan boyutlandırın, kenara bırakarak oturtun. Başlık çubuğunu aramak yok.",
            "facts": ["Windows 10 ve 11", "Alt + sürükle", "Snap ve ızgara", "Tepsiden çalışır"],
            "demo_title": "Burada deneyin",
            "demo_note": "Tarayıcınızda çalışan küçük bir masaüstü. Alt'ı basılı tutun ya da ekrandaki Alt tuşuna dokunun, sonra pencereyi gövdesinden sürükleyin. Sağ tuşla sürükleme boyutlandırır, tekerlek şeffaflığı değiştirir, kenara bırakmak oturtur.",
            "features_title": "GlideSnap neler yapar",
            "features": [
                ("move", "Her yerinden taşıyın", "Alt + sol tuşla sürükleyerek pencereyi sadece başlık çubuğundan değil, herhangi bir yerinden taşıyın."),
                ("maximize", "Her köşeden boyutlandırın", "Alt + sağ tuşla sürükleyince en yakın köşe ya da kenar boyutlanır, doğru yeri tutmak zorunda kalmazsınız."),
                ("grid", "Snap ve ızgara", "Pencereyi kenara bırakarak büyütün ya da yarıya oturtun. İsterseniz 2x1, 3x1, 2x2 veya 3x2 ızgaraları açın."),
                ("eye", "Şeffaflık", "Alt + tekerlek pencereyi saydamlaştırır; arkasında olanı takip etmek için kullanışlıdır."),
                ("check", "Her zaman üstte", "Alt + orta tık pencereyi diğerlerinin üstüne sabitler, tekrar basınca bırakır."),
                ("undo", "Eski boyutuna dönsün", "Oturtulmuş bir pencereyi sürükleyip çıkarınca önceki boyutunu geri alır."),
                ("keyboard", "Kendi tuşlarınız", "Alt, Ctrl ya da Shift seçin; her fare tuşunun ne yapacağını belirleyin."),
                ("tray", "Yolunuza çıkmaz", "Tepsiden çalışır, Windows ile başlayabilir; başlık, sınıf ya da .exe adıyla dışarıda bırakılan uygulamalara dokunmaz."),
            ],
            "steps_title": "Nasıl çalışır",
            "steps": [("Kurun", "GlideSnap'i Microsoft Store'dan edinin. Sistem tepsisinde başlar."),
                      ("Alt'a basın", "Pencereyi herhangi bir yerinden sürükleyin. Sağ tuşla sürüklemek boyutlandırır."),
                      ("Ayarlayın", "Tuşları, oturtmayı, ızgaraları ve hariç tutulanları ayarlardan değiştirin.")],
            "details": [("Platform", "Windows 10 ve 11"), ("Hesap", "Gerekmez"), ("Dil", "İngilizce"), ("Nereden", "Microsoft Store")],
            "faq": [("Her pencerede çalışır mı?", "Hemen hepsinde. Windows, normal bir uygulamanın yükseltilmiş ya da korumalı pencereleri yönetmesine izin vermez."),
                    ("Alt tuşunu değiştirebilir miyim?", "Evet. Alt, Ctrl ya da Shift seçin, her fare tuşunun işlevini belirleyin."),
                    ("Bir uygulamayı hariç tutabilir miyim?", "Evet. Pencere başlığı, sınıfı ya da .exe adıyla hariç tutun; ya da tepsiden GlideSnap'i duraklatın."),
                    ("Windows ile açılıyor mu?", "Sadece o seçeneği açarsanız.")],
        },
    },
}

UI = {
    "en": {"features": "Features", "demo": "Demo", "faq": "FAQ", "store": "Get it from Microsoft Store", "store_short": "Microsoft Store",
           "try": "Try the live demo", "details": "Details", "faq_title": "Questions", "more": "More apps by Kingpindev",
           "by": "A Windows app by", "privacy": "Privacy policy", "lang_name": "English", "other": "tr", "other_label": "Türkçe",
           "cta_title": "Ready to try {}?", "cta_text": "Get it from the Microsoft Store and set it up in a minute.", "home": "All apps"},
    "tr": {"features": "Özellikler", "demo": "Demo", "faq": "SSS", "store": "Microsoft Store'dan edinin", "store_short": "Microsoft Store",
           "try": "Canlı demoyu deneyin", "details": "Ayrıntılar", "faq_title": "Sık sorulanlar", "more": "Kingpindev'in diğer uygulamaları",
           "by": "Bir Kingpindev Windows uygulaması:", "privacy": "Gizlilik politikası", "lang_name": "Türkçe", "other": "en", "other_label": "English",
           "cta_title": "{} denemeye hazır mısınız?", "cta_text": "Microsoft Store'dan indirin, bir dakikada kurun.", "home": "Tüm uygulamalar"},
}

OTHER_APPS = [("lunadock", "LunaDock", "/img/lunadock.png"), ("mixora", "Mixora", "/img/FluentMixer.png"), ("vicesonar", "VICE Sonar", "/img/vice-sonar.png"),
              ("vorganizer", "vOrganizer", "/img/Vorganizer.png"), ("aurora", "Aurora Radios", "/img/Aurora.png"),
              ("spotidrop", "SpotiDrop", "/img/SpotiDrop.png"), ("hotpad", "Hotpad", "/img/Hotpad.png"), ("goliath", "Goliath", "/img/Goliath.png"), ("lolable", "Lolable", "/img/Lolable.png"),
              ("glidesnap", "GlideSnap", "/img/GlideSnap.png")]

WIN_LOGO = '<svg viewBox="0 0 88 88" width="15" height="15" aria-hidden="true"><path fill="currentColor" d="M0 12.4l35.7-4.9v34.4H0zM40 6.8L87.3 0v41.5H40zM0 45.7h35.7v34.5L0 75.3zM40 45.7h47.3V88L40 81.4z"/></svg>'


def e(text: str) -> str:
    return html.escape(text, quote=True)


def icon(name: str) -> str:
    return (f'<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{ICONS[name]}"/></svg>')


def url(slug: str, lang: str) -> str:
    return f"https://{slug}.kingpindev.com/" + ("tr/" if lang == "tr" else "")


def page(slug: str, app: dict, lang: str) -> str:
    c, u = app[lang], UI[lang]
    cta = app.get("cta")
    store = cta["url"] if cta else STORE.format(app["store"])
    btn_label = cta[lang] if cta else u["store"]
    btn_short = cta[lang + "_short"] if cta else u["store_short"]
    btn_logo = "" if cta and cta.get("nologo") else WIN_LOGO
    dl = " download" if cta and cta.get("download") else ""
    by = app.get("by", {}).get(lang, u["by"])
    cta_text = cta[lang + "_text"] if cta else u["cta_text"]
    other = u["other"]
    assert 25 <= len(c["desc"]) <= 160, (slug, lang, len(c["desc"]))
    demo = app["demo"]
    if demo["kind"] == "script":
        opts = dict(demo["opts"])
        if demo.get("lang"):
            opts["lang"] = lang
        demo_html = (f'<div class="demo-box demo-script" data-api="{demo["api"]}" data-opts="{e(json.dumps(opts))}"></div>'
                     f'<script src="{demo["src"]}" defer></script>')
    else:
        src = demo["src"] + (("&" if "?" in demo["src"] else "?") + "lang=" + lang if demo.get("lang") else "")
        demo_html = (f'<div class="demo-box demo-frame" data-w="{demo["w"]}" data-h="{demo["h"]}">'
                     f'<iframe src="{e(src)}" width="{demo["w"]}" height="{demo["h"]}" title="{e(app["name"])} demo" loading="lazy"></iframe></div>')
    ld = {
        "@context": "https://schema.org", "@type": "SoftwareApplication", "name": app["name"], "operatingSystem": app.get("os", "Windows 10, Windows 11"),
        "applicationCategory": app["category"], "description": c["desc"], "url": url(slug, lang), "image": f"https://{slug}.kingpindev.com/img/og-{slug}.jpg",
        "installUrl": store, "inLanguage": lang, "author": {"@type": "Person", "name": "Burak Pekel", "url": "https://kingpindev.com/"},
        "publisher": {"@type": "Organization", "name": "Kingpindev", "url": "https://kingpindev.com/"},
    }
    features = "".join(f'<article class="feat">{icon(i)}<h3>{e(t)}</h3><p>{e(d)}</p></article>' for i, t, d in c["features"])
    steps = "".join(f'<li><b>{n}</b><h3>{e(t)}</h3><p>{e(d)}</p></li>' for n, (t, d) in enumerate(c["steps"], 1))
    details = "".join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in c["details"])
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in c["faq"])
    facts = "".join(f"<li>{e(f)}</li>" for f in c["facts"])
    others = "".join(
        f'<a class="other" href="{url(s, lang)}"><img src="{ic}" alt="" width="40" height="40" loading="lazy"><span>{e(n)}</span></a>'
        for s, n, ic in OTHER_APPS if s != slug)
    others += f'<a class="other" href="https://notchify.app/"><img src="/img/notchify.png" alt="" width="40" height="40" loading="lazy"><span>Notchify</span></a>'
    others += f'<a class="other" href="https://bokmails.com/"><img src="/img/BokMail.png" alt="" width="40" height="40" loading="lazy"><span>BokMail</span></a>'
    privacy = f' · <a href="{app["privacy"]}">{u["privacy"]}</a>' if app.get("privacy") else ""
    for label, href in app.get("extra_links", {}).get(lang, []):
        privacy += f' · <a href="{href}">{e(label)}</a>'
    return f"""<!doctype html>
<html lang="{lang}" translate="no">
<head>
<meta charset="utf-8">
<meta name="google" content="notranslate">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(c["title"])}</title>
<meta name="description" content="{e(c["desc"])}">
<link rel="canonical" href="{url(slug, lang)}">
<link rel="alternate" hreflang="en" href="{url(slug, 'en')}">
<link rel="alternate" hreflang="tr" href="{url(slug, 'tr')}">
<link rel="alternate" hreflang="x-default" href="{url(slug, 'en')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kingpindev">
<meta property="og:locale" content="{'tr_TR' if lang == 'tr' else 'en_US'}">
<meta property="og:url" content="{url(slug, lang)}">
<meta property="og:title" content="{e(c["title"])}">
<meta property="og:description" content="{e(c["desc"])}">
<meta property="og:image" content="https://{slug}.kingpindev.com/img/og-{slug}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#070a12">
<link rel="icon" type="image/png" href="{app["icon"]}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/app-sites/site.css">
<script src="/app-sites/site.js" defer></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>:root{{--accent:{app["accent"]};--accent2:{app["accent2"]}}}</style>
</head>
<body data-lang="{lang}" data-other="{url(slug, other)}">
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{url(slug, lang)}"><img src="{app["icon"]}" alt="" width="32" height="32"><span>{e(app["name"])}</span></a>
    <nav class="links"><a href="#demo">{u["demo"]}</a><a href="#features">{u["features"]}</a><a href="#faq">{u["faq"]}</a></nav>
    <a class="lang" href="{url(slug, other)}" hreflang="{other}" lang="{other}" data-lang-switch="{other}">{u["other_label"]}</a>
    <a class="btn btn-sm" href="{store}"{dl}>{btn_logo}<span>{btn_short}</span></a>
  </div>
</header>
<main>
  <section class="hero">
    <div class="wrap">
      <img class="hero-icon" src="{app["icon"]}" alt="{e(app["name"])}" width="96" height="96">
      <p class="eyebrow">{e(c["eyebrow"])}</p>
      <h1>{e(c["h1"])}</h1>
      <p class="lead">{e(c["lead"])}</p>
      <div class="cta"><a class="btn" href="{store}"{dl}>{btn_logo}<span>{btn_label}</span></a><a class="btn btn-ghost" href="#demo">{u["try"]}</a></div>
      <ul class="facts">{facts}</ul>
    </div>
  </section>
  <section id="demo" class="demo">
    <div class="wrap">
      <h2>{e(c["demo_title"])}</h2>
      {demo_html}
      <p class="note">{e(c["demo_note"])}</p>
    </div>
  </section>
  <section id="features" class="features">
    <div class="wrap">
      <h2>{e(c["features_title"])}</h2>
      <div class="feat-grid">{features}</div>
    </div>
  </section>
  <section class="steps">
    <div class="wrap">
      <h2>{e(c["steps_title"])}</h2>
      <ol class="step-list">{steps}</ol>
    </div>
  </section>
  <section class="details">
    <div class="wrap">
      <h2>{u["details"]}</h2>
      <dl>{details}</dl>
    </div>
  </section>
  <section id="faq" class="faq">
    <div class="wrap">
      <h2>{u["faq_title"]}</h2>
      {faq}
    </div>
  </section>
  <section class="final">
    <div class="wrap">
      <img src="{app["icon"]}" alt="" width="72" height="72" loading="lazy">
      <h2>{e(u["cta_title"].format(app["name"]))}</h2>
      <p>{cta_text}</p>
      <a class="btn" href="{store}"{dl}>{btn_logo}<span>{btn_label}</span></a>
    </div>
  </section>
  <section class="more">
    <div class="wrap">
      <h2>{u["more"]}</h2>
      <div class="others">{others}</div>
    </div>
  </section>
</main>
<footer class="foot">
  <div class="wrap">{by} <a href="https://kingpindev.com/">Kingpindev</a> · <a href="https://kingpindev.com/#projects">{u["home"]}</a>{privacy}</div>
</footer>
</body>
</html>
"""

HUB = {
    "en": {"title": "Kingpindev apps: Windows apps and Discord bots", "desc": "Every Windows app and Discord bot by Kingpindev in one place: desktop tools, music and radio, and bots for your server.",
           "eyebrow": "Kingpindev apps", "h1a": "Small apps that make", "h1b": "Windows feel better.",
           "lead": "Windows apps and Discord bots built by Burak Pekel. Pick one to see what it does and try it live in your browser.",
           "win": "Windows app", "bot": "Discord bot", "all": "All", "wins": "Windows apps", "bots": "Discord bots",
           "view": "See the app", "home": "kingpindev.com", "lang_name": "Türkçe", "other": "tr",
           "flag": "Flagship", "n_h1": "The Dynamic Island for Windows.",
           "n_desc": "Music with synced lyrics, notifications, clipboard history, widgets, screen recording, Discord controls and more, in one island at the top of your screen.",
           "n_cta": "Visit notchify.app", "s_apps": "apps and bots", "s_demo": "live demos in your browser", "s_store": "on the Microsoft Store",
           "made": "Made by Burak Pekel in Türkiye.", "filter": "Filter apps",
           "m_t": "More on kingpindev.com", "m_d": "Every project I have built, my music and more.", "m_cta": "Visit kingpindev.com"},
    "tr": {"title": "Kingpindev uygulamaları: Windows uygulamaları ve Discord botları", "desc": "Kingpindev'in tüm Windows uygulamaları ve Discord botları tek yerde: masaüstü araçları, müzik ve radyo, sunucunuz için botlar.",
           "eyebrow": "Kingpindev uygulamaları", "h1a": "Windows'u daha iyi yapan", "h1b": "küçük uygulamalar.",
           "lead": "Burak Pekel'in geliştirdiği Windows uygulamaları ve Discord botları. Birini seçin, ne yaptığını görün ve tarayıcıda canlı deneyin.",
           "win": "Windows uygulaması", "bot": "Discord botu", "all": "Tümü", "wins": "Windows uygulamaları", "bots": "Discord botları",
           "view": "Uygulamayı gör", "home": "kingpindev.com", "lang_name": "English", "other": "en",
           "flag": "Öne çıkan", "n_h1": "Windows için Dinamik Ada.",
           "n_desc": "Senkron sözlerle müzik, bildirimler, pano geçmişi, widget'lar, ekran kaydı, Discord kontrolleri ve daha fazlası, ekranınızın üstündeki tek bir adada.",
           "n_cta": "notchify.app'e git", "s_apps": "uygulama ve bot", "s_demo": "tarayıcıda canlı demo", "s_store": "Microsoft Store'da",
           "made": "Burak Pekel tarafından Türkiye'de geliştirildi.", "filter": "Uygulamaları filtrele",
           "m_t": "Daha fazlası kingpindev.com'da", "m_d": "Geliştirdiğim tüm projeler, müziklerim ve daha fazlası.", "m_cta": "kingpindev.com'a git"},
}
HUB_STYLE = """
body{background:#05070d;overflow-x:hidden}
.bg{position:fixed;inset:0;z-index:-1;pointer-events:none;overflow:hidden}
.bg i{position:absolute;width:46vmax;height:46vmax;border-radius:50%;filter:blur(90px);opacity:.28;animation:drift 26s ease-in-out infinite alternate}
.bg i:nth-child(1){background:#8b5cf6;left:-12vmax;top:-18vmax}
.bg i:nth-child(2){background:#38bdf8;right:-14vmax;top:-6vmax;animation-delay:-8s}
.bg i:nth-child(3){background:#ec4899;left:30vw;top:38vh;opacity:.14;animation-delay:-16s}
.bg::after{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.07) 1px,transparent 1px);background-size:26px 26px;
  -webkit-mask-image:radial-gradient(80% 60% at 50% 0%,#000 30%,transparent 80%);mask-image:radial-gradient(80% 60% at 50% 0%,#000 30%,transparent 80%)}
@keyframes drift{to{transform:translate(6vmax,5vmax) scale(1.12)}}
.hub-hero{text-align:center;padding:84px 0 36px}
.pill{display:inline-flex;align-items:center;gap:8px;padding:6px 14px;border-radius:99px;border:1px solid var(--line);background:rgba(255,255,255,.04);
  font-size:13px;font-weight:600;color:var(--muted);letter-spacing:.02em}
.pill i{width:7px;height:7px;border-radius:50%;background:#22c55e;box-shadow:0 0 12px #22c55e}
.hub-hero h1{font-size:clamp(38px,6.6vw,74px);font-weight:800;letter-spacing:-.035em;line-height:1.02;margin:22px auto 0;max-width:20ch}
.hub-hero h1 span{display:block;background:linear-gradient(100deg,#c4b5fd 0%,#7dd3fc 45%,#f0abfc 90%);-webkit-background-clip:text;background-clip:text;color:transparent}
.hub-hero .lead{max-width:600px;margin:22px auto 0;color:var(--muted);font-size:18px}
.orbit{display:flex;justify-content:center;flex-wrap:wrap;gap:14px;margin:40px auto 0;max-width:840px}
.orbit a{width:64px;height:64px;border-radius:18px;display:grid;place-items:center;background:rgba(255,255,255,.05);border:1px solid var(--line);
  box-shadow:0 10px 30px color-mix(in srgb,var(--c) 22%,transparent);animation:bob 5s ease-in-out infinite;animation-delay:calc(var(--i) * -.55s);transition:transform .2s,border-color .2s}
.orbit a:hover{transform:translateY(-6px) scale(1.08);border-color:color-mix(in srgb,var(--c) 70%,transparent)}
.orbit img{width:44px;height:44px;border-radius:12px}
@keyframes bob{50%{translate:0 -7px}}
.stats{display:flex;justify-content:center;flex-wrap:wrap;gap:10px 34px;margin:38px 0 0;padding:0;list-style:none;color:var(--muted);font-size:14.5px}
.stats b{color:var(--text);font-size:17px;margin-right:6px}
.filters{display:flex;justify-content:center;margin:46px 0 26px}
.seg{display:inline-flex;gap:4px;padding:5px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.035)}
.seg button{all:unset;cursor:pointer;padding:9px 16px;border-radius:10px;font-size:14.5px;font-weight:600;color:var(--muted);white-space:nowrap;transition:background .2s,color .2s}
.seg button span{opacity:.55;margin-left:6px;font-weight:500}
.seg button:hover{color:var(--text)}
.seg button[aria-pressed=true]{background:rgba(255,255,255,.1);color:var(--text)}
.seg button:focus-visible{outline:2px solid #a78bfa;outline-offset:2px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;padding-bottom:90px}
.card{--mx:50%;--my:0%;position:relative;display:flex;flex-direction:column;gap:14px;padding:24px;border-radius:22px;text-decoration:none;color:inherit;
  background:linear-gradient(180deg,rgba(255,255,255,.055),rgba(255,255,255,.02));border:1px solid var(--line);overflow:hidden;isolation:isolate;
  transition:transform .25s cubic-bezier(.2,.8,.2,1),border-color .25s,box-shadow .25s}
.card::before{content:"";position:absolute;inset:0;z-index:-1;opacity:.55;transition:opacity .3s;
  background:radial-gradient(70% 55% at 0% 0%,color-mix(in srgb,var(--c) 26%,transparent),transparent 70%)}
.card::after{content:"";position:absolute;inset:0;z-index:-1;opacity:0;transition:opacity .3s;
  background:radial-gradient(360px circle at var(--mx) var(--my),color-mix(in srgb,var(--c) 20%,transparent),transparent 60%)}
.card:hover{transform:translateY(-4px);border-color:color-mix(in srgb,var(--c) 55%,transparent);box-shadow:0 24px 60px -20px color-mix(in srgb,var(--c) 45%,transparent)}
.card:hover::before{opacity:.9}.card:hover::after{opacity:1}
.card:focus-visible{outline:2px solid var(--c);outline-offset:3px}
.card .head{display:flex;align-items:center;gap:14px}
.card .ic{width:58px;height:58px;border-radius:16px;flex:none;box-shadow:0 8px 26px color-mix(in srgb,var(--c) 40%,transparent)}
.card .nm{display:flex;flex-direction:column;gap:3px;min-width:0}
.card .nm b{font-size:19px;letter-spacing:-.01em}
.card .nm small{font-size:13px;color:var(--faint);line-height:1.35}
.card .tag{margin-left:auto;align-self:flex-start;font-size:11.5px;font-weight:700;letter-spacing:.02em;color:var(--c);padding:4px 9px;border-radius:99px;
  border:1px solid color-mix(in srgb,var(--c) 38%,transparent);background:color-mix(in srgb,var(--c) 10%,transparent);white-space:nowrap}
.card h3{font-size:21px;line-height:1.22;letter-spacing:-.02em}
.card p{margin:0;color:var(--muted);font-size:14.5px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.card .go{margin-top:auto;padding-top:6px;display:flex;align-items:center;gap:8px;font-size:14px;font-weight:700;color:var(--c)}
.card .go svg{transition:transform .25s}
.card:hover .go svg{transform:translateX(4px)}
.card.feat{grid-column:span 2;flex-direction:row;align-items:center;gap:30px;padding:30px;
  background:linear-gradient(135deg,color-mix(in srgb,var(--c) 18%,transparent),rgba(255,255,255,.02) 60%)}
.card.feat .body{display:flex;flex-direction:column;gap:14px;min-width:0}
.card.feat h3{font-size:clamp(24px,2.6vw,32px)}
.card.feat p{-webkit-line-clamp:4;font-size:15.5px}
.card.feat .big{width:132px;height:132px;border-radius:30px;flex:none;box-shadow:0 20px 60px color-mix(in srgb,var(--c) 55%,transparent)}
.card[hidden]{display:none}
.card.more{justify-content:center;border-style:dashed;background:linear-gradient(135deg,rgba(139,92,246,.14),rgba(56,189,248,.08))}
.hub-foot{border-top:1px solid var(--line);padding:30px 0 40px;color:var(--faint);font-size:14px}
.hub-foot .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.hub-foot a{color:var(--muted);text-decoration:none}.hub-foot a:hover{color:var(--text)}
@media (max-width:980px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){
  .grid{grid-template-columns:minmax(0,1fr)}.card.feat{grid-column:auto;flex-direction:column;align-items:flex-start;padding:24px}
  .card.feat .big{width:84px;height:84px;border-radius:22px}.hub-hero{padding:56px 0 24px}
  .orbit a{width:52px;height:52px;border-radius:15px}.orbit img{width:36px;height:36px}
  .filters{margin:34px 0 20px}.seg{display:grid;grid-template-columns:auto 1fr 1fr;width:100%}
  .seg button{white-space:normal;text-align:center;line-height:1.25;padding:9px 8px;font-size:13.5px}.seg button span{margin-left:4px}
  .top .btn-sm{display:none}
}
@media (prefers-reduced-motion:reduce){.bg i,.orbit a{animation:none}.card,.card .go svg{transition:none}}
"""

ARROW = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

HUB_SCRIPT = """
(function(){
  var cards=[].slice.call(document.querySelectorAll('.card'));
  var btns=[].slice.call(document.querySelectorAll('.seg button'));
  btns.forEach(function(b){b.addEventListener('click',function(){
    btns.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
    var k=b.dataset.k;cards.forEach(function(c){c.hidden=!(k==='all'||c.dataset.k===k)});
  })});
  cards.forEach(function(c){c.addEventListener('pointermove',function(ev){
    var r=c.getBoundingClientRect();c.style.setProperty('--mx',(ev.clientX-r.left)+'px');c.style.setProperty('--my',(ev.clientY-r.top)+'px');
  })});
})();
"""


def hub_url(lang: str) -> str:
    return "https://apps.kingpindev.com/" + ("tr/" if lang == "tr" else "")


def hub_page(lang: str) -> str:
    h = HUB[lang]
    other = h["other"]
    wins = [(s, a) for s, a in APPS.items() if a.get("os") != "Discord"]
    bots = [(s, a) for s, a in APPS.items() if a.get("os") == "Discord"]
    store_count = sum(1 for _, a in APPS.items() if a.get("store")) + 1   # + Notchify
    total = len(APPS) + 1

    def card(slug, app, kind_key):
        c = app[lang]
        return (f'<a class="card" data-k="{kind_key}" href="{url(slug, lang)}" style="--c:{app["accent"]}">'
                f'<div class="head"><img class="ic" src="{app["icon"]}" alt="" width="58" height="58" loading="lazy">'
                f'<div class="nm"><b>{e(app["name"])}</b><small>{e(c["eyebrow"])}</small></div></div>'
                f'<h3>{e(c["h1"])}</h3><p>{e(c["desc"])}</p><span class="go">{h["view"]} {ARROW}</span></a>')

    feat = (f'<a class="card feat" data-k="win" href="https://notchify.app/" style="--c:#c05cff">'
            f'<img class="big" src="/img/notchify.png" alt="" width="132" height="132">'
            f'<div class="body"><div class="head"><div class="nm"><b>Notchify</b><small>{h["win"]}</small></div><span class="tag">{h["flag"]}</span></div>'
            f'<h3>{e(h["n_h1"])}</h3><p>{e(h["n_desc"])}</p><span class="go">{e(h["n_cta"])} {ARROW}</span></div></a>')
    more = (f'<a class="card more" data-k="more" href="https://kingpindev.com/" style="--c:#8b5cf6">'
            f'<h3>{e(h["m_t"])}</h3><p>{e(h["m_d"])}</p><span class="go">{e(h["m_cta"])} {ARROW}</span></a>')
    cards = feat + "".join(card(s, a, "win") for s, a in wins) + "".join(card(s, a, "bot") for s, a in bots) + more
    orbit_apps = [("https://notchify.app/", "/img/notchify.png", "#c05cff", "Notchify")] + [(url(s, lang), a["icon"], a["accent"], a["name"]) for s, a in APPS.items()]
    orbit = "".join(f'<a href="{u}" style="--c:{col};--i:{i}" title="{e(n)}" aria-label="{e(n)}"><img src="{ic}" alt="" width="44" height="44"></a>'
                    for i, (u, ic, col, n) in enumerate(orbit_apps))
    seg = (f'<button type="button" data-k="all" aria-pressed="true">{h["all"]}<span>{total}</span></button>'
           f'<button type="button" data-k="win" aria-pressed="false">{h["wins"]}<span>{len(wins) + 1}</span></button>'
           f'<button type="button" data-k="bot" aria-pressed="false">{h["bots"]}<span>{len(bots)}</span></button>')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": h["title"], "description": h["desc"], "url": hub_url(lang), "inLanguage": lang,
          "publisher": {"@type": "Organization", "name": "Kingpindev", "url": "https://kingpindev.com/"}}
    return f"""<!doctype html>
<html lang="{lang}" translate="no">
<head>
<meta charset="utf-8">
<meta name="google" content="notranslate">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(h["title"])}</title>
<meta name="description" content="{e(h["desc"])}">
<link rel="canonical" href="{hub_url(lang)}">
<link rel="alternate" hreflang="en" href="{hub_url('en')}">
<link rel="alternate" hreflang="tr" href="{hub_url('tr')}">
<link rel="alternate" hreflang="x-default" href="{hub_url('en')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kingpindev">
<meta property="og:url" content="{hub_url(lang)}">
<meta property="og:title" content="{e(h["title"])}">
<meta property="og:description" content="{e(h["desc"])}">
<meta property="og:image" content="https://kingpindev.com/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#05070d">
<link rel="icon" type="image/png" href="/img/websitesfavicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/app-sites/site.css">
<script src="/app-sites/site.js" defer></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>:root{{--accent:#8b5cf6;--accent2:#38bdf8}}{HUB_STYLE}</style>
</head>
<body data-lang="{lang}" data-other="{hub_url(other)}">
<div class="bg" aria-hidden="true"><i></i><i></i><i></i></div>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="https://kingpindev.com/"><span>Kingpindev</span></a>
    <a class="lang" href="{hub_url(other)}" hreflang="{other}" lang="{other}" data-lang-switch="{other}">{h["lang_name"]}</a>
    <a class="btn btn-sm" href="https://kingpindev.com/"><span>{h["home"]}</span></a>
  </div>
</header>
<main>
  <section class="hub-hero">
    <div class="wrap">
      <span class="pill"><i></i>{e(h["eyebrow"])}</span>
      <h1>{e(h["h1a"])} <span>{e(h["h1b"])}</span></h1>
      <p class="lead">{e(h["lead"])}</p>
      <nav class="orbit" aria-label="{e(h["eyebrow"])}">{orbit}</nav>
      <ul class="stats"><li><b>{total}</b>{h["s_apps"]}</li><li><b>{len(APPS)}</b>{h["s_demo"]}</li><li><b>{store_count}</b>{h["s_store"]}</li></ul>
    </div>
  </section>
  <section>
    <div class="wrap">
      <div class="filters"><div class="seg" role="group" aria-label="{e(h["filter"])}">{seg}</div></div>
      <div class="grid">{cards}</div>
    </div>
  </section>
</main>
<footer class="hub-foot">
  <div class="wrap"><span>{e(h["made"])}</span><span><a href="https://kingpindev.com/">kingpindev.com</a> · <a href="https://notchify.app/">notchify.app</a></span></div>
</footer>
<script>{HUB_SCRIPT}</script>
</body>
</html>
"""


def build_hub() -> None:
    nl = chr(10)
    d = OUT / "apps"
    (d / "tr").mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(hub_page("en"), encoding="utf-8", newline=nl)
    (d / "tr" / "index.html").write_text(hub_page("tr"), encoding="utf-8", newline=nl)
    (d / "robots.txt").write_text(nl.join(["User-agent: *", "Allow: /", "Disallow: /concept/", "Disallow: /tr/concept/", "", "Sitemap: https://apps.kingpindev.com/sitemap.xml", ""]), encoding="utf-8", newline=nl)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for lang in ("en", "tr"):
        sm.append(f"  <url><loc>{hub_url(lang)}</loc><lastmod>{LASTMOD}</lastmod>"
                  f'<xhtml:link rel="alternate" hreflang="en" href="{hub_url("en")}"/>'
                  f'<xhtml:link rel="alternate" hreflang="tr" href="{hub_url("tr")}"/></url>')
    sm.append("</urlset>")
    (d / "sitemap.xml").write_text(nl.join(sm) + nl, encoding="utf-8", newline=nl)
    print("built apps hub")
    _hub.build_concept()


def main() -> None:
    _ap.build_skin_css()
    for slug, app in APPS.items():
        d = OUT / slug
        (d / "tr").mkdir(parents=True, exist_ok=True)
        if slug in _ap.SLUGS:
            _ap.build_home_pages(slug, app)
        else:
            (d / "index.html").write_text(page(slug, app, "en"), encoding="utf-8", newline="\n")
            (d / "tr" / "index.html").write_text(page(slug, app, "tr"), encoding="utf-8", newline="\n")
        (d / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: https://{slug}.kingpindev.com/sitemap.xml\n", encoding="utf-8", newline="\n")
        sm = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
        for lang in ("en", "tr"):
            sm.append(f"  <url><loc>{url(slug, lang)}</loc><lastmod>{LASTMOD}</lastmod>"
                      f'<xhtml:link rel="alternate" hreflang="en" href="{url(slug, "en")}"/>'
                      f'<xhtml:link rel="alternate" hreflang="tr" href="{url(slug, "tr")}"/></url>')
        if slug in _ap.SLUGS:
            _ap.build_sub_pages(slug, app)
            for kind in _ap.KINDS:
                for lang in ("en", "tr"):
                    sm.append(f"  <url><loc>{_ap.sub_url(slug, lang, kind)}</loc><lastmod>{_ap.LASTMOD}</lastmod>"
                              f'<xhtml:link rel="alternate" hreflang="en" href="{_ap.sub_url(slug, "en", kind)}"/>'
                              f'<xhtml:link rel="alternate" hreflang="tr" href="{_ap.sub_url(slug, "tr", kind)}"/></url>')
        sm.append("</urlset>")
        (d / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8", newline="\n")
        print("built", slug)
    build_hub()


if __name__ == "__main__":
    main()
