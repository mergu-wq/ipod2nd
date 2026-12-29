# Geliştirme rehberi

## Yerel geliştirme ortamı

Python 3.10+ ve Git gerekir. İlk prototipin birim testleri için:

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

python -m pip install -e ".[dev]"
python -m pytest -q
```

Gerçek cihazdan salt okunur bilgi almak için bilgisayarda libimobiledevice içindeki `ideviceinfo` komutu bulunmalıdır.

## Kod kuralları

- Cihazla ilgili her işlem bir adapter üzerinden yapılır.
- Salt okunur işlemler ile cihazda değişiklik yapan işlemler ayrı modüllerde tutulur.
- Her değiştirici fonksiyon için yedek, dry-run, kullanıcı onayı ve hata/geri alma tasarımı gerekir.
- Seri numarası ve UDID uygulama loglarına yazılmaz.
- Sabit cihaz varsayımları tek yerde tutulur ve test edilir.
- Dış araç çağrıları argüman listesiyle yapılır; shell komut dizeleri birleştirilmez.
- Komutlarda timeout ve hata kontrolü zorunludur.
- Gerçek donanımda denenmeyen özellikler test edilmemiş olarak belgelenir.

## Branch / commit yaklaşımı

- Küçük ve tek amaçlı commit'ler kullan.
- Cihazı değiştiren bir işlem ekliyorsan önce test ve kurtarma belgesi ekle.
- Upstream kaynak kodu alındıysa commit SHA, lisans ve telif notlarını aynı değişiklikte kaydet.
- Kullanıcı verisini etkileyen işlemleri otomatik CI testlerinde gerçek cihaz olmadan çalıştırma.

## Test seviyeleri

1. Unit tests: cihaz bağlantısı olmadan.
2. Adapter tests: sahte komut çıktıları ile.
3. Integration tests: gerçek cihazla, önce salt okunur.
4. Destructive-operation tests: yalnızca yedeklenebilir test cihazında ve açık onayla.
