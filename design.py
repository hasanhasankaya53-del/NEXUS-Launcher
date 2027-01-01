"""NEXUS Minimal Cyber UI (stage 2). Called at the end of apply.py."""
import re, struct, sys, zlib

def sub(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        sys.exit(f"anchor not found: {path}: {old!r}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def wallpaper(path, w=1280, h=720):
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            glow = max(0.0, 1 - (((x - w / 2) / (w * 0.32)) ** 2 + ((y - h * 0.55) / (h * 0.55)) ** 2)) ** 2
            line = 9 if x % 64 == 0 or y % 64 == 0 else 0
            rows += bytes((8 + int(6 * glow), 11 + int(34 * glow) + line, 16 + int(12 * glow) + line))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))

LOGO = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M54,24L80,39V69L54,84L28,69V39Z" android:strokeColor="#FF00E5FF"
        android:strokeWidth="3" android:strokeLineJoin="round" />
    <path android:pathData="M40,68V40H47L61,58V40H68V68H61L47,50V68Z" android:fillColor="#FF39FF14" />
</vector>
'''

SKIN = '''<View
        android:id="@+id/nexus_stage"
        android:layout_width="0dp"
        android:layout_height="0dp"
        android:background="@drawable/bg_nexus_skin_panel"
        app:layout_constraintBottom_toBottomOf="@id/skin_viewer"
        app:layout_constraintEnd_toEndOf="@id/skin_viewer"
        app:layout_constraintStart_toStartOf="@id/skin_viewer"
        app:layout_constraintTop_toTopOf="@id/skin_viewer" />

    <TextView
        android:id="@+id/nexus_wordmark"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:fontFamily="sans-serif-condensed"
        android:letterSpacing="0.5"
        android:text="NEXUS"
        android:textColor="@color/nexus_green"
        android:textSize="24sp"
        android:textStyle="bold"
        app:layout_constraintEnd_toEndOf="@id/skin_viewer"
        app:layout_constraintStart_toStartOf="@id/skin_viewer"
        app:layout_constraintTop_toTopOf="parent" />

    <com.mio.skin.SkinViewer
        android:id="@+id/skin_viewer"
        android:layout_width="0dp"
        android:layout_height="0dp"
        app:layout_constraintBottom_toBottomOf="parent"
        app:layout_constraintEnd_toEndOf="parent"
        app:layout_constraintHeight_percent="0.82"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintTop_toTopOf="parent"
        app:layout_constraintVertical_bias="0.75"
        app:layout_constraintWidth_percent="0.5" />'''

LOADER = '''<TextView
                android:id="@+id/loader_button"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_marginHorizontal="8dp"
                android:layout_marginBottom="8dp"
                android:background="@drawable/bg_nexus_card"
                android:clickable="true"
                android:focusable="true"
                android:gravity="center"
                android:padding="8dp"
                android:text="@string/nexus_loader"
                android:textColor="@color/nexus_cyan"
                android:textSize="12sp"
                app:layout_constraintBottom_toTopOf="@id/start"
                app:layout_constraintEnd_toEndOf="parent"
                app:layout_constraintStart_toStartOf="parent" />

            '''

def apply(root):
    res = root / "src/main/res"
    java = root / "src/main/java/com/tungsten/fcl"

    gradle = root / "build.gradle.kts"
    sub(gradle, "versionCode = 1\n", "versionCode = 2\n")
    sub(gradle, 'versionName = "1.0.0"', 'versionName = "1.1.0"')

    # wallpaper: the FCL artwork is what made the app look unchanged
    for name in ("background_light", "background_dark"):
        (res / f"drawable/{name}.jpg").unlink()
        wallpaper(res / f"drawable/{name}.png")

    # launcher icon and splash logo
    (res / "drawable/ic_nexus_logo.xml").write_text(LOGO, encoding="utf-8")
    icons = list(res.glob("mipmap-anydpi*/ic_launcher*.xml"))
    if not icons:
        sys.exit("adaptive icon not found")
    for icon in icons:
        text = icon.read_text(encoding="utf-8").replace("@mipmap/ic_launcher_foreground", "@drawable/ic_nexus_logo")
        icon.write_text(text, encoding="utf-8")
    sub(res / "values/themes.xml", "@mipmap/ic_launcher_foreground", "@drawable/ic_nexus_logo")

    # main page: centred 3D skin viewer (drag to rotate); TextureView cannot take a background
    ui = res / "layout/ui_main.xml"
    text = ui.read_text(encoding="utf-8")
    text, n = re.subn(r"<com\.mio\.skin\.SkinViewer\b.*?/>", lambda _: SKIN, text, flags=re.S)
    if n != 1:
        sys.exit("skin viewer not found")
    ui.write_text(text.replace('android:background="@color/nexus_background">', ">"), encoding="utf-8")

    # right panel: version card, mod loader button, large play button
    main = res / "layout/activity_main.xml"
    text = main.read_text(encoding="utf-8")
    card = text.index('android:id="@+id/version_card"')
    head, tail = text[:card], text[card:]
    tail = tail.replace('app:layout_constraintBottom_toTopOf="@id/start"', 'app:layout_constraintBottom_toTopOf="@id/loader_button"', 1)
    start = tail.index('android:id="@+id/start"')
    tag = tail.rindex("<androidx.constraintlayout.widget.ConstraintLayout", 0, start)
    play = tail[tag:].replace('android:paddingVertical="10dp"', 'android:paddingVertical="18dp"', 1)
    play = play.replace('android:textSize="16sp"', 'android:textSize="22sp"', 1)
    play = play.replace('android:text="@string/launch"', 'android:text="@string/nexus_play"', 1)
    main.write_text(head + tail[:tag] + LOADER + play, encoding="utf-8")

    activity = java / "activity/MainActivity.kt"
    sub(activity, "start.setOnClickListener(this@MainActivity)\n",
        "start.setOnClickListener(this@MainActivity)\n                loaderButton.setOnClickListener { download.performClick() }\n")
    # upstream FCL announcements do not belong in NEXUS
    sub(java / "ui/main/MainUI.java", "        checkAnnouncement();\n", "")

    for folder, play_text, loader_text in (("values", "PLAY", "Version / Mod Loader"), ("values-tr", "OYNA", "Sürüm / Mod Yükleyici")):
        sub(res / folder / "strings.xml", "</resources>",
            f'    <string name="nexus_play">{play_text}</string>\n    <string name="nexus_loader">{loader_text}</string>\n</resources>')
    for strings in res.glob("values*/strings.xml"):
        text = strings.read_text(encoding="utf-8")
        text = re.sub(r'(<string name="splash_(?:title|permission_msg)"[^>]*>)(.*?)(</string>)',
                      lambda m: m[1] + m[2].replace("Fold Craft Launcher", "NEXUS") + m[3], text)
        strings.write_text(text, encoding="utf-8")
    print("NEXUS design applied")
