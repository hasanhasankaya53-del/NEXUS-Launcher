# NEXUS CI

## Job ayrimi

| Job | Gorev | Artifact |
|-----|--------|----------|
| `build-arm64` | Derleme + `arm64-v8a` ABI dogrulama | `NEXUS-arm64` (APK + rapor), `NEXUS-arm64-log` |
| `test-x86_64` | x86_64 derleme + emülatör kurulum/açılış/screenshot/hierarchy | `NEXUS-emulator-test` |

Job'lar **bagimsizdir**. Biri fail olsa digeri artifact uretmeye devam eder.

## Emulator kritik kontroller

- `adb install` basarisi
- Process ayakta (`pidof`)
- `ui_hierarchy.xml` alindi mi
- FATAL EXCEPTION / Fatal signal yok mu

Eksik UI id'leri (logo, SkinViewer, OYNA) **raporda** yazilir; sadece kritik kontroller job'u kirmiziya ceker.

**NEXUS arayuzu, emülatör testi gectikten ve hierarchy'de ilgili id'ler goruldukten sonra dogrulanmis sayilir.**

## OAuth

`OAUTH_API_KEY` secret yoksa Microsoft girisi calismaz; arm64 raporunda UYARI satiri vardir.

## Test edilmeyenler

Microsoft giris, skin yukleme, 3D dondurme, oyun kontrolleri, oyun baslatma.

## ci-results

Kullanilmiyor. Sonuclar yalnizca Actions artifact'larinda.

Lisans: GPL-3.0.
