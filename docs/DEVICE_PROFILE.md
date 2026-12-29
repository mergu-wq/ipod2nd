# Hedef cihaz profili

## Kullanıcı tarafından bildirilen bilgiler

| Alan | Değer |
|---|---|
| Model işareti | MB531BT |
| Cihaz ailesi | iPod touch 2. nesil (ön sınıflandırma) |
| iOS | 4.2.1 |
| Build | 8C148 |
| Beklenen ProductType | `iPod2,1` |
| Bağlantı | 30-pin USB |
| Wi-Fi | Kullanıcı tercihiyle kapalı |
| Bluetooth | Kullanıcı tercihiyle kapalı |

Model işareti ve nesil bilgisi görüşmede bildirildi. Yazılım tarafındaki gerçek ürün kimliği USB üzerinden doğrulanana kadar beklenen değer kesin kabul edilmez.

## Doğrulama

Bilgisayarda libimobiledevice kuruluysa:

```bash
ideviceinfo -k ProductType
ideviceinfo -k ProductVersion
ideviceinfo -k BuildVersion
```

Beklenen sonuçlar sırasıyla `iPod2,1`, `4.2.1` ve `8C148` olmalıdır.

Bu proje bu üç alan dışında seri numarası, UDID, Apple ID veya kişisel tanımlayıcıları toplamamalıdır.

## Cihaz üzerinde değişiklik yapmadan önce

1. Model kimliğini ve firmware'i doğrula.
2. Cihazın açıldığını ve şarj tuttuğunu gözlemle.
3. Kullanıcının istediği korunacak içeriği belirle; müzik silme hedefi varsa silme öncesi kütüphane dışa aktarımı planla.
4. Bilgisayara alınmış yedeğin okunabildiğini doğrula.
5. Yalnızca bu hedef profil için belgelenmiş işlemleri kullan.

## Önemli uyumluluk notu

Legacy-iOS-Kit'in güncel proje README'si, iPod touch 2 için iOS 3.1–4.2.1 jailbreak desteğini listeliyor. Bu, aracın her bilgisayarda ve her USB kurulumunda sorunsuz çalışacağı anlamına gelmez; kullandığı alt yöntem, araç sürümü ve cihaz kimliği ayrıca doğrulanmalıdır.
