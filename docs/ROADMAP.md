# Yol haritası

## Phase 0 — Repository foundation
- [x] Hedef cihaz profili ve güvenlik ilkeleri
- [x] Harici projeler listesi
- [x] Salt okunur cihaz bilgisi prototipi
- [ ] Linux ve Windows host ortamlarında kurulum testleri

## Phase 1 — Read-only device discovery
- [ ] Gerçek iPod'da ProductType / ProductVersion / BuildVersion doğrulaması
- [ ] USB bağlantı ve eşleştirme tanılaması
- [ ] Hassas kimlikleri maskeleyen tanılama raporu
- [ ] Desteklenen host işletim sistemi matrisi

## Phase 2 — Backup and evidence
- [ ] iOS 4.2.1 ile uyumlu yedekleme yöntemini doğrula
- [ ] Yedek içeriğinin bütünlüğünü kontrol et
- [ ] Manifest ve SHA-256 dosya özetleri
- [ ] Geri yükleme tatbikatı; kullanıcı verisine dokunmadan test

## Phase 3 — Jailbreak integration
- [ ] Legacy-iOS-Kit'in iPod2,1 / 4.2.1 dalını ve komutlarını denetle
- [ ] Desteklenen Linux/macOS sürümlerini sabitle
- [ ] Harici aracı dry-run ve açık onay kapısıyla çağır
- [ ] Cydia/bootstrap sonrası sağlık kontrolü
- [ ] Başarısızlık ve kurtarma kılavuzu

## Phase 4 — Music Manager
- [ ] Medya kütüphanesini salt okunur listele
- [ ] Playlist ve metadata dışa aktar
- [ ] Dosyaları kopyalayarak yedekle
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

Bir özellik yalnızca kod yazıldığı için tamamlanmış sayılmaz. En azından otomatik test, statik kontrol, ilgili cihaz/firmware uyumluluk kanıtı ve kurtarma notu gerekir. Fiziksel cihazda test edilmediyse açıkça **untested on hardware** olarak işaretlenir.
