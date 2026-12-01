"""Content for the VICE Sonar side pages and home extras (English and Turkish).

Facts: the project's README and handoff notes (versions, features) and the live VICE Sonar page.
VICE Sonar is an independent app and is not affiliated with SteelSeries. Competitor notes stick to what the vendors state themselves.
"""

CONTACT = "admin@kingpindev.com"

EN = {
    "faq": [
        ("Getting started", [
            ("What is VICE Sonar?", "VICE Sonar is a small always-on-top widget for Windows that controls SteelSeries Sonar for you: channel volumes, mutes, ChatMix, EQ profiles and GameSense RGB, without opening the main SteelSeries GG window."),
            ("What do I need?", "Windows 10 or 11, and SteelSeries GG installed and running with the Sonar app active. VICE Sonar talks to Sonar, so it needs it."),
            ("Is it made by SteelSeries?", "No. VICE Sonar is an independent app by Kingpindev and is not affiliated with or endorsed by SteelSeries."),
            ("Where do I get it?", "From the Microsoft Store."),
            ("Which languages does it speak?", "Türkçe, English, Français, Русский, Deutsch, Español and العربية, with instant switching."),
        ]),
        ("Audio and ChatMix", [
            ("Which channels can I control?", "Master, Game, Chat, Media, Aux and Mic, each with a volume slider and a mute toggle. Channels collapse and expand to keep the widget small."),
            ("Can I switch output devices?", "Yes. Each channel has an output picker, so you can move Game, Chat, Media or Aux to another device on the fly."),
            ("How does ChatMix work?", "A single slider balances Game against Chat and stays in sync with Sonar's own ChatMix, including the hardware wheel on supported SteelSeries headsets."),
            ("Do the volume hotkeys work in games?", "Yes. You can assign a key combination per channel with the mouse wheel or arrow keys, choose the step (2, 5, 10 or 15 per cent) and assign a shortcut that opens the widget."),
        ]),
        ("EQ and lighting", [
            ("How do EQ profiles work?", "VICE Sonar lists the EQ presets you already saved in Sonar for each device, with separate pickers for Game, Chat, Mic, Media and Aux. Pick one and it is applied. A Reload button refreshes the list."),
            ("How does RGB work?", "R, G and B sliders with a live preview, one-click presets (Orange, Red, Blue, Green, White, Off) and a Hue picker. Colours are sent to your devices through GameSense."),
        ]),
        ("The widget", [
            ("What is bubble mode?", "The widget shrinks to a small floating always-on-top circle. Click it to open the full panel again."),
            ("Can I change how it looks?", "Yes. There are 7 themes (Sunlight, Moonlight, Orbit, Aqua, Eris, Cyber and Spider Lily), a horizontal layout, and a transparency slider from 40 to 100 per cent."),
            ("Does it clutter my taskbar?", "No. It has no taskbar entry. It lives in the system tray, and it remembers where you placed it."),
            ("Does it start with Windows?", "It can. Start with Windows is an option in Settings."),
            ("Does it show my headset battery?", "Yes, on supported wireless headsets, over the USB dongle or Bluetooth."),
            ("Can I open the GG window from VICE Sonar?", "Yes. The tray popup has an Open SteelSeries GG button."),
        ]),
        ("Privacy and support", [
            ("Does VICE Sonar collect my data?", "No. There is no account, analytics or advertising. The widget talks to the Sonar service on your own PC and keeps its settings on your device. See the privacy page."),
            ("How do I get help or report a problem?", "Write to admin@kingpindev.com with your Windows version, your VICE Sonar version (Settings, About) and your SteelSeries GG version."),
        ]),
    ],
    "changelog": [
        ("3.7.4", "2026", "Your language, a GG shortcut and a smaller download", [
            "The app now starts in your Windows display language on first launch. You can still change it in Settings.",
            "New \"Open SteelSeries GG\" button in the tray popup.",
            "Smaller download size.",
            "After several weeks of regular use, the app asks once whether you would like to rate it in the Store.",
        ]),
        ("3.7.2", "2026", "Startup fix", [
            "Fixed an issue where the app could launch twice at Windows startup after updating from an older version.",
        ]),
        ("3.4.5", "2026", "ChatMix wheel fix", [
            "Fixed the hardware ChatMix wheel so the widget follows it correctly.",
        ]),
        ("3.4.4", "2026", "Start with Windows fix", [
            "Fixed the Start with Windows option so it works from the shortcut the installer creates.",
        ]),
        ("3.4.3", "2026", "App execution alias", [
            "Added an app execution alias so VICE Sonar can be started from a terminal or the Run box.",
        ]),
        ("3.4.2", "2026", "Microsoft Store release", [
            "Audio channels, ChatMix, EQ profiles, GameSense RGB, bubble mode, system tray, 7 themes and 7 languages.",
        ]),
    ],
    "press": {
        "oneliner": "VICE Sonar is a small always-on-top Windows widget that controls SteelSeries Sonar: volume, ChatMix, EQ and RGB.",
        "short": "VICE Sonar puts your SteelSeries Sonar controls in a compact widget: every channel's volume and mute, ChatMix, per-device EQ profiles and GameSense RGB, plus a bubble mode and 7 themes. It is an independent app and is not affiliated with SteelSeries.",
        "long": "VICE Sonar is a sleek, always-on-top desktop widget for Windows 10 and 11 that controls SteelSeries GG Sonar without opening the main app. It offers volume sliders and mute toggles for Master, Game, Chat, Media, Aux and Mic, a ChatMix balance that follows the hardware wheel, per-channel output device switching, your saved Sonar EQ presets for every device, and GameSense RGB lighting with presets. The window is borderless and draggable, can shrink to a floating bubble, hides from the taskbar, lives in the tray and remembers where you put it. Seven themes, a horizontal layout, adjustable transparency, volume hotkeys and 7 interface languages (Türkçe, English, Français, Русский, Deutsch, Español, العربية) make it fit any setup. It is available on the Microsoft Store. VICE Sonar is an independent app and is not affiliated with or endorsed by SteelSeries.",
        "facts": [
            ("Name", "VICE Sonar"),
            ("Developer", "Kingpindev (Burak Pekel)"),
            ("Platform", "Windows 10 and Windows 11"),
            ("Requires", "SteelSeries GG with Sonar installed and running"),
            ("Category", "Utilities, audio"),
            ("Languages", "Türkçe, English, Français, Русский, Deutsch, Español, العربية"),
            ("Availability", "Microsoft Store"),
            ("Website", "vicesonar.kingpindev.com"),
            ("Press contact", CONTACT),
        ],
        "shots": [("panels_main", "Audio, EQ and RGB panels"), ("panels_full", "Output switching and all EQ profiles"), ("themes_grid", "Seven built-in themes"), ("themes_dark", "Dark themes"), ("panels_horizontal", "Horizontal layout and settings")],
        "notes": ["VICE Sonar is independent and not affiliated with SteelSeries. Please do not describe it as an official SteelSeries product.", "Screenshots show example settings. Please do not alter the logo.", "When you write about VICE Sonar, please link to its Microsoft Store page or to vicesonar.kingpindev.com."],
    },
    "privacy": [
        ("Summary", ["VICE Sonar does not collect, sell or share your personal data.", "VICE Sonar does not use analytics, telemetry, advertising or tracking.", "VICE Sonar does not require an account.", "Everything it needs stays on your device."]),
        ("What VICE Sonar does on your PC", ["To control Sonar, VICE Sonar talks to the SteelSeries GG and Sonar services that run on your own computer. It reads and changes the channel volumes, mutes, ChatMix, output devices, EQ presets and lighting colours that you control through the widget.",
                                             "To react to your volume hotkeys it watches the mouse wheel and the keys you assigned. It does not record what you type."]),
        ("What it stores on your device", ["Your settings (theme, language, layout, transparency, position, visible channels and hotkeys) are stored on your PC. Uninstalling VICE Sonar removes the app; you can also delete its settings folder."]),
        ("Network use", ["VICE Sonar does not send data to our servers. If you obtained it from the Microsoft Store, purchases, licensing, ratings and updates are handled by Microsoft through the services built into Windows.", "VICE Sonar contains links (for example to our website or to send an email). Opening a link uses your default browser or email app, and the site you visit has its own privacy policy."]),
        ("Independence", ["VICE Sonar is not affiliated with or endorsed by SteelSeries. SteelSeries, GG and Sonar are trademarks of their owners."]),
        ("Children", ["VICE Sonar does not knowingly collect information from anyone, including children under 13."]),
        ("Changes to this policy", ["If this policy changes, we will update this page and the date above."]),
    ],
    "compare": {
        "h1": "SteelSeries Sonar alternatives and add-ons",
        "lead": "Sonar already has its own window and shortcuts, and there are Stream Deck plugins too. Here is how the ways of controlling it compare, and when each is the better pick.",
        "title": "SteelSeries Sonar alternatives and add-ons: widget, shortcuts, Stream Deck",
        "desc": "Ways to control SteelSeries GG Sonar on Windows compared: the GG window, Sonar shortcuts, Stream Deck plugins and the VICE Sonar widget, with where each is the better pick.",
        "intro": "VICE Sonar works on top of SteelSeries GG Sonar and does not replace it, so these are different ways to reach the same controls. We checked each option's own public page, and we say where another one is the better pick.",
        "items": [
            ("SteelSeries GG: the Sonar window", "Built into SteelSeries GG",
             "Everything in one place: channels, the device manager, EQ and the full set of settings.",
             "VICE Sonar is a small always-available layer on top: channel volume and mute, output routing, ChatMix, EQ profile switching and RGB from a floating bubble or a popup above the tray, so you do not have to open GG.",
             "Stay in the GG window for setting Sonar up and for rarely used settings. Use VICE Sonar for the controls you change every day."),
            ("Sonar shortcuts", "Built into SteelSeries GG",
             "SteelSeries describes shortcuts for changing volume and switching devices on a channel, so you can adjust Sonar without leaving a full-screen game.",
             "VICE Sonar also has volume hotkeys (hold a key and use the scroll wheel or arrow keys) and adds a panel you can see, with ChatMix, EQ profiles and RGB, plus a bubble you can keep on screen.",
             "Pick the built-in shortcuts if keys are all you want and nothing extra on screen. Pick VICE Sonar if you want to see levels and reach ChatMix, EQ and RGB with the mouse."),
            ("Stream Deck plugins", "Free third-party plugins on the Elgato Marketplace",
             "Physical buttons and dials. SteelSeries GG Sonar Controls (by HarleyCodes) lists volume for every Sonar channel and ChatMix on Stream Deck + dials; Steelseries Sonar Controls (by Stellar) lists per-channel volume and mute, output device switching and microphone input switching. Both need the Stream Deck software and Sonar running, and both mention that Sonar's own window may not update to match.",
             "VICE Sonar needs no extra hardware. It is a software widget, with EQ profile switching and RGB in the same panel.",
             "Pick a Stream Deck plugin if you already own a Stream Deck and want real buttons or dials."),
        ],
        "sources": [("SteelSeries: Sonar shortcuts", "https://support.steelseries.com/hc/en-us/articles/32498078987405-Sonar-Shortcuts"), ("Elgato Marketplace: SteelSeries GG Sonar Controls", "https://marketplace.elgato.com/product/steelseries-gg-sonar-controls-bc719967-e2bc-4a28-8fec-dc7d90dc8418"), ("Elgato Marketplace: Steelseries Sonar Controls", "https://marketplace.elgato.com/product/steelseries-sonar-controls-fd59ad4b-0760-4558-ae35-21c186310f76")],
        "foot": "Checked on 1 December 2026 from each option's public page. Things change; if something here is out of date, tell us at admin@kingpindev.com and we will fix it. VICE Sonar is independent and not affiliated with SteelSeries.",
    },

}

