# iPod2nd — RetroPod Lab

**RetroPod Lab**, eski iPod touch cihazlarını incelemek, yedeklemek, yönetmek ve güvenli biçimde özelleştirmek için geliştirilen açık kaynaklı bir araç setidir.

İlk hedef cihaz, sahibi tarafından bildirilen **iPod touch 2. nesil / MB531BT / iOS 4.2.1 (8C148)** yapılandırmasıdır. USB üzerinden gerçek cihaz kimliği okunana kadar bu profil bir başlangıç varsayımıdır; beklenen ProductType değeri `iPod2,1` olarak kontrol edilir.

## Projenin şu anki durumu

Depo; mimari belgeleri, upstream araştırmaları, otomatik testler ve beş CLI aracı içerir:
- `retropod-info`: sınırlı cihaz kimlik bilgilerini okur.
- `retropod-doctor`: host araçlarını ve USB cihaz görünürlüğünü kontrol eder.
- `retropod-backup`: full computer backup için ön kontrol yapar; varsayılan olarak yalnızca dry-run gösterir. Gerçek yedekleme için `--execute` ve yazılı onay gerekir.
- `retropod-music`: standart medya alanını ifuse ile salt okunur bağlayıp `iTunes_Control` klasörünü bilgisayara aktarır; varsayılanı dry-run'dır.
- `retropod-library`: dışa aktarılmış iTunes SQLite veritabanlarından şarkı adlarını, sanatçıları ve dosya konumlarını salt okunur listeler.
- `retropod-library`: dışa aktarılmış `Library.itdb` ve `Locations.itdb` veritabanlarını salt okunur açıp şarkı adlarını medya dosyalarının konumlarıyla eşleştirir.

Henüz jailbreak, restore, downgrade veya cihazdan dosya silme özelliği uygulanmamıştır.

## Güvenlik ilkeleri

- Varsayılan davranış **salt okunur** ve **dry-run** olacaktır.
- UDID ve seri numarası raporlara yazılmaz.
- Jailbreak, restore, dosya silme ve veritabanı değiştirme ayrı onay gerektirir.
- Her yazma işleminden önce doğrulanmış yedek ve geri dönüş adımı aranır.
- Firmware veya exploit dosyaları kaynağı ve SHA-256 özeti doğrulanmadan çalıştırılmaz.
- iPod'un Wi-Fi'sini açmak proje için şart değildir. Gerekli araçlar bilgisayara önceden indirilebilir; iPod USB ile bağlı kalabilir.

## Kurulum

Python 3.10 veya üzeri gerekir.

Linux (Debian/Ubuntu türevleri):

```bash
sudo apt update
sudo apt install libimobiledevice-utils
python -m pip install -e .
retropod-doctor
```

macOS (Homebrew):

```bash
brew install libimobiledevice
python3 -m pip install -e .
retropod-doctor
```

Cihaz kimliğini ayrı okumak için `retropod-info` komutu kullanılabilir. Yedekleme planı için `retropod-backup create ./backups/ipod2nd` komutu dry-run gösterir. Yedekleme klasörünün üst dizini önceden oluşturulmuş olmalıdır. Gerçek yedekleme yalnızca `--execute` ve `BACKUP iPod2,1` onayıyla başlar. Mevcut MP3'ler ayrıca dışa aktarılmalıdır. Bunun için `retropod-music export ./exports/ipod-music` komutu dry-run gösterir; gerçek kopyalama `--execute` ve `EXPORT MUSIC iPod2,1` onayı ister. ifuse 1.2.0 kullanılmaz; upstream veri bozulması hatası bildirir.

Birim testleri:

```bash
python -m pip install -e ".[dev]"
pytest
```

## Belgeler

- [Linux Mint / Ubuntu host setup](docs/HOST_SETUP_LINUX.md)
- [Cihaz profili](docs/DEVICE_PROFILE.md)
- [Mimari](docs/ARCHITECTURE.md)
- [Yol haritası](docs/ROADMAP.md)
- [USB diagnostics](docs/USB_DIAGNOSTICS.md)
- [Backup workflow](docs/BACKUP_WORKFLOW.md)
- [Read-only music export](docs/MUSIC_EXPORT.md)
- [iTunes SQLite database notes](docs/SQLITE_LIBRARY.md)
- [iTunes SQLite database notes](docs/SQLITE_LIBRARY.md)
- [Backup test scenarios](docs/BACKUP_TESTS.md)
- [Jailbreak source analysis](docs/JAILBREAK_RESEARCH.md)
- [Pinned upstream versions and checksums](upstream.lock.json)
- [Geliştirme rehberi](docs/DEVELOPMENT.md)
- [Harici projeler ve lisans notları](docs/UPSTREAMS.md)
- [Güvenli işlem kuralları](docs/SAFE_OPERATIONS.md)

## Lisans ve üçüncü taraf yazılımlar

Bu deponun kendi kodu GPL-3.0-only ile lisanslanır. Harici projeler ayrı bileşenler olarak tutulur; lisansları, sürümleri ve kaynak bildirimleri ayrıca kaydedilir. Üçüncü taraf kodu bu depoya alınmadan önce lisans uyumluluğu incelenmelidir.

Apple, iPod ve iOS Apple Inc.'in ticari markalarıdır. Bu proje Apple tarafından desteklenmez veya onaylanmaz.
