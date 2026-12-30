# GitHub + Render ile yayınlama

Bu paket GitHub deposunun ana klasöründen Render'a kurulacak şekilde hazırlanmıştır. Hesaplara henüz yüklenmemiş veya canlıya alınmış değildir.

## 1. Dosyaları GitHub'a koyun

1. GitHub hesabınızda yeni bir repository oluşturun; örneğin `gecmisin-sesi`. Public veya private olabilir.
2. ZIP dosyasını bilgisayarınızda çıkartın. ZIP'in kendisini GitHub'a yüklemeyin.
3. `render.yaml`, `requirements-lock.txt` ve `app` klasörünün bulunduğu klasörün **içindekileri** deponun ana dizinine yükleyin. GitHub'da “Add file → Upload files” kullanılabilir.
4. Yüklemeyi “Commit changes” ile kaydedin.

GitHub'ın ana sayfasında şu yapıyı görmelisiniz:

```text
render.yaml
.python-version
.gitignore
requirements.txt
requirements-lock.txt
README.md
DEPLOY_RENDER.md
app/
  main.py
  ...
tests/
examples/
BASLAT_WINDOWS.bat
windows_start.py
```

`app` veya `render.yaml` başka bir `gecmisin_sesi` klasörünün altında kalmamalı. Noktayla başlayan `.python-version` ve `.gitignore` dosyalarını da dahil edin. `.venv`, `generated`, `__pycache__` ve `.env` yüklemeyin; yayın paketinden çıkarılmışlardır. Örnek sesler `examples/` içinde bilerek bulunur. Windows başlatıcısı Render'da kullanılmaz; depoda kalması sorun değildir.

## 2. Render'da Blueprint oluşturun

1. Render hesabınıza girin.
2. **New → Blueprint** bölümünü açın.
3. GitHub hesabınızı bağlayıp yeni deponuzu seçin. Render'a yalnız bu depoya erişim verebilirsiniz.
4. Blueprint dosyası olarak ana dizindeki `render.yaml` dosyasını kullanın.
5. Tek Python web servisini ve **Free** planı kontrol edip kurulumu başlatın. Plan veya ödeme koşulları hesabınıza göre farklıysa ücretli seçimi onaylamadan önce kontrol edin.
6. Kurulum tamamlanınca servis sayfasındaki `https://…onrender.com` adresini açın. Bu adresi başkalarıyla paylaşabilirsiniz.

Blueprint şu ayarları içerir:

| Ayar | Değer |
|---|---|
| Runtime | Python |
| Python | 3.12.16 |
| Build Command | `pip install -r requirements-lock.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1` |
| Health Check Path | `/health` |
| PUBLIC_MODE | `1` |
| MUSIC_DIR | `/tmp/gecmisin-sesi` |

API anahtarı, veritabanı veya ücretli kalıcı disk gerekmez. Tek worker kullanın: ses üretim kilidi, önbellek ve istek sınırları süreç içindedir. `--reload` yayın komutuna eklenmez.

## Blueprint yerine elle Web Service kurulumu

**New → Web Service** ile de aynı depoyu seçebilirsiniz. Runtime olarak Python, Root Directory boş, plan Free; build/start/health ayarları yukarıdaki tabloda olduğu gibi olmalı. Environment bölümüne `PUBLIC_MODE=1`, `MUSIC_DIR=/tmp/gecmisin-sesi`, `PYTHONUNBUFFERED=1` ekleyin. Python sürümü `.python-version` dosyasından okunur; bu dosyayı yüklemediyseniz ayrıca `PYTHON_VERSION=3.12.16` girin.

## Yayından sonra kontrol

- Ana sayfa açılıyor mu?
- `/health` adresi `{"status":"ok"}` döndürüyor mu?
- Örnek şiiri inceleyince aruz ve kafiye adayları geliyor mu?
- “Yalnız yerel” sözlük modunda `bülbül` bulunuyor mu?
- Birleşik veya TDK modunda `kitap` sorgusu sonuç döndürüyor mu? TDK hizmeti yayından bağımsız olarak geçici kesinti yaşayabilir.
- Kısa bir şiirden melodi oluşturup WAV indirebiliyor musunuz?

## Demo sınırları ve veri davranışı

- Render'ın ücretsiz servisi 15 dakika istek almayınca uyuyabilir. Sonraki ilk açılış yaklaşık bir dakika sürebilir; plan koşulları değişebilir.
- Yerel dosya sistemi geçicidir. Yeniden başlatma/yayınlama/uyku sonrasında üretilen sesler silinebilir. Dinleyici saklamak istediği WAV'ı indirmelidir. Sözlük ve örnekler depodan yeniden yüklenir.
- Son 20 ses tutulur; bu sınır tüm ziyaretçiler arasında ortaktır. Ses bağlantıları özel kullanıcı arşivi veya erişim kontrollü paylaşım değildir. Bu demo kişiye özel veya gizli kayıt saklama hizmeti sunmaz.
- Şiir analizi ve ses üretimi Render sunucusunda yapılır. TDK'ye yalnız sorgulanan kelime iletilir. Şiir metni uygulama tarafından ayrı bir dosyaya yazılmaz.
- Public modda tüm ziyaretçiler toplamında dakikada en fazla 60 POST isteği ve 6 müzik isteği kabul edilir. Aşılınca 429 ve yeniden deneme mesajı gelir. POST gövdeleri 64 KiB ile sınırlıdır. Bunlar tek süreçli demo için temel kaynak sınırlarıdır; kullanıcı hesabı veya kapsamlı trafik koruması değildir.
- Ücretsiz donanımda sentez yerel bilgisayardan yavaş olabilir. İlk denemeyi kısa bir beyitle yapın.

## Güncelleme

Kod değişikliklerini aynı GitHub deposuna yükleyin. Render'daki otomatik yayın ayarınıza göre yeni sürüm kurulur; gerekirse servis ekranından manuel deploy başlatın. Sunucudaki sözlüğü düzenlemek yerine `app/lexicon/divan.tsv` dosyasını GitHub'da güncelleyin. Bağımlılık değişirse `requirements-lock.txt` de güncellenmelidir.

## Sorun giderme

- `No module named app`: klasörler GitHub kökünde yanlış konumda veya Root Directory yanlış.
- `requirements-lock.txt bulunamadı`: ZIP'in kendisi ya da bir üst klasör yüklenmiş olabilir.
- Port bulunamadı: Start Command'de `--host 0.0.0.0 --port $PORT` olmalı.
- Python/derleme hatası: `PYTHON_VERSION` değerini ve `requirements-lock.txt` dosyasını kontrol edin.
- 404 ses dosyası: geçici dosya silinmiş olabilir; yeniden oluşturun.
- 429: tüm kullanıcılar için ortak demo sınırı dolmuş olabilir; bir dakika bekleyin.

Resmî kaynaklar: [Render FastAPI](https://render.com/docs/deploy-fastapi), [Blueprint](https://render.com/docs/blueprint-spec), [Python sürümü](https://render.com/docs/python-version), [ücretsiz kullanım ve geçici disk](https://render.com/docs/free).
