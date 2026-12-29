# Mimari

RetroPod Lab, cihazla konuşan katmanları kullanıcı arayüzünden ve riskli işlemlerden ayırır.

## Katmanlar

1. **Host / USB adapter** — Bilgisayardaki libimobiledevice, ifuse ve libirecovery araçlarıyla konuşur.
2. **Device profile** — ProductType, iOS sürümü ve build değerlerinden hedef cihazı doğrular.
3. **Safety controller** — İşlem ön koşullarını, yedek durumunu, dry-run ve onay kapılarını denetler.
4. **External tool adapters** — Legacy-iOS-Kit gibi upstream araçları ayrı süreç olarak çalıştırır; kaynak sürümünü ve komut biçimini kaydeder.
5. **Feature modules** — Backup, read-only Music Export, Music Manager, package inspection, tweak development.
6. **UI** — İlk aşamada CLI; daha sonra Windows masaüstü arayüzü.

## CLI prototipleri

- `retropod-info`: ProductType, ProductVersion ve BuildVersion okur.
- `retropod-doctor`: host platformu, `idevice_id` / `ideviceinfo` kurulumunu ve tek bağlı cihazı kontrol eder.
- `retropod-backup`: tam bilgisayar yedeği için cihaz kimliği/firmware/klasör ön kontrolünü yapar. Varsayılanı dry-run'dır. Yalnızca `--execute` ve açık yazılı onayla `idevicebackup2 backup --full` komutunu başlatır; restore veya erase komutu üretmez.
- `retropod-music`: normal AFC medya alanını ifuse ve FUSE `ro` seçeneğiyle salt okunur bağlar; `iTunes_Control` ağacını bilgisayara kopyalayıp unmount eder. Root/AFC2 erişimi istemez.
- `retropod-library`: `Library.itdb` içindeki song metadata'sını `Locations.itdb` içindeki dosya konumlarıyla ve `item_to_container` üyeliklerini playlist adlarıyla salt okunur SQL sorgularıyla birleştirir. Şarkı dosyaları, playlist DB veya checksum dosyaları değiştirilmez.

Backup ve Music Export, cihazdan bilgisayara veri okur; keyfi cihaz dosyası yazma veya silme yapmaz. Dosyaların SHA-256 envanteri, ilgili klasörün dışında sidecar dosyasında tutulur.

## Yedek ve müzik ayrımı

Bir bilgisayar yedeği, bilgisayardan cihaza eşzamanlanmış MP3'leri otomatik olarak arşivlemez. Music Export bu dosyaları ve iTunes metadata dizinini ayrı olarak kopyalar. Library Inspector artık iTunes veritabanından opaque dosya adlarını şarkı bilgileriyle eşleştirir. Bu işlem yalnızca kopyalanmış DB'leri okur. Gelecekteki silme aracı için bu metadata ve dosya eşleşmesi temel alınacaktır.

Yalnızca ses dosyasını silmek tutarsız veya hayalet kayıtlar bırakabilir; silme özelliği gerçek iOS 4.2.1 veritabanı biçimi test edilmeden geliştirilmeyecektir.

## Jailbreak entegrasyonu

Jailbreak motoru başlangıçta exploit veya payload yeniden yazmayacaktır. Önce belgelenmiş upstream yöntemleri sürüm ve hash ile sabitlenmiş harici araçlar olarak çağırır. Komut satırları, güvenlik kontrolleri ve geri dönüş prosedürleri açıkça belgelenir.

Kaynak kodunu kopyalamak veya fork etmek gerektiğinde:
- lisans ve telif bildirimleri korunur;
- kullanılan commit/tag kaydedilir;
- yerel değişiklikler upstream'den ayrılır;
- hedef cihazda doğrulama olmadan destek iddiası yapılmaz.
