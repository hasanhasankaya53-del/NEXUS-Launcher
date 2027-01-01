# NEXUS CI raporu notlari

## Son guncelleme (workflow)

- ARM64 APK icin `lib/arm64-v8a` ABI dogrulamasi zorunlu; rapora yazilir.
- Emulator (x86_64) uzerinde:
  - Ekran goruntusu (`screenshot.png`)
  - UI hierarchy dump (`ui_hierarchy.xml`)
  - `skin_viewer`, `nexus_wordmark`, `version_card`, `start` (OYNA), `loader_button` vb. kontrolleri
  - Crash / FATAL EXCEPTION taramasi
- Microsoft OAuth: secret yoksa raporda acik UYARI yazilir.

## Test edilmeyenler

Microsoft giris, skin yukleme, 3D skin dondurme, oyun kontrolleri, gercek oyun baslatma.

## Artifact

- `NEXUS-arm64` → telefon icin kullanin (arm64-v8a)
- `NEXUS-x86_64` → emulator / x86 cihaz

Sonuclar `ci-results` dalina ve Actions artifactlarina yazilir.

Lisans: GPL-3.0. APK dagitilirsa kaynak da paylasilmalidir.
