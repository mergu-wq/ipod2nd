# Ölçüm temelli geliştirme ve doğrulama

Bu rehber, [How Nobody was made](https://lab.edizegemercan.com/posts/how-nobody-was-made/) ve [PhotoSkin](https://lab.edizegemercan.com/posts/photoskin/) yazılarındaki ölçüm–karşılaştırma–düzeltme döngüsünü RetroPod Lab'e uyarlar.

**Önemli ayrım:** PhotoSkin'in kendisi bu depoya uygun bir bağımlılık değildir. PhotoSkin, Three.js/WebGL ile çizilen 3D modellerin yüzeylerini sayısal verilere dönüştürür. RetroPod Lab ise Python tabanlı, gerçek iPod'u USB üzerinden inceleyen bir araç setidir. Burada uygulanacak şey PhotoSkin kodu değil, onun arkasındaki kanıta dayalı geliştirme yöntemidir.

## Temel döngü

Her önemli özellik şu sırayla geliştirilir:

1. **Hedefi tanımla.** Hangi cihaz, firmware ve işlem için neyin doğru olması gerektiğini yaz.
2. **Gerçek kaynağı ölç.** Mümkün olduğunda tahmin veya üretilmiş örnek yerine gerçek cihazın salt okunur çıktısını kullan.
3. **Kanıtı normalleştir.** Yalnızca gerekli alanları kaydet; UDID, seri numarası, Apple ID ve kişisel medya bilgilerini ayıkla.
4. **Beklenenle karşılaştır.** Farkları tek tek listele. Bir farkı sessizce düzeltip yok sayma.
5. **Kök nedeni bul.** Hatanın cihaz kimliğinden, host aracından, dosya düzeninden, veritabanı şemasından veya koddan hangisinde olduğunu ayır.
6. **Tek bir değişiklik yap.** Aynı turda birden fazla varsayımı değiştirme.
7. **Tekrar ölç ve test et.** Birim testini, sahte komut testini ve mümkünse gerçek cihaz kontrolünü yeniden çalıştır.
8. **Sonucu sınıflandır.** "tested on hardware", "tested with synthetic fixture" veya "untested on hardware" ifadelerinden doğru olanı kullan.

Bir testin geçmesi, yalnızca o testin ölçtüğü davranışı doğrular. Sahte cihaz çıktısıyla geçen test, fiziksel iPod uyumluluğunu kanıtlamaz.

## RetroPod Lab'e uygulanması

### 1. Cihaz kimliğini doğrula

İlk hedef profil README'de iPod touch 2. nesil / iPod2,1 / iOS 4.2.1 / build 8C148 olarak geçer; USB üzerinden gerçek cihaz okunana kadar bu bir varsayımdır.

Cihaz bağlıyken yalnızca gerekli alanları oku:

    idevice_id -l
    ideviceinfo -k ProductType
    ideviceinfo -k ProductVersion
    ideviceinfo -k BuildVersion

Ölçülen üç alanı hedef profille karşılaştır:

| Alan | Beklenen başlangıç değeri |
|---|---|
| ProductType | iPod2,1 |
| ProductVersion | 4.2.1 |
| BuildVersion | 8C148 |

- Birden fazla cihaz görünüyorsa işlem yapma; önce tek cihaz bırak.
- Değerlerden biri farklıysa profili otomatik değiştirme. Önce cihazın modelini ve firmware'ini araştır, ardından ayrı ve açık bir profil oluştur.
- UDID ve seri numarasını GitHub'a, issue'lara, test fixture'larına veya normal loglara koyma.
- Gerçek cihaz çıktısı henüz alınmadıysa profilin durumunu doğrulanmamış tut.

### 2. Müzik dışa aktarımını doğrula

Ölçüm sırası:

1. retropod-music export <hedef-klasör> ile dry-run ön kontrolü yap.
2. Host araçları, cihaz profili, ifuse sürümü, hedef klasör ve boş disk alanı kontrollerinin sonucunu incele.
3. Gerçek kopyalama gerekiyorsa yalnızca salt okunur medya alanını kullan; mevcut güvenlik kapılarını ve açık onayı atlama.
4. Dışa aktarımdan sonra SHA-256 manifestini doğrula.
5. Yerel raporda dosya sayısı, toplam boyut, veritabanı dosyalarının bulunması ve çözümlenen/eksik medya yolu sayılarını karşılaştır.
6. Gerçek şarkı adlarını, playlist adlarını, veritabanlarını, artwork dosyalarını ve müzik dosyalarını herkese açık depoya yükleme.

Bir dışa aktarımın tamamlanması, veritabanındaki her kaydın doğru şarkıya eşlendiğini tek başına kanıtlamaz. Bu eşleşme ayrıca kontrol edilmelidir.

### 3. iTunes veritabanı okuyucusunu doğrula

- Sentetik SQLite fixture'ları şema varyasyonlarını, eksik kayıtları, bulunamayan dosyaları ve güvenli olmayan yolları test etmek için kullan.
- Gerçek iPod'dan alınan dışa aktarımda kullanılan tablo ve sütunları ayrıca doğrula.
- Şarkı sayısı, dosya yolu eşleşmesi, eksik dosya sayısı ve playlist üyeliklerini yerel ortamda kontrol et.
- Kişisel müzik kütüphanesinden alınan ham verileri test fixture'ı olarak repoya ekleme.
- Kaynak veritabanlarının ve medya dosyalarının inceleme öncesi/sonrası SHA-256 değerleri değişmemelidir.

Şema veya eşleşme beklenenden farklıysa, silme özelliğine geçme. Önce farkın nedenini bul ve salt okunur okuyucuyu düzelt.

### 4. Hataları belirtiye göre değil, kaynağına göre ayır

Örneğin bir şarkı listede görünmüyorsa doğrudan SQL sorgusunu değiştirme. Şu katmanları sırayla kontrol et:

- Dışa aktarımda ilgili dosya gerçekten var mı?
- Library.itdb ve Locations.itdb doğru konumdan mı okunuyor?
- Şarkı kaydı ile dosya konumu aynı kimlik üzerinden eşleşiyor mu?
- Kullanılan iOS sürümündeki tablo ve sütunlar beklenen şemaya uyuyor mu?
- Playlist üyeliği gerçekten veritabanında kayıtlı mı?

Bu yöntem, yanlış katmanda yapılan bir düzeltmenin başka bir alanı bozmasını önler.

## Test kanıtı seviyeleri

| Seviye | Ne kanıtlar? | Ne kanıtlamaz? |
|---|---|---|
| Birim testi | Tek fonksiyonun belirli girdideki davranışı | USB veya gerçek cihaz uyumluluğunu |
| Sahte adapter testi | Komutların ve hata akışlarının doğru kurulmasını | Harici aracın fiziksel cihazla çalışmasını |
| Sentetik veritabanı testi | Bilinen SQLite şemalarında sorgu ve yol eşleştirmesini | Gerçek iOS 4.2.1 veritabanının aynı şemada olduğunu |
| Gerçek cihaz salt okunur testi | O cihaz ve o host ortamında ölçülen davranışı | Başka model/firmware sürümlerinin uyumluluğunu |
| Uçtan uca dışa aktarım kontrolü | Kopyanın ve manifestin tutarlılığını | Yedeğin geri yüklenebilir olduğunu veya silme işleminin güvenli olduğunu |

## Değişiklik öncesi ve sonrası kayıt şablonu

Her önemli hata düzeltmesi veya yeni özellik için şu bilgileri issue/commit açıklamasında kullan:

- **Hedef:** Hangi davranış doğrulanacak?
- **Kanıt kaynağı:** Gerçek cihaz, sentetik fixture veya sahte adapter.
- **Başlangıç sonucu:** Değişiklik öncesi gözlenen hata veya fark.
- **Kök neden:** Hatanın hangi katmanda olduğu.
- **Değişiklik:** Tek ve sınırları belli kod değişikliği.
- **Tekrar test:** Çalıştırılan testler ve sonuçları.
- **Donanım durumu:** Test edilen tam cihaz/firmware veya "untested on hardware".
- **Geri dönüş:** Kullanıcı verisini etkileyen bir işlem varsa doğrulanmış yedek ve geri alma adımı.

## Güvenlik durdurma koşulları

Aşağıdaki durumlarda işlem bir sonraki aşamaya geçmez:

- Cihaz kimliği veya firmware beklenen profille uyuşmuyorsa;
- host aracı sürümü doğrulanamıyorsa;
- dışa aktarım kopyası veya SHA-256 manifesti tutarsızsa;
- veritabanı şeması gerçek cihazda doğrulanmamışsa;
- kişisel veriyi etkileyecek işlem için doğrulanmış yedek ve geri dönüş yolu yoksa.

Bu aşamalarda çözüm, daha fazla komut denemek değil; eksik kanıtı salt okunur biçimde toplamaktır.

## PhotoSkin ne zaman anlamlı olur?

PhotoSkin şu anki Python CLI araçlarına uygulanmaz. İleride RetroPod Lab için Three.js/WebGL tabanlı, döndürülebilir ve fotogerçekçi bir iPod cihaz modeli içeren web arayüzü yapılırsa, yalnızca o 3D modelin yüzey malzemelerinde değerlendirilebilir. Bu, cihaz tanıma, yedekleme veya müzik veritabanı doğrulamasının yerine geçmez.
