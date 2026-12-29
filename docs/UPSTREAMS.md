# Upstream projeler ve entegrasyon kayıtları

Bu projeler **harici referans / aday araç** statüsündedir. Kaynak kodları bu depoya kopyalanmamıştır.

| Proje | Kaynak | RetroPod Lab'deki olası rol | Durum |
|---|---|---|---|
| Legacy-iOS-Kit | https://github.com/LukeZGD/Legacy-iOS-Kit | iPod2,1 / iOS 4.2.1 jailbreak, ramdisk ve eski cihaz araçları | Kaynak düzeyinde hedef yolu bulundu; cihaz testi bekliyor |
| libimobiledevice | https://github.com/libimobiledevice/libimobiledevice | USB lockdown, cihaz iletişimi ve idevicebackup2 | Doctor ve backup için host bağımlılığı |
| libirecovery | https://github.com/libimobiledevice/libirecovery | Recovery / DFU iletişimi | İncelenecek |
| ifuse | https://github.com/libimobiledevice/ifuse | Normal AFC media chroot'u salt okunur bağlayıp müzik dışa aktarma | v1.2.1'e sabitlendi; fiziksel cihaz testi bekliyor |
| libgpod | https://github.com/gtkpod/libgpod | iPod Touch SQLite veritabanı yapısını ve metadata/path ilişkisini belgelemek için | Şema referansı; kaynak kodu kopyalanmadı |
| ideviceinstaller | https://github.com/libimobiledevice/ideviceinstaller | Uygulama envanteri ve kurulum araştırması | Eski iOS uyumluluğu doğrulanacak |
| GreenPois0n | https://github.com/OpenJailbreak/greenpois0n | Tarihsel jailbreak kodu ve payload karşılaştırması | Legacy-iOS-Kit içinde payload olarak kullanılıyor |

## Pinned research snapshot

`upstream.lock.json` dosyası 29 Aralık 2026 tarihinde incelenen upstream sürümlerini ve Legacy-iOS-Kit release asset SHA-256 değerini kaydeder.

Legacy-iOS-Kit:
- Branch: `main`
- Kaynak commit: `63179c3b4fe9d070bb0026f76feff8e763d1f37d`
- Release: `Latest-v26.12.32`
- Host: Linux/macOS; x86_64/arm64
- Lisans: GPL-3.0

## Entegrasyon kuralları

- Upstream deposu, branch/tag ve commit SHA kaydedilmeden kod alınmaz.
- Lisans metni ve üçüncü taraf bildirimleri korunur.
- GPL, LGPL ve MIT lisanslı bileşenler birbirinden ayrı değerlendirilir; lisans uyumluluğu varsayılmaz.
- Tercih edilen yöntem, upstream aracı açıkça belgelenmiş bir harici bağımlılık olarak çağırmaktır.
- Derlenmiş eski ikili dosyalar kaynağı, SHA-256 özeti ve yayıncı güveni incelenmeden çalıştırılmaz.
- Upstream sürümünün destek beyanı, gerçek cihaz testi yerine geçmez.

## Önemli jailbreak notu

iOS 4.2.1 için incelenen upstream kaynak kodu GreenPois0n payload'ı ve custom IPSW hazırlama adımlarını içeriyor. Bu akışın veri kaybı yapmadan çalıştığı kanıtlanmadı. Ayrıntılı notlar: [Jailbreak research](JAILBREAK_RESEARCH.md).
