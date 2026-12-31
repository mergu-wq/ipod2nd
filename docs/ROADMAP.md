# Yol haritası

## Phase 0 — Repository foundation
- [x] Hedef cihaz profili ve güvenlik ilkeleri
- [x] Harici projeler ve lisans notları
- [x] Salt okunur cihaz bilgisi prototipi
- [x] Otomatik Python testleri (3.10–3.13)

## Phase 1 — Read-only device discovery
- [x] USB tanılama CLI'si ve tek cihaz seçimi
- [x] Hassas cihaz kimliklerini rapordan maskeleme
- [x] Host işletim sistemi ve araç kontrolü
- [ ] Gerçek iPod'da ProductType / ProductVersion / BuildVersion doğrulaması
- [ ] Gerçek cihaz ölçümünü sentetik test verisinden ayıran, hassas alanları içermeyen doğrulama kaydı oluştur
- [ ] Ölçülen cihaz kimliği hedef profilden farklıysa ayrı profil ve test kapsamı tanımla
- [x] Windows 11 / MSYS2 read-only USB test rehberi ekle
- [ ] Windows'ta gerçek iPod bağlantısını doğrula
- [ ] Linux Mint bilgisayar kurulumunda kullanıcı testi

## Phase 2 — Backup and evidence
- [x] iOS 4+ için `idevicebackup2` komut biçimini ve manuel desteğini doğrula
- [x] Güvenli, dry-run öncelikli full-backup ön kontrolünü geliştir
- [x] Yedek dosyaları için SHA-256 sidecar manifesti ve doğrulama
- [ ] Gerçek iPod touch 2 / iOS 4.2.1 ile protokol testini tamamla
- [ ] Yedek içeriğinin kapsamını ve şifreleme durumunu test et
- [ ] Geri yükleme tatbikatı; kullanıcı verisine dokunmadan test

## Phase 3 — Jailbreak integration
- [x] Legacy-iOS-Kit kaynak kodunda iPod2,1 / 4.2.1 yolunu incele
- [x] Upstream sürümü, commit ve release hash'ini kaydet
- [ ] “Jailbreak Device” menü akışının restore/veri kaybı etkisini kesinleştir
- [ ] Desteklenen Linux/macOS ortamını sabitle
- [ ] Harici aracı dry-run ve açık onay kapısıyla çağır
- [ ] Cydia/bootstrap sonrası sağlık kontrolü
- [ ] Başarısızlık ve kurtarma kılavuzu

## Phase 4 — Music Manager
- [x] Dışa aktarılmış medya kütüphanesini salt okunur listele
- [x] Kayıtlı playlist üyeliklerini şarkılarla eşleştir
- [ ] Playlist ve metadata dışa aktar
- [x] ifuse ile salt okunur iTunes_Control dışa aktarma aracı geliştir
- [ ] Gerçek iPod touch 2 / iOS 4.2.1 üzerinde AFC medya erişimini doğrula
- [x] iTunes `Library.itdb` ve `Locations.itdb` dosyalarını salt okunur çözümle
- [ ] Gerçek iPod touch 2 / iOS 4.2.1 export üzerinde DB şemasını doğrula
- [ ] Yerel ortamda seçilmiş şarkı örneklerini metadata ve dosya konumlarıyla karşılaştır
- [ ] Önizleme (dry-run) ve seçim listesi
- [ ] Tek şarkı silme
- [ ] Veritabanı tutarlılık kontrolü
- [ ] Toplu silme

## Phase 5 — Retro extensions
- [ ] DeleTrack paketinin kaynağını, hash'ini, bağımlılıklarını doğrula
- [ ] iOS 4.2.1 için minimal native tweak prototipi
- [ ] Offline paket arşivi
- [ ] Basit, düşük bellek kullanan arayüz

## Phase 6 — Desktop application
- [ ] Windows arayüzü
- [ ] Bağlı cihaz paneli
- [ ] Yedek / dosya / müzik sekmeleri
- [ ] İşlem günlüğü ve hata raporu

## Release rule

Bir özellik yalnızca kod yazıldığı için tamamlanmış sayılmaz. En azından otomatik test, statik kontrol, ilgili cihaz/firmware uyumluluk kanıtı ve kurtarma notu gerekir. Fiziksel cihazda test edilmediyse açıkça **untested on hardware** olarak işaretlenir. Ölçüm kaynağı, beklenen/gerçek farkı ve tekrar test sonucu [ölçüm temelli doğrulama rehberine](EVIDENCE_DRIVEN_VALIDATION.md) göre kaydedilir.