TR = {
    "faq": [
        ("Başlarken", [
            ("VICE Sonar nedir?", "VICE Sonar, Windows için küçük ve her zaman üstte duran bir widget'tır. SteelSeries Sonar'ı sizin yerinize yönetir: kanal sesleri, sessize alma, ChatMix, EQ profilleri ve GameSense RGB; ana SteelSeries GG penceresini açmadan."),
            ("Neye ihtiyacım var?", "Windows 10 ya da 11 ve kurulu, çalışan, Sonar uygulaması etkin SteelSeries GG. VICE Sonar Sonar ile konuşur, o yüzden onu ister."),
            ("SteelSeries mı yaptı?", "Hayır. VICE Sonar, Kingpindev'in bağımsız bir uygulamasıdır; SteelSeries ile bağlantılı değildir ve onun tarafından onaylanmamıştır."),
            ("Nereden edinirim?", "Microsoft Store'dan."),
            ("Hangi dillerde?", "Türkçe, English, Français, Русский, Deutsch, Español ve العربية; anında geçişle."),
        ]),
        ("Ses ve ChatMix", [
            ("Hangi kanalları yönetebilirim?", "Ana (Master), Oyun, Sohbet, Medya, Aux ve Mikrofon; her birinde ses kaydırıcısı ve sessize alma düğmesi var. Kanallar widget'ı küçük tutmak için daralıp genişler."),
            ("Çıkış cihazlarını değiştirebilir miyim?", "Evet. Her kanalın bir çıkış seçicisi vardır; Oyun, Sohbet, Medya ya da Aux'u anında başka bir cihaza taşıyabilirsiniz."),
            ("ChatMix nasıl çalışır?", "Tek bir kaydırıcı Oyun ile Sohbet'i dengeler ve Sonar'ın kendi ChatMix'iyle, desteklenen SteelSeries kulaklıklardaki donanım tekerleği dâhil, senkron kalır."),
            ("Ses kısayolları oyunlarda çalışır mı?", "Evet. Her kanal için fare tekerleği ya da ok tuşlarıyla bir tuş kombinasyonu atayabilir, adımı (yüzde 2, 5, 10 ya da 15) seçebilir ve widget'ı açan bir kısayol atayabilirsiniz."),
        ]),
        ("EQ ve aydınlatma", [
            ("EQ profilleri nasıl çalışır?", "VICE Sonar, Sonar'da her cihaz için kaydettiğiniz EQ ön ayarlarını listeler; Oyun, Sohbet, Mikrofon, Medya ve Aux için ayrı seçicileri vardır. Birini seçin, uygulanır. Yeniden yükle düğmesi listeyi tazeler."),
            ("RGB nasıl çalışır?", "Canlı önizlemeli R, G ve B kaydırıcıları, tek tıkla ön ayarlar (Turuncu, Kırmızı, Mavi, Yeşil, Beyaz, Kapalı) ve bir ton seçici. Renkler GameSense üzerinden cihazlarınıza gönderilir."),
        ]),
        ("Widget", [
            ("Balon modu nedir?", "Widget, küçük, her zaman üstte duran yüzen bir daireye dönüşür. Tam paneli yeniden açmak için tıklayın."),
            ("Görünümünü değiştirebilir miyim?", "Evet. 7 tema (Sunlight, Moonlight, Orbit, Aqua, Eris, Cyber ve Spider Lily), yatay düzen ve yüzde 40'tan 100'e şeffaflık kaydırıcısı var."),
            ("Görev çubuğumu kalabalıklaştırır mı?", "Hayır. Görev çubuğunda girişi yoktur. Sistem tepsisinde durur ve nereye koyduğunuzu hatırlar."),
            ("Windows ile birlikte açılır mı?", "İsterseniz. Windows ile başlatma Ayarlar'da bir seçenektir."),
            ("Kulaklık pil seviyesini gösterir mi?", "Evet, desteklenen kablosuz kulaklıklarda USB alıcı ya da Bluetooth üzerinden."),
            ("VICE Sonar'dan GG penceresini açabilir miyim?", "Evet. Tepsi penceresinde SteelSeries GG'yi Aç düğmesi var."),
        ]),
        ("Gizlilik ve destek", [
            ("VICE Sonar verilerimi topluyor mu?", "Hayır. Hesap, analiz ya da reklam yoktur. Widget kendi bilgisayarınızdaki Sonar hizmetiyle konuşur ve ayarlarını cihazınızda tutar. Gizlilik sayfasına bakın."),
            ("Yardımı nasıl alırım, sorunu nasıl bildiririm?", "admin@kingpindev.com adresine Windows sürümünüzle, VICE Sonar sürümünüzle (Ayarlar, Hakkında) ve SteelSeries GG sürümünüzle yazın."),
        ]),
    ],
    "changelog": [
        ("3.7.4", "2026", "Dilinizde açılış, GG kısayolu ve daha küçük indirme", [
            "Uygulama ilk açılışta Windows arayüz dilinde başlıyor. Dilini Ayarlar'dan yine değiştirebilirsiniz.",
            "Tepsi açılır penceresine \"SteelSeries GG'yi Aç\" düğmesi eklendi.",
            "İndirme boyutu küçüldü.",
            "Birkaç hafta düzenli kullandıktan sonra uygulama, Store'da puan vermek isteyip istemediğinizi bir kez soruyor.",
        ]),
        ("3.7.2", "2026", "Başlangıç düzeltmesi", ["Eski bir sürümden güncelledikten sonra uygulamanın Windows başlangıcında iki kez açılabilmesi sorunu düzeltildi."]),
        ("3.4.5", "2026", "ChatMix tekerleği düzeltmesi", ["Donanım ChatMix tekerleğinin widget tarafından doğru izlenmesi düzeltildi."]),
        ("3.4.4", "2026", "Windows ile başlatma düzeltmesi", ["Windows ile başlatma seçeneği, yükleyicinin oluşturduğu kısayoldan çalışacak şekilde düzeltildi."]),
        ("3.4.3", "2026", "Uygulama yürütme takma adı", ["VICE Sonar'ın terminalden ya da Çalıştır kutusundan başlatılabilmesi için uygulama yürütme takma adı eklendi."]),
        ("3.4.2", "2026", "Microsoft Store sürümü", [
            "Ses kanalları, ChatMix, EQ profilleri, GameSense RGB, balon modu, sistem tepsisi, 7 tema ve 7 dil.",
        ]),
    ],
    "press": {
        "oneliner": "VICE Sonar, SteelSeries Sonar'ı yöneten küçük, her zaman üstte duran bir Windows widget'ıdır: ses, ChatMix, EQ ve RGB.",
        "short": "VICE Sonar, SteelSeries Sonar kontrollerinizi kompakt bir widget'a koyar: her kanalın sesi ve sessize alması, ChatMix, cihaz başına EQ profilleri ve GameSense RGB; ayrıca balon modu ve 7 tema. Bağımsız bir uygulamadır ve SteelSeries ile bağlantılı değildir.",
        "long": "VICE Sonar, Windows 10 ve 11 için, ana uygulamayı açmadan SteelSeries GG Sonar'ı yöneten şık ve her zaman üstte duran bir masaüstü widget'ıdır. Ana, Oyun, Sohbet, Medya, Aux ve Mikrofon için ses kaydırıcıları ve sessize alma düğmeleri, donanım tekerleğini izleyen bir ChatMix dengesi, kanal başına çıkış cihazı değiştirme, her cihaz için kayıtlı Sonar EQ ön ayarlarınız ve ön ayarlı GameSense RGB aydınlatma sunar. Pencere çerçevesiz ve sürüklenebilirdir, yüzen bir balona küçülebilir, görev çubuğundan saklanır, tepsiden çalışır ve koyduğunuz yeri hatırlar. Yedi tema, yatay düzen, ayarlanabilir şeffaflık, ses kısayolları ve 7 arayüz dili (Türkçe, English, Français, Русский, Deutsch, Español, العربية) her kuruluma uymasını sağlar. Microsoft Store'da bulunur. VICE Sonar bağımsız bir uygulamadır; SteelSeries ile bağlantılı değildir ve onun tarafından onaylanmamıştır.",
        "facts": [
            ("Ad", "VICE Sonar"),
            ("Geliştirici", "Kingpindev (Burak Pekel)"),
            ("Platform", "Windows 10 ve Windows 11"),
            ("Gereksinim", "Kurulu ve çalışan SteelSeries GG ve Sonar"),
            ("Kategori", "Yardımcı programlar, ses"),
            ("Diller", "Türkçe, English, Français, Русский, Deutsch, Español, العربية"),
            ("Edinme", "Microsoft Store"),
            ("Web sitesi", "vicesonar.kingpindev.com"),
            ("Basın iletişimi", CONTACT),
        ],
        "shots": [("panels_main", "Ses, EQ ve RGB panelleri"), ("panels_full", "Çıkış değiştirme ve tüm EQ profilleri"), ("themes_grid", "Yedi yerleşik tema"), ("themes_dark", "Koyu temalar"), ("panels_horizontal", "Yatay düzen ve ayarlar")],
        "notes": ["VICE Sonar bağımsızdır ve SteelSeries ile bağlantılı değildir. Lütfen resmî bir SteelSeries ürünü olarak tanıtmayın.", "Ekran görüntüleri örnek ayarları gösterir. Lütfen logoyu değiştirmeyin.", "VICE Sonar hakkında yazarken lütfen Microsoft Store sayfasına ya da vicesonar.kingpindev.com adresine bağlantı verin."],
    },
    "privacy": [
        ("Özet", ["VICE Sonar kişisel verilerinizi toplamaz, satmaz ve paylaşmaz.", "VICE Sonar analiz, telemetri, reklam ya da takip kullanmaz.", "VICE Sonar hesap gerektirmez.", "İhtiyaç duyduğu her şey cihazınızda kalır."]),
        ("VICE Sonar bilgisayarınızda ne yapar", ["Sonar'ı yönetmek için VICE Sonar, kendi bilgisayarınızda çalışan SteelSeries GG ve Sonar hizmetleriyle konuşur. Widget üzerinden yönettiğiniz kanal seslerini, sessize almaları, ChatMix'i, çıkış cihazlarını, EQ ön ayarlarını ve aydınlatma renklerini okur ve değiştirir.",
                                                 "Ses kısayollarınıza tepki vermek için fare tekerleğini ve atadığınız tuşları izler. Yazdıklarınızı kaydetmez."]),
        ("Cihazınızda ne saklar", ["Ayarlarınız (tema, dil, düzen, şeffaflık, konum, görünen kanallar ve kısayollar) bilgisayarınızda saklanır. VICE Sonar'ı kaldırmak uygulamayı siler; ayar klasörünü de silebilirsiniz."]),
        ("Ağ kullanımı", ["VICE Sonar sunucularımıza veri göndermez. Microsoft Store'dan edindiyseniz satın alma, lisans, derecelendirme ve güncellemeleri Microsoft, Windows'a yerleşik hizmetler üzerinden yürütür.", "VICE Sonar bağlantılar içerir (örneğin web sitemize ya da e-posta göndermeye). Bir bağlantıyı açmak varsayılan tarayıcınızı ya da e-posta uygulamanızı kullanır; gittiğiniz sitenin kendi gizlilik politikası geçerlidir."]),
        ("Bağımsızlık", ["VICE Sonar, SteelSeries ile bağlantılı değildir ve onun tarafından onaylanmamıştır. SteelSeries, GG ve Sonar sahiplerinin ticari markalarıdır."]),
        ("Çocuklar", ["VICE Sonar, 13 yaşın altındaki çocuklar dâhil hiç kimseden bilerek bilgi toplamaz."]),
        ("Bu politikadaki değişiklikler", ["Bu politika değişirse bu sayfayı ve yukarıdaki tarihi güncelleriz."]),
    ],
    "compare": {
        "h1": "SteelSeries Sonar alternatifleri ve eklentileri",
        "lead": "Sonar'ın kendi penceresi ve kısayolları var, ayrıca Stream Deck eklentileri de. Sonar'ı yönetmenin yollarının nasıl karşılaştığı ve her birinin ne zaman daha iyi bir seçim olduğu burada.",
        "title": "SteelSeries Sonar alternatifleri ve eklentileri: widget, kısayollar, Stream Deck",
        "desc": "SteelSeries GG Sonar'ı Windows'ta yönetmenin yolları: GG penceresi, Sonar kısayolları, Stream Deck eklentileri ve VICE Sonar widget'ı, hangisi ne zaman daha iyi.",
        "intro": "VICE Sonar, SteelSeries GG Sonar'ın üstünde çalışır ve onun yerini almaz; yani bunlar aynı kontrollere ulaşmanın farklı yollarıdır. Her seçeneğin kendi herkese açık sayfasına baktık ve başka bir seçeneğin daha iyi olduğu yerleri söylüyoruz.",
        "items": [
            ("SteelSeries GG: Sonar penceresi", "SteelSeries GG'ye yerleşik",
             "Her şey tek yerde: kanallar, cihaz yöneticisi, EQ ve ayarların tamamı.",
             "VICE Sonar üstte duran küçük, her an erişilebilir bir katman: kanal sesi ve sessize alma, çıkış yönlendirme, ChatMix, EQ profili değiştirme ve RGB; yüzen bir baloncuktan ya da tepsinin üstündeki pencereden, GG'yi açmadan.",
             "Sonar'ı kurmak ve nadiren kullanılan ayarlar için GG penceresinde kalın. Her gün değiştirdiğiniz kontroller için VICE Sonar'ı kullanın."),
            ("Sonar kısayolları", "SteelSeries GG'ye yerleşik",
             "SteelSeries, bir kanalın sesini değiştirmek ve cihaz değiştirmek için kısayollar anlatıyor; böylece tam ekran bir oyundan çıkmadan Sonar'ı ayarlayabilirsiniz.",
             "VICE Sonar'ın da ses kısayolları var (bir tuşu basılı tutup fare tekerleği ya da ok tuşları) ve üstüne ChatMix, EQ profilleri ve RGB içeren görünür bir panel ile ekranda tutabileceğiniz bir baloncuk ekler.",
             "Sadece tuşlar istiyorsanız ve ekranda fazladan bir şey istemiyorsanız yerleşik kısayolları seçin. Seviyeleri görmek ve ChatMix, EQ ve RGB'ye fareyle ulaşmak istiyorsanız VICE Sonar'ı seçin."),
            ("Stream Deck eklentileri", "Elgato Marketplace'te ücretsiz üçüncü taraf eklentiler",
             "Fiziksel tuşlar ve kadranlar. SteelSeries GG Sonar Controls (HarleyCodes) her Sonar kanalının sesini ve Stream Deck + kadranlarında ChatMix'i listeler; Steelseries Sonar Controls (Stellar) kanal başına ses ve sessize alma, çıkış cihazı değiştirme ve mikrofon girişi değiştirmeyi listeler. İkisi de Stream Deck yazılımı ve çalışan Sonar ister, ikisi de Sonar'ın kendi penceresinin buna göre güncellenmeyebileceğini belirtir.",
             "VICE Sonar ek donanım gerektirmez. Bir yazılım widget'ıdır ve aynı panelde EQ profili değiştirme ile RGB de vardır.",
             "Zaten bir Stream Deck'iniz varsa ve gerçek tuşlar ya da kadranlar istiyorsanız Stream Deck eklentisini seçin."),
        ],
        "sources": [("SteelSeries: Sonar kısayolları", "https://support.steelseries.com/hc/en-us/articles/32498078987405-Sonar-Shortcuts"), ("Elgato Marketplace: SteelSeries GG Sonar Controls", "https://marketplace.elgato.com/product/steelseries-gg-sonar-controls-bc719967-e2bc-4a28-8fec-dc7d90dc8418"), ("Elgato Marketplace: Steelseries Sonar Controls", "https://marketplace.elgato.com/product/steelseries-sonar-controls-fd59ad4b-0760-4558-ae35-21c186310f76")],
        "foot": "1 Aralık 2026'da her seçeneğin herkese açık sayfasından kontrol edildi. Şeyler değişir; burada güncel olmayan bir şey varsa admin@kingpindev.com adresine yazın, düzeltelim. VICE Sonar bağımsızdır ve SteelSeries ile bağlantılı değildir.",
    },

}

