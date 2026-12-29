# iPod2nd — RetroPod Lab

**RetroPod Lab**, eski iPod touch cihazlarını incelemek, yedeklemek, yönetmek ve güvenli biçimde özelleştirmek için geliştirilen açık kaynaklı bir araç setidir.

İlk hedef cihaz, sahibi tarafından bildirilen **iPod touch 2. nesil / MB531BT / iOS 4.2.1 (8C148)** yapılandırmasıdır. USB üzerinden gerçek cihaz kimliği okunana kadar bu profil bir başlangıç varsayımıdır; beklenen ProductType değeri `iPod2,1` olarak kontrol edilir.

## Projenin şu anki durumu

Bu depo yeni oluşturuldu. İlk commit; mimari belgeleri, araştırma notlarını ve yalnızca bilgi okuyan bir cihaz tanıma CLI prototipini içerir.

Henüz:
- jailbreak veya exploit kodu eklenmedi;
- firmware indirme, restore, downgrade veya cihazı silme komutu yok;
- müzik dosyası silme özelliği yok;
- harici projelerin kaynak kodu kopyalanmadı.

Bu ayrım bilinçlidir: Önce doğru cihazı tanımak, uyumluluğu kanıtlamak ve yedekleme akışını kurmak; sonra cihazda değişiklik yapan özelliklere geçmek istiyoruz.

## İlk hedefler

1. USB üzerinden cihaz ve firmware bilgisini salt okunur biçimde doğrulamak.
2. Yedekleme ve kurtarma prosedürlerini belgelemek.
3. Legacy-iOS-Kit gibi mevcut araçları harici araç olarak güvenli şekilde çağırmak; kodlarını izinsiz veya lisans şartlarını incelemeden kopyalamamak.
4. Müzik kütüphanesini ve veritabanını birlikte yöneten bir Music Manager geliştirmek.
5. Gerekirse iOS 4.2.1 için küçük, bağımsız bir tweak geliştirmek.

## Güvenlik ilkeleri

- Varsayılan davranış **salt okunur** ve **dry-run** olacaktır.
- Hiçbir modül seri numarası, UDID veya kişisel cihaz tanımlayıcısını günlük dosyasına yazmayacaktır.
- Jailbreak, restore, dosya silme ve veritabanı değiştirme ayrı onay gerektirecektir.
- Her yazma işleminden önce doğrulanmış yedek ve geri dönüş adımı aranacaktır.
- Firmware veya exploit dosyaları kaynağı ve SHA-256 özeti doğrulanmadan çalıştırılmayacaktır.
- iPod'un Wi-Fi'sini açmak proje için şart değildir. Gerekli araçlar bilgisayarda internet üzerinden önceden indirilebilir; iPod USB ile bağlı kalabilir.

## Başlangıç

Python 3.10 veya üzeri gerekir. İlk CLI, bilgisayarda libimobiledevice paketinden gelen `ideviceinfo` komutunu kullanır.

Linux (Debian/Ubuntu türevleri):

```bash
sudo apt install libimobiledevice-utils
python -m pip install -e .
retropod-info
```

macOS (Homebrew):

```bash
brew install libimobiledevice
python3 -m pip install -e .
retropod-info
```

Birim testleri:

```bash
python -m pip install -e ".[dev]"
pytest
```

Cihaz görünmüyorsa jailbreak yapmaya veya cihazı sıfırlamaya geçmeyin. Önce USB kablosu, 30-pin bağlantı, bilgisayarın aygıt algılaması ve eşleştirme durumu kontrol edilmelidir.

## Belgeler

- [Cihaz profili](docs/DEVICE_PROFILE.md)
- [Mimari](docs/ARCHITECTURE.md)
- [Yol haritası](docs/ROADMAP.md)
- [Harici projeler ve lisans notları](docs/UPSTREAMS.md)
- [Güvenli işlem kuralları](docs/SAFE_OPERATIONS.md)
- [Spotifusion uyumluluk değerlendirmesi](docs/SPOTIFUSION_COMPATIBILITY.md)

## Lisans ve üçüncü taraf yazılımlar

Bu deponun kendi kodu GPL-3.0-only ile lisanslanır. Harici projeler ayrı bileşenler olarak tutulur; lisansları, sürümleri ve kaynak bildirimleri ayrıca kaydedilir. Üçüncü taraf kodu bu depoya alınmadan önce lisans uyumluluğu incelenmelidir.

Apple, iPod ve iOS Apple Inc.'in ticari markalarıdır. Bu proje Apple tarafından desteklenmez veya onaylanmaz.
