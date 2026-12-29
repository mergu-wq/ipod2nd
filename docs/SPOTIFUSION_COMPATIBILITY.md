# Spotifusion ve iPod touch 2 uyumluluğu

## Kısa sonuç

Spotifusion Android APK'sı iPod touch 2'ye yüklenemez. Jailbreak bu platform engelini kaldırmaz.

## Neden doğrudan çalışmaz?

- APK, Android uygulama paketidir; iOS uygulaması değildir.
- iPod touch 2, iOS 4.2.1 çalıştırır ve Android runtime/Android framework içermez.
- İncelenen Spotifusion Gradle yapılandırması Android Gradle Plugin, Jetpack Compose, Android WebView/Media3 ve API 29 minimum SDK ister.
- Aynı yapılandırma için ABI filtresi yalnızca arm64-v8a ve armeabi-v7a olarak tanımlanmıştır; iPod touch 2'nin eski ARMv6 tabanlı donanımı bu listede yoktur.
- Android APK'sını IPA'ya yeniden adlandırmak, dönüştürmek veya jailbreak yapmak APK'yı iOS uygulamasına dönüştürmez.

## Kaynak kodunu taşımak mümkün mü?

Bire bir port pratik değildir. Spotifusion'ın Android UI, Android WebView, media session, bildirim ve Android kitaplıklarına bağlı bölümleri iOS'a taşınamaz. İşlevleri yeniden yazmak gerekir.

Ayrıca Spotifusion'ın Spotify Web Player tabanlı akış mimarisi modern web teknolojilerine ve güncel servis davranışlarına bağlıdır. iOS 4.2.1'deki eski WebKit, TLS ve DRM ortamında aynı deneyimi sağlamak gerçekçi bir hedef değildir.

## Uygulanabilir alternatif

RetroPod Lab içinde ayrı bir **Retro Music Player** geliştirilebilir:
- Kullanıcının sahip olduğu veya kullanım hakkı bulunan yerel MP3/AAC dosyalarını listeleme ve oynatma
- Albüm/sanatçı/çalma listesi arayüzü
- İnternetsiz çalışma
- USB üzerinden bilgisayardan müzik aktarma
- Düşük bellek ve eski ekran için sade arayüz

Spotify'a ait erişim kontrollerini, DRM'yi veya ücretli içerik korumalarını aşan özellikler bu projenin hedefi değildir.

## Kaynaklar

- Spotifusion repository: https://github.com/p1di/spotifusion
- App Gradle configuration: https://github.com/p1di/spotifusion/blob/main/base/app/build.gradle.kts
- Spotifusion is licensed under GPL-3.0 according to its GitHub repository metadata. Any code reuse requires preserving notices and following that license.
