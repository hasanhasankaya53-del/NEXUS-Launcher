#!/usr/bin/env python3
"""NEXUS Stage 1 + build fixes, applied to a clean FCL checkout. Fails if any anchor is missing."""
import re, sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "FCL"
RES = ROOT / "src/main/res"
SRC = ROOT / "src/main/java/com/tungsten/fcl"

def sub(path, old, new, count=1):
    text = path.read_text(encoding="utf-8")
    if text.count(old) < count:
        sys.exit(f"anchor not found: {path}: {old!r}")
    path.write_text(text.replace(old, new, count), encoding="utf-8")

def add_after(path, anchor, line, occurrence=None):
    """Insert line after the anchor line, using the anchor's indentation."""
    text = path.read_text(encoding="utf-8")
    m = re.search(r"^([ \t]*)" + re.escape(anchor) + r"\n", text, re.M)
    if not m:
        sys.exit(f"anchor not found: {path}: {anchor!r}")
    path.write_text(text[:m.end()] + m[1] + line + "\n" + text[m.end():], encoding="utf-8")

# build.gradle.kts
g = ROOT / "build.gradle.kts"
sub(g, 'applicationId = "com.tungsten.fcl"', 'applicationId = "app.nexus.launcher"')
sub(g, "versionCode = 1356", "versionCode = 1")
sub(g, 'versionName = "1.3.5.6"', 'versionName = "1.0.0"')
sub(g, '"com.tungsten.fcl.debug.provider"', '"app.nexus.launcher.debug.provider"')
head = 'getByName("debug") {\n            isMinifyEnabled = false\n            signingConfig = signingConfigs.getByName('
sub(g, head + '"FCLKey")', head + '"FCLDebugKey")')

# Kotlin / Java
sub(SRC / "activity/MainActivity.kt", "setColor(ThemeEngine.getInstance().getTheme().getColor())\n            shape",
    "setColor(ContextCompat.getColor(this@MainActivity, R.color.nexus_surface))\n            shape")
u = SRC / "upgrade/UpdateChecker.java"
s = u.read_text(encoding="utf-8")
a = s.index("    public Task<?> check(Context context")
b = s.index("    public static int getCurrentVersionCode")
u.write_text(s[:a] + '''    // NEXUS: upstream FCL releases must not be offered as updates for this package.
    public Task<?> check(Context context, boolean showBeta, boolean showAlert) {
        return Task.runAsync(() -> {
            if (showAlert) {
                Schedulers.androidUIThread().execute(() -> Toast.makeText(context, context.getString(R.string.update_not_exist), Toast.LENGTH_SHORT).show());
            }
        });
    }

''' + s[b:], encoding="utf-8")

# strings
st = RES / "values/strings.xml"
sub(st, ">Fold Craft Launcher</string>", ">NEXUS</string>")
sub(st, '<string name="app_name_import">Install Modpack<', '<string name="app_name_import">NEXUS • Modpack Installer<')
sub(st, ">com.tungsten.fcl.provider<", ">app.nexus.launcher.provider<")
sub(RES / "values-vi/strings.xml", ">Fold Craft Launcher</string>", ">NEXUS</string>")

# colors
c = RES / "values/colors.xml"
values = {
    "default_theme_color": "#39FF14", "default_theme_color_dark": "#20B80A", "black": "#FF080B10",
    "ui_bg_color": "#F20B1118", "right_menu_color": "#F20E151E", "icon_background_color": "#FF111923",
    "primary_text": "#FFE8F1F5", "dialog_background": "#FF111923",
}
for name, value in values.items():
    text = c.read_text(encoding="utf-8")
    text, n = re.subn(rf'(<color name="{name}">)[^<]*(<)', rf"\g<1>{value}\g<2>", text)
    if n != 1:
        sys.exit(f"color not found: {name}")
    c.write_text(text, encoding="utf-8")
extra = {
    "background": "080B10", "surface": "111923", "surface_raised": "17212C", "green": "39FF14",
    "cyan": "00E5FF", "text": "E8F1F5", "muted": "91A0AD",
}
sub(c, "</resources>", "".join(f'    <color name="nexus_{k}">#FF{v}</color>\n' for k, v in extra.items()) + "</resources>")

# theme
t = RES / "values/themes.xml"
for item, color in {
    "colorOnPrimary": "nexus_background", "colorSecondary": "nexus_cyan",
    "colorSecondaryVariant": "nexus_cyan", "colorOnSecondary": "nexus_background",
    "android:statusBarColor": "nexus_background",
}.items():
    sub(t, f'<item name="{item}">@color/default_theme_color</item>', f'<item name="{item}">@color/{color}</item>')
sub(t, '"windowSplashScreenBackground">@color/white<', '"windowSplashScreenBackground">@color/nexus_background<')

# layouts
m = RES / "layout/activity_main.xml"
for view, drawable in (("version_card", "card"), ("start", "play")):
    sub(m, f'android:id="@+id/{view}"\n                android:layout_width="0dp"\n',
        f'android:id="@+id/{view}"\n                android:layout_width="0dp"\n                android:background="@drawable/bg_nexus_{drawable}"\n')
text = m.read_text(encoding="utf-8")
a = text.index('android:id="@+id/start"')
b = text.index("</androidx.constraintlayout.widget.ConstraintLayout>", a)
block = text[a:b]
if block.count('app:use_theme_color="true"') != 2:
    sys.exit("play button anchors changed")
block = block.replace('app:use_theme_color="true"', 'app:use_theme_color="false"')
block, n = re.subn(r'( +)(android:textStyle="bold"\n)', r'\1\2\1android:textColor="@color/nexus_background"\n', block)
if n != 1:
    sys.exit("play text anchor changed")
m.write_text(text[:a] + block + text[b:], encoding="utf-8")

ui = RES / "layout/ui_main.xml"
sub(ui, 'android:padding="10dp">', 'android:padding="12dp"\n    android:background="@color/nexus_background">')
sub(ui, 'android:id="@+id/skin_viewer"\n        android:layout_width="0dp"\n',
    'android:id="@+id/skin_viewer"\n        android:layout_width="0dp"\n        android:background="@drawable/bg_nexus_skin_panel"\n')

for page in ("page_modpack", "page_modpack_file"):
    sub(RES / f"layout/{page}.xml", 'android:layout_height="match_parent">',
        'android:layout_height="match_parent"\n    android:background="@drawable/bg_nexus_feature_page">')

# drawables
def shape(body):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<shape xmlns:android="http://schemas.android.com/apk/res/android" '
            f'android:shape="rectangle">\n{body}</shape>\n')

def panel(radius, stroke=None, fill="#FF111923"):
    body = f'    <solid android:color="{fill}" />\n    <corners android:radius="{radius}dp" />\n'
    if stroke:
        body += f'    <stroke android:width="1dp" android:color="{stroke}" />\n'
    return shape(body)

for name, xml in {
    "card": panel(12, "#2639FF14"),
    "play": panel(12, fill="#FF39FF14"),
    "skin_panel": panel(18, "#3339FF14"),
    "feature_page": shape('    <gradient android:angle="0" android:startColor="#10080B10" '
                          'android:centerColor="#18080B10" android:endColor="#3A210B12" />\n'),
}.items():
    (RES / f"drawable/bg_nexus_{name}.xml").write_text(xml, encoding="utf-8")
print("NEXUS changes applied")

import design
design.apply(ROOT)
