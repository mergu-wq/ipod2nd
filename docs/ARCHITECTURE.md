# Mimari

RetroPod Lab, cihazla konuşan katmanları kullanıcı arayüzünden ve riskli işlemlerden ayırır.

## Katmanlar

1. **Host / USB adapter** — Bilgisayardaki libimobiledevice ve libirecovery araçlarıyla konuşur.
2. **Device profile** — ProductType, iOS sürümü ve build değerlerinden hedef cihazı doğrular.
3. **Safety controller** — İşlem ön koşullarını, yedek durumunu, dry-run ve onay kapılarını denetler.
4. **External tool adapters** — Legacy-iOS-Kit gibi upstream araçları ayrı süreç olarak çalıştırır; kaynak sürümünü ve komut biçimini kaydeder.
5. **Feature modules** — Backup, Music Manager, package inspection, tweak development.
6. **UI** — İlk aşamada CLI; daha sonra Windows masaüstü arayüzü.

## CLI prototipleri

- `retropod-info`: ProductType, ProductVersion ve BuildVersion okur.
- `retropod-doctor`: host platformu, `idevice_id` / `ideviceinfo` kurulumunu ve tek bağlı cihazı kontrol eder.
- `retropod-backup`: tam bilgisayar yedeği için cihaz kimliği/firmware/klasör ön kontrolünü yapar. Varsayılanı dry-run'dır. Yalnızca `--execute` ve açık yazılı onayla `idevicebackup2 backup --full` komutunu başlatır; restore veya erase komutu üretmez.

İlk iki komut salt okunurdur. Backup komutu cihazdan yedek verisini bilgisayara okur; iPod'un dosya sistemine keyfi yazma veya silme yapmaz. Yedek dosyalarının SHA-256 envanteri, backup klasörünün dışında bir sidecar dosyasında tutulur.

## Yedek ve müzik ayrımı

Bir bilgisayar yedeği, bilgisayardan cihaza eşzamanlanmış MP3'leri otomatik olarak arşivlemez. Music Manager için ayrıca müzik medyası ve medya veritabanı okuma/dışa aktarma yolu araştırılmalıdır. Yalnızca ses dosyasını silmek tutarsız veya hayalet kayıtlar bırakabilir; silme özelliği gerçek iOS 4.2.1 veritabanı üzerinde doğrulanmadan geliştirilmeyecektir.

## Jailbreak entegrasyonu

Jailbreak motoru başlangıçta exploit veya payload yeniden yazmayacaktır. Önce belgelenmiş upstream yöntemleri sürüm ve hash ile sabitlenmiş harici araçlar olarak çağırır. Komut satırları, güvenlik kontrolleri ve geri dönüş prosedürleri açıkça belgelenir.

Kaynak kodunu kopyalamak veya fork etmek gerektiğinde:
- lisans ve telif bildirimleri korunur;
- kullanılan commit/tag kaydedilir;
- yerel değişiklikler upstream'den ayrılır;
- hedef cihazda doğrulama olmadan destek iddiası yapılmaz.
