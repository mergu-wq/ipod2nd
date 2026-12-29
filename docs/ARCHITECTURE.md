# Mimari

RetroPod Lab, cihazla konuşan katmanları kullanıcı arayüzünden ve riskli işlemlerden ayırır.

## Katmanlar

1. **Host / USB adapter** — Bilgisayardaki libimobiledevice ve libirecovery araçlarıyla konuşur.
2. **Device profile** — ProductType, iOS sürümü ve build değerlerinden hedef cihazı doğrular.
3. **Safety controller** — İşlem ön koşullarını, yedek durumunu, dry-run ve onay kapılarını denetler.
4. **External tool adapters** — Legacy-iOS-Kit gibi upstream araçları ayrı süreç olarak çalıştırır; çıktıyı kaydeder, komutu ve sürümü raporlar.
5. **Feature modules** — Backup, Music Manager, package inspection, tweak development.
6. **UI** — İlk aşamada CLI; daha sonra Windows masaüstü arayüzü.

## İlk uygulama: device-info

`src/retropod/device_info.py` yalnızca aşağıdaki anahtarları okur:
- ProductType
- ProductVersion
- BuildVersion

Komut başarısız olursa işlem durur. CLI cihazda dosya değiştirmez, eşleştirme ayarını değiştirmeye çalışmaz, jailbreak başlatmaz ve benzersiz cihaz kimliklerini okumaz.

## Müzik yönetimi tasarımı

Müzik yöneticisi iki mantıksal kaynağı birlikte ele almalıdır:
- medya dosyaları;
- iOS medya kütüphanesi / veritabanı kayıtları ve playlist ilişkileri.

Yalnızca ses dosyasını silmek tutarsız veya hayalet kayıtlar bırakabilir. Bu nedenle silme özelliği, iOS 4.2.1'in gerçek veritabanı biçimi test cihazında doğrulanmadan geliştirilmeyecektir. İlk sürüm listeleme ve dışa aktarma ile başlayacaktır.

## Jailbreak entegrasyonu

Jailbreak motoru başlangıçta exploit veya payload yeniden yazmayacaktır. Önce belgelenmiş upstream yöntemleri sürüm ve hash ile sabitlenmiş harici araçlar olarak çağırır. Komut satırları, güvenlik kontrolleri ve geri dönüş prosedürleri açıkça belgelenir.

Kaynak kodunu kopyalamak veya fork etmek gerektiğinde:
- lisans ve telif bildirimleri korunur;
- kullanılan commit/tag kaydedilir;
- yerel değişiklikler upstream'den ayrılır;
- hedef cihazda doğrulama olmadan destek iddiası yapılmaz.
