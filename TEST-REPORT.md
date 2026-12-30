# GitHub ve Render hazırlığı — 30 Aralık 2026 · v1.3

**31 otomatik test geçti.** Temiz bir Python **3.12.16** ortamında `requirements-lock.txt` ile kurulum yapıldı; `pip check` bağımlılık çakışması bulmadı.

- `render.yaml`, Render'ın `https://render.com/schema/render.yaml.json` adresindeki resmî JSON şemasına göre doğrulandı.
- Linux x86_64 / CPython 3.12 için kilitli bağımlılıkların tümü kaynak derleme gerektirmeden wheel olarak indirilebildi. Linux üzerinde uygulama çalıştırma testi yapılmadı.
- Render başlangıç komutunun yerel eşdeğeri, `PUBLIC_MODE=1` ve geçici `MUSIC_DIR` ile çalıştırıldı. HTTP üzerinden `/health`, ana sayfa, CSS, şiir analizi, yerel sözlük, gerçek müzik sentezi ve WAV indirme başarılı.
- Beş yeni test: sağlık uç noktası, public kota ve sağlık muafiyeti, yerel mod kotası, Content-Length ile ve akışla gelen büyük gövde sınırı, ortam değişkeninden ses dizini.
- Paketler denetlendi: `render.yaml`, `.python-version`, `.gitignore`, kaynak dosyalar ve yönerge dahil; `.venv`, `.env`, `generated/`, `__pycache__` hariç.

Bu hazırlık GitHub'a yükleme veya Render hesabında gerçek yayın içermez. Render üzerinde kaynak performansı, TDK erişimi ve gerçek ziyaretçi trafiği henüz doğrulanmadı. Windows başlatıcısının önceki testleri taklit süreçlerle yapılmıştır; gerçek Windows testi yoktur. Starlette test istemcisinin httpx gelecekte kaldırılma uyarısı testleri engellemedi.

---

# Windows başlatıcısı — 26 Ekim 2026

`BASLAT_WINDOWS.bat` ve `windows_start.py` eklendi. Python bulma, ilk sanal ortam kurulumu, bağımlılık kurulumu, boş port seçimi ve sunucu hazır olduktan sonra tarayıcı açma akışı içerir. Bağımlılık dosyası değişmediğinde ve paketler mevcutsa sonraki açılışlarda paket kurulumu atlanır.

Başlatıcının ilk kurulum ve sonraki açılış mantığı için iki izole test geçti. Testlerde süreç, paket kurulumu ve tarayıcı çağrıları taklit edildi. Bu ortam macOS olduğu için Windows BAT dosyası gerçek Windows üzerinde çalıştırılarak doğrulanmadı. Önceki uygulamanın 24 testlik doğrulama raporu aşağıdadır.

---

# Doğrulama raporu — 25 Ekim 2026 · v1.2

**24 otomatik test geçti.** Önceki 15 analiz/müzik testine dokuz sözlük testi eklendi. JavaScript sözdizimi kontrolü başarılı.

## Yeni sözlük testleri

- 200 maddelik sözlüğün alanları ve örnek anlamı.
- Bilinen çekimli biçimler, uzun ünlü ve çevriyazı normalizasyonu, izafet/kök adayları.
- Doğrudan maddenin ek tahmininden öncelikli olması.
- Yerel modun dış istek yapmaması; birleşik modda TDK kesintisinde yerel adayın korunması.
- Yapay TDK yanıtıyla alan ayrıştırma, kaynak etiketi ve geçici bellek.
- TDK isteğinin yalnız kelimeyi içermesi; şiir bağlamının dışarı gönderilmemesi.
- Bulunamama, 429, 503, beklenmeyen yanıt şeması ve zaman aşımının ayrılması.
- Hatalı kelime ve geçersiz kaynak modu için 422.
- Sık istek koruması.

**Canlı doğrulama:** TDK'nin `gts` hizmetine `kitap` sorgusu yapıldı; üç anlam döndü. Uygulama tarayıcısında TDK kaynak etiketi, anlamlar ve kaynak bağlantısı görüntülendi. “Yalnız yerel” seçilerek `güllerinde → gül` önerisi “Olası kök — doğrulama gerekli” etiketiyle doğrulandı. Güncel uygulama http://127.0.0.1:8003 adresinde.

TDK tanımları test verisi veya ZIP içinde topluca paketlenmedi. Test yanıtları yapaydır. Canlı erişimin gelecekte kesintisiz olacağı garanti edilmez. Yerel sözlük editoryaldir; uzman incelemesi bekler. Kaynak sözlük anlamı ile şiir bağlamında doğru anlam seçimi ayrı tutulur.

---

## Önceki sürümün analiz ve müzik doğrulamaları

Python 3.10 / FastAPI 0.162.0. `python -m unittest discover -s tests -v`: **15 test geçti**.

## Analiz ve sözlük

Önceki sekiz test: Fuzûlî ve Bâkî örnekleri, ham/karşılaştırma heceleri, kalıp uzaklığı, sınırlı ek redifi, kafiye alt grupları, seçilen dize numaraları, boş/hatalı/aşırı uzun girdiler, bağlam ipuçları, bilinmeyen kelimeler, HTML/CSS/WAV dosyaları ve AI kapalı durumu başarılı.

## Çevrimdışı şiirden müzik

Yedi yeni test:

1. `Saçma ey göz` için `saç/ma/ey/göz` notaları, 60 BPM'de `1 / 0,5 / 1 / 1` saniyelik nota süreleri; son nota tonik.
2. Aynı metin ve ayarlarda aynı plan; farklı metinde farklı nota dizisi; tempo düşünce sürenin artması.
3. Tel ve nefes tınısı için geçerli 22050 Hz, 16 bit mono WAV, beklenen süre, sıfırdan farklı ses verisi, geçici dosyanın kaldırılması.
4. Gerçek yerel sentez → HTTP üzerinden WAV alma ve indirme başlığı; tekrar isteğinde aynı dosya; geçersiz ve bulunmayan dosya için 404.
5. Boş veya ünlüsüz metin, sınır dışı tempo, bilinmeyen tını, 13 dize ve 90 saniyeyi aşan istekler için 422.
6. En fazla 20 dosyalık ses önbelleği.
7. Eşzamanlı ikinci sentez isteğine 429.

JavaScript sözdizimi kontrolü başarılı. Güncel sunucu 127.0.0.1:8002 adresinde çalıştırıldı (önceki sürüm 8000 portunu kullanıyor).

Tarayıcıda Su Kasidesi örneğiyle “Şiirden melodi oluştur” çalıştırıldı: **2 dize → 29 hece → 29 nota, 17,85 saniyelik WAV**. Oynatıcı ses dosyasını hatasız yükledi (`readyState=4`, `error=null`) ve oynatma konumu ilerledi. Nota çizimi ve WAV indirme bağlantısı görüntülendi. Önizleme kaydedildi. Fiziksel hoparlör çıkışı ve tüm tarayıcı/cihaz kombinasyonları doğrulanmadı.

Örnek WAV ve kullanılan nota planı `examples/` klasöründe. Müzik motoru ağ isteği yapmaz; AI modeli veya haricî API kurulmadı. İlk Python bağımlılık kurulumu dışında analiz ve sentez çevrimdışı çalışır.

Starlette test istemcisi httpx kullanımı için gelecekte kaldırılma uyarısı veriyor; mevcut testler başarılı. Otomatik testler edebî veya müzikolojik doğruluğu kanıtlamaz. Uzman etiketli tarihî şiir derlemi üzerinde ölçüm yapılmadı.
