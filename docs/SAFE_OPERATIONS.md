# Güvenli işlem kuralları

RetroPod Lab eski ve artık üretici desteği almayan bir cihazla çalışır. Bir hata, cihazın açılmamasına veya kişisel verilerin kaybolmasına neden olabilir.

## Her işlemden önce

- Cihaz modelini ve tam firmware build'ini doğrula.
- Pilin yeterli olduğundan ve USB kablosunun sağlam olduğundan emin ol.
- İşleme göre gerekli yedek türünü belirle.
- Yedek dosyalarının boyutunu ve SHA-256 özetini doğrula.
- İşlemi önce dry-run modunda göster.
- Değişecek dosyaları ve beklenen sonucu kullanıcıya açıkla.

## Yasak varsayılanlar

Aşağıdakiler otomatik veya sessiz çalıştırılmamalıdır:
- Restore / downgrade / erase all content
- Firmware flash veya bootrom / iBoot exploit çalıştırma
- Dosya sistemi üzerinde recursive delete
- Media database üzerinde doğrudan yazma
- Bilinmeyen .deb / .ipa / script / binary çalıştırma

Bu işlemler için ayrı, açık onay ve kurtarma planı gerekir.

## Kayıt ve gizlilik

- UDID, seri numarası, Apple ID ve kişisel dosya adları varsayılan günlüklerde tutulmaz.
- Tanılama raporları paylaşılmadan önce hassas alanlar maskelenir.
- İndirme kaynağı, sürüm ve SHA-256 özeti kaydedilir.
- Wi-Fi veya Bluetooth açılması hiçbir normal USB yönetim özelliğinin ön koşulu yapılmaz.

## Yedek kapsamı

- `idevicebackup2` ile alınan bilgisayar yedeği, bilgisayardan eşzamanlanmış müzikleri garanti etmez.
- Müzik silme veya jailbreak öncesinde medya dosyaları ayrı olarak dışa aktarılmalı ve doğrulanmalıdır.
- SHA-256 manifesti yerel dosyaların sonradan değişip değişmediğini gösterir; yedeğin geri yüklenebilir olduğunu kanıtlamaz.

## Müzik silme güvenliği

Bir şarkı silinmeden önce:
1. Medya kütüphanesi ve playlist metadata dışa aktarılır.
2. İlgili ses dosyası yedeklenir.
3. Silme planı dosya yolu ve medya kayıt kimliğiyle önizlenir.
4. İlk test yalnızca tek, önemsiz bir şarkıda yapılır.
5. İşlem sonrasında müzik uygulamasının kütüphanesi kontrol edilir.
6. Uygulama veya veritabanı tutarsızsa toplu işlem yapılmaz.