HOME = {
    "en": {
        "emph": "one click", "chip": ("Sonar", "A compact control widget for SteelSeries Sonar"),
        "stats": [(6, "", "audio channels to control"), (7, "", "built-in themes"), (7, "", "interface languages"), (0, "", "taskbar clutter")],
        "explorer_note": "Pick a feature and the live VICE Sonar widget shows it. It works like the real app: drag the sliders, open the menus.",
        "gallery_title": "See it in action", "gallery_note": "Screens from the app.",
        "compare_title": "Ways to control Sonar", "compare_sub": "The GG window, Sonar shortcuts, Stream Deck plugins and VICE Sonar, side by side.",
    },
    "tr": {
        "emph": "tık uzağınızda", "chip": ("Sonar", "SteelSeries Sonar için kompakt bir kontrol widget'ı"),
        "stats": [(6, "", "yönetilen ses kanalı"), (7, "", "yerleşik tema"), (7, "", "arayüz dili"), (0, "", "görev çubuğu kalabalığı")],
        "explorer_note": "Bir özellik seçin, canlı VICE Sonar widget'ı onu gösterir. Gerçek uygulama gibi çalışır: kaydırıcıları sürükleyin, menüleri açın.",
        "gallery_title": "Çalışırken görün", "gallery_note": "Uygulamadan ekranlar.",
        "compare_title": "Sonar'ı yönetmenin yolları", "compare_sub": "GG penceresi, Sonar kısayolları, Stream Deck eklentileri ve VICE Sonar yan yana.",
    },
}

# Feature explorer scenes, in the order of APPS["vicesonar"]["en"]["features"]. None = the demo has no view for that feature.
SCENES = [
    [[0, {"view": "flyout", "tab": "audio", "open": None}]],
    [[0, {"view": "flyout", "tab": "audio", "open": None}], [900, {"open": "game"}], [2800, {"route": {"game": 1}, "open": None}]],
    [[0, {"view": "flyout", "tab": "audio", "open": None}], [700, {"mix": 0.9}], [2000, {"mix": 0.12}], [3300, {"mix": 0.5}]],
    [[0, {"view": "flyout", "tab": "eq", "eqOpen": None}], [900, {"eqOpen": "game"}]],
    [[0, {"view": "flyout", "tab": "rgb"}]],
    None,
    [[0, {"view": "settings", "tab": "audio"}]],
    None,
    None,
    None,
]

# "How it works" scroll story: the feature-explorer scene shown for each of the three steps.
STORY = [0, 2, 3]

# VICE Sonar has no known alternative, so there is no comparison table.
MATRIX = None

DATA = {"en": EN, "tr": TR}
