# Upstream projeler ve entegrasyon kayıtları

Bu projeler şu an **harici referans / aday araç** statüsündedir. Kaynak kodları bu depoya kopyalanmamıştır.

| Proje | Kaynak | RetroPod Lab'deki olası rol | Durum |
|---|---|---|---|
| Legacy-iOS-Kit | https://github.com/LukeZGD/Legacy-iOS-Kit | Jailbreak / ramdisk / cihaz yönetimi için ana upstream | Öncelikli inceleme |
| libimobiledevice | https://github.com/libimobiledevice/libimobiledevice | USB lockdown ve cihaz iletişimi | İncelenecek |
| libirecovery | https://github.com/libimobiledevice/libirecovery | Recovery / DFU iletişimi | İncelenecek |
| ideviceinstaller | https://github.com/libimobiledevice/ideviceinstaller | Uygulama envanteri ve kurulum araştırması | Eski iOS uyumluluğu doğrulanacak |
| GreenPois0n | https://github.com/OpenJailbreak/greenpois0n | Tarihsel jailbreak kodu ve yöntem karşılaştırması | Arşiv / referans |
| Spotifusion | https://github.com/p1di/spotifusion | Android uygulaması; platform uyumluluğu ve tasarım araştırması | iPod'a APK kurulamaz |

## Entegrasyon kuralları

- Upstream deposu, branch/tag ve commit SHA kaydedilmeden kod alınmaz.
- Lisans metni ve üçüncü taraf bildirimleri korunur.
- GPL, LGPL ve MIT lisanslı bileşenler birbirinden ayrı değerlendirilir; lisans uyumluluğu varsayılmaz.
- Tercih edilen yöntem, upstream aracı paketleyip kaynak göstermeden kopyalamak değil, onu açıkça belgelenmiş bir harici bağımlılık olarak çağırmaktır.
- Derlenmiş eski ikili dosyalar kaynağı ve SHA-256 özeti doğrulanmadan çalıştırılmaz.

## İlk doğrulanmış kaynak notu

Legacy-iOS-Kit'in güncel README'si 32-bit cihazlarda jailbreak desteğini listeler ve iPod touch 2 için iOS 3.1–4.2.1 aralığını belirtir. Projenin ana çalışma ortamları Linux ve macOS'tur. Bu destek beyanı, gerçek cihazda ön testin yerine geçmez.
