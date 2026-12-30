# Geçmişin Sesi

TÜBİTAK 2204-A için divan şiiri inceleme prototipi. Türkçe HTML/CSS/JavaScript arayüz, Python FastAPI sunucusu, yerel divan sözlüğü ve şiirden kurallı enstrümantal melodi üretimi içerir. AI modeli veya API anahtarı kullanmaz. İsteğe bağlı TDK sözlük sorgusu internet üzerinden yapılır. Başvuruya hazır veya bilimsel olarak doğrulanmış analiz sistemi iddiası taşımaz.

## GitHub ve Render'da yayınlama

Paketin ana klasöründe `render.yaml`, `.python-version` ve kilitli bağımlılıklar hazırdır. Adım adım yönerge: **[DEPLOY_RENDER.md](DEPLOY_RENDER.md)**. ZIP'i açıp bu klasörün içindekileri GitHub deposunun köküne yükleyin; Render'da **New → Blueprint** ile depoyu seçin. Hesaba yükleme veya gerçek yayın bu paket hazırlanırken yapılmamıştır.

## Windows'ta çift tıklayarak açma

1. ZIP dosyasına sağ tıklayın → **Tümünü ayıkla**.
2. Proje klasöründeki **BASLAT_WINDOWS.bat** dosyasına çift tıklayın.
3. İlk açılışta gerekli paketler kurulur; uygulama hazır olunca tarayıcı otomatik açılır.

Python 3.10 veya üzeri gerekir (3.12 önerilir). Python yoksa başlatıcı indirme sayfasını açar; Python'u kurarken **Add Python to PATH** seçeneğini işaretleyin ve sonra başlatıcıyı yeniden açın. Python kurulumu otomatik yapılmaz. Yönetici olarak çalıştırmak gerekmez.

İlk paket kurulumu internet gerektirir. Sonraki açılışlarda bağımlılıklar değişmediyse yeniden indirilmez. Analiz ve müzik çevrimdışı; TDK çevrim içi çalışır. Açılan komut penceresini açık tutun; uygulamayı durdurmak için **Ctrl+C** kullanın. 8000 portu doluysa 8001–8010 arasından boş bir port seçilir. Başlatıcıyı diğer proje dosyalarından ayırmayın.

## Başlatma

Python 3.10 veya üzeri gerekir. Terminalde proje klasörüne girin:

```sh
python3 -m venv .venv
source .venv/bin/activate
# Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Tarayıcı: http://127.0.0.1:8000 • Yerel servis belgeleri: http://127.0.0.1:8000/docs

HTML dosyasına çift tıklamak yerine sunucu adresini açın. İlk bağımlılık kurulumu internet gerektirir; yerel analiz, yerel divan sözlüğü ve müzik için ağ bağlantısı gerekmez. TDK sözlük araması internet gerektirir. CDN, uzaktan font veya haricî ses kullanılmaz. Kaynak bağlantıları yalnızca tıklandığında açılır.

Yerelde port doluysa başka port kullanın; Windows başlatıcısı boş portu kendisi seçer. Render üzerindeki adres yerel 127.0.0.1 adresinden farklıdır.

## Kullanım

1. Fuzûlî, Bâkî veya yöntem deneyi örneğini seçin ya da 1–40 dize girin.
2. İsteğe bağlı kafiye dize numaralarını virgülle yazın. Boş bırakırsanız tüm dize çiftleri karşılaştırılır. Boş satırlar numaralandırılmaz.
3. “Şiiri incele” ile ilk üç kalıp adayını, hece dizisini ve kafiye/redif adaylarını görün.
4. Dizedeki kelimeye tıklayın veya sözlükte arayın. Birleşik arama önce yerelde, bulunamazsa TDK’de arar. İsterseniz yalnız yerel veya yalnız TDK kaynağını seçin. Bilinmeyen kelimelere otomatik anlam verilmez.
5. Tempo ve ses rengini seçip “Şiirden melodi oluştur”a basın. Oluşan melodiyi oynatıcıdan dinleyin veya WAV dosyası olarak indirin. Müzik üretimi 1–12 dize, 3000 karakter ve 90 saniyeyle sınırlıdır.

## Analizin sınırları

### Aruz

NFC normalizasyonu ve Türkçe küçük harf dönüşümünden sonra her ünlü bir hece çekirdeğidir. Ünlüler arasındaki tek ünsüz sonraki heceye, birden çok ünsüzün sonuncusu sonraki heceye verilir. Ünsüzle biten ya da â/î/û içeren hece uzun, diğerleri kısadır. Ham gösterim korunur; kalıp karşılaştırmasında dize sonu uzun kabul edilir.

Beş yaygın kalıpla Levenshtein uzaklığı hesaplanır. Benzerlik = `100 × (1 − toplam uzaklık / toplam max(dize hece sayısı, kalıp uzunluğu))`. Bu, doğruluk ihtimali veya uzman güven puanı değildir. Hece ekleme/silme ve kısa/uzun değişimi birer maliyet taşır; otomatik aruz kusuru teşhisi değildir. Fâilâtün, Mefâîlün, Feilâtün, Mef‘ûlü ve Feûlün içeren sınırlı kalıp listesi `app/analysis.py` içindedir.

Ulama için ünsüz–ünlü sözcük sınırları yalnızca işaretlenir; tarama değiştirilmez. İmale, zihaf, med, izafet ve tarihî telaffuz modellenmez. Uzunluğu yazılmamış alıntı kelimeler ve çevriyazı farkları sıralamayı bozabilir. Bilinen vezinle otomatik sonuç uyuşmayabilir. Su Kasidesi örneğinin ilk dizesinde 14 yazı hecesi bulunur; bu sayıyı 15 konumlu aruz kalıbına zorla tamamlamaz. Med gibi tarihî okuma işlemleri ayrıca değerlendirilmelidir. Örnek notları algoritmayı yönlendirmez.

### Kafiye ve redif

Dize sonlarında birebir tekrarlanan kelimeler redif **adayı**, bunlardan önceki farklı kelimelerin ortak yazılı sonu kafiye **adayı** olarak sunulur. Aynı görev ve anlamı taşımaları kullanıcı tarafından doğrulanmalıdır. Tamamen aynı dizeler ortak kelime grubu adayı üretir; kalan kafiye uydurulmaz.

Ek redifi için yalnızca `gözlerim/sözlerim` ve `yaşım/başım` biçimleri açıkça bölümlenmiştir. Genel Türkçe veya Osmanlı Türkçesi biçimbilim çözümleyicisi yoktur. Örneğin Su Kasidesi örneğinde `su` kelime redifi adayı bulunur; `odlara/çâre` yazılı sonları eşleşmediği için kafiye bulunamaz. Bu sonuç `odlara/çâre` üzerinde uzman ses ve ek çözümlemesinin yerine geçmez. Otomatik yarım/tam/zengin sınıflandırması yapılmaz; harf sayısını ses sayısı sanmak yanıltıcıdır. Kafiye örgüsü ve gazel türü otomatik ilan edilmez.

### Sözlük ve müzik

Yerel divan sözlüğü artık **200 madde** içerir: ilk sekiz madde `app/data.py`, 192 yeni madde `app/lexicon/divan.tsv` içindedir. Açıklamalar proje için yazılmış kısa editoryal notlardır; uzman incelemesi bekler ve akademik sözlükten alınmış onaylı madde gibi sunulmaz. Kaynak etiketi bunu belirtir. TDK tanımları bu dosyalara topluca kopyalanmamıştır.

Yeni madde eklemek için TSV dosyasına dört sütunlu bir satır ekleyin: `madde`, `kısa anlam`, `bağlam notu`, `virgüllü ipuçları`. İlk üç sütun dolu olmalı; son sütun boş olabilir. Tekrarlanan madde uygulama açılışında hata verir. Dosyayı değiştirdikten sonra sunucuyu yeniden başlatın.

### TDK bağlantısı ve kelime eşleştirme

`app/dictionary.py` üzerinden `https://sozluk.gov.tr/gts?ara=...` adresine tek kelimelik HTTPS sorgusu yapılır. API anahtarı istemeyen mevcut sözlük web hizmetidir; resmî geliştirici hizmet taahhüdü doğrulanmamıştır. Adres veya yanıt yapısı değişirse uygulama anlaşılır hata gösterir. Bir kelimenin tarihî anlamını ve bağlamını TDK’nin güncel maddeleri tek başına garanti etmez.

Üç arama modu vardır:

- **Birleşik (`auto`, varsayılan):** doğrudan yerel madde, bilinen biçim ve yazım varyantı bulunduğunda yerel sonuç döner. Yerel eşleşme yoksa TDK sorgulanır. Yalnız olası ek/kök eşleşmesi varsa bu aday korunur ve ayrıca kelimenin girilen biçimi TDK’de sorgulanır.
- **Yalnız yerel (`local`):** internet isteği yapmaz.
- **TDK (`tdk`):** kelimeyi yerel sonuçla sınırlamadan TDK’de arar. Yerel sonucun altında “TDK’de de ara” düğmesi bulunur.

Her anlamın maddesi, kaynağı ve eşleşme tipi gösterilir. `â/î/û`, yaygın çevriyazı harfleri ve bilinen çekimli biçimler ele alınır. Üretken ek listesi yalnız yerel sözlükte var olan maddeye ulaşıyorsa **olası kök** önerir; tam bir Türkçe/Osmanlı Türkçesi biçimbilim çözümleyicisi değildir. Kök adayı kesin anlam veya çözümleme olarak sunulmaz. Uzun ünlüsüz biçim için gerekiyorsa ayrı yeniden arama önerisi gösterilir; bu sorgu kullanıcının tıklamasıyla yapılır.

Yerel anlamlar bağlam ipuçlarıyla sıralanır. TDK anlamları kaynak sırasıyla gösterilir, şiirdeki doğru anlamın otomatik seçildiği iddia edilmez. TDK yanıtındaki HTML alanları kullanılmaz; anlamlar arayüze düz metin olarak yazılır.

TDK’ye **yalnız aranan kelime** gönderilir, şiirin tamamı ve yerel bağlam dış servise gönderilmez. Aynı kelime için başarılı sonuçlar 1 saat, bulunamama sonuçları 5 dakika süreç belleğinde tutulur (en fazla 256 sorgu). Diske veya ZIP paketine TDK yanıtı kaydedilmez. Dış istekler arasında en az yarım saniye bırakılır; aşırı sık aramada tekrar deneme mesajı verilir. Zaman aşımı 4 saniyedir. Servis kesintisi/okunamayan yanıt, istek sınırı ve gerçekten bulunamayan madde ayrı durumlardır. Toplu sözlük taraması yapılmaz.

### Şiirden müzik: haricî API olmadan

`app/music.py` standart Python kütüphaneleriyle gerçek bir WAV dosyası üretir. Sabit bir eşlik kaydını çalmak yerine girilen şiir ve ayarlardan yeni bir nota planı hesaplanır. Her yazı hecesi bir notadır: kısa hece yarım vuruş, kapalı/uzun hece bir vuruş, dize sonu bir vuruştur. Dizeler arasında üç çeyrek vuruş nefes aralığı bırakılır. Bu, doğrulanmış aruz icrası değildir; med, imale, zihaf ve ulama uygulanmaz.

D doğal minör dizisinde (eşit aralıklı sistem), önceki notadan en fazla iki dizi basamağı ilerleyen bir yürüyüş oluşturulur. Metin, tempo ve ses renginin SHA-256 özeti sabit rastlantı tohumu olarak kullanılır; aynı metin ve ayarlar aynı nota planını verir. Ara dize sonları dominantta, son dize tonikte biter. Nota seçimleri kelime anlamını veya şiirin duygusunu anladığı iddiası taşımaz.

İki **sentetik** ses rengi vardır: harmonikleri azalan tel tınısı ve yumuşak başlangıçlı nefes tınısı. Bunlar gerçek saz veya ney kaydı değildir. Çıktı 22050 Hz, 16 bit, tek kanallı WAV'dır. Şiiri söyleyen vokal, AI bestesi, tarihî makam veya usul rekonstrüksiyonu yoktur. Eski sabit `eslik.wav` dosyası yalnızca önceki sürümden kalan varlıktır; yeni oynatıcı bunu kullanmaz.

FastAPI'nin yerel `/api/music` uç noktası uygulamanın çalıştığı bilgisayar veya sunucuda sentez yapar; haricî müzik servisine bağlanmaz. Aynı anda tek sentez yapılır. Tekrar edilen istekler önbellekten döner. Son 20 WAV yerelde `generated/`, Render'da `MUSIC_DIR` ile belirtilen geçici klasörde tutulur; eski dosyalar yer açmak için silinir. İndirmek istediğiniz sonucu kaydedin. Şiirin metni ayrı dosyaya yazılmaz, ancak ses metinden türetildiğinden çıktı paylaşımı kullanıcıya aittir. Model veya ek paket indirmesi gerekmez.

## AI ve haricî API durumu

Gemini, ACE-Step ve başka AI bağlantıları yoktur. Aruz analizi ve müzik sentezi tamamen yereldir. Yalnız TDK sözlük özelliği istenirse dış bağlantı kurar. FastAPI tarayıcı ile bu bilgisayardaki Python uygulamasını bağlar; ücretli hizmet değildir.

## Test

```sh
python -m unittest discover -s tests -v
```

Testler örnek şiirleri, heceleme, ham/son hece ayrımı, kalıp uzaklığı, kelime ve sınırlı ek redifi adaylarını, gazelde alt grupları, özel dize seçimini, bağlamsal sözlüğü, bilinmeyen kelimeleri, sınır/hata yanıtlarını, HTML/CSS ve ses dosyalarını kapsar. Bunlar algoritmanın davranış testleridir; uzman etiketli bir şiir derlemi üzerinde bilimsel doğrulama değildir. Sonraki araştırma adımı, farklı şairlerden uzmanlarca etiketlenmiş örneklerde kalıp isabetini ve redif hata oranlarını ölçmektir.

## Dosyalar ve yerel servis

- `app/main.py`: sunucu, doğrulama ve yerel dosya sunumu.
- `app/analysis.py`: okunabilir analiz kuralları.
- `app/music.py`: metinden nota planı ve çevrimdışı WAV sentezi.
- `examples/fuzuli-melodi.wav`, `examples/fuzuli-melodi.json`: örnek ses ve nota planı.
- `app/data.py`: örnekler ve ilk yerel maddeler.
- `app/lexicon/divan.tsv`: genişletilebilir editoryal divan sözlüğü.
- `app/dictionary.py`: TDK bağlantısı, geçici bellek ve kelime eşleştirme.
- `app/static/`: arayüz ve ses; kullanıcı girdisi DOM'a `textContent` ile yerleştirilir.
- `tests/test_app.py`, `tests/test_music.py`, `tests/test_dictionary.py`: analiz, müzik, dosya ve hata testleri.
- `POST /api/analyze`: `{ "text": "dize 1\ndize 2", "rhyme_lines": [1,2] }`.
- `POST /api/dictionary`: `{ "word": "eşkden", "context": "şiirin tamamı", "source": "auto" }`.
- `POST /api/music`: `{ "text": "Saçma ey göz", "bpm": 84, "timbre": "strings" }`; nota planı ve WAV adresi döner. `timbre`: `strings` veya `flute`.
- `GET /api/music/{id}.wav`: üretilmiş sesi oynatma/indirme.
- `GET /api/samples`, `GET /api/status`.

Sunucu şiir metnini ayrı dosyada kalıcı olarak kaydetmez; üretilen WAV dosyaları son 20 sonuçla sınırlı yerel önbellekte tutulur. Render Blueprint tek süreçli herkese açık demo için istek/gövde boyutu sınırlarını açar. Sesler geçici ve tüm ziyaretçiler için ortak önbellektedir; özel kullanıcı arşivi değildir. Bağımlılıklar uyumlu ana sürüm aralıklarıyla belirtilmiştir; Render kurulumu kilitli bağımlılıkları kullanır; tam sürümler `requirements-lock.txt` dosyasındadır. Test edilen sürümleri kurmak için `python -m pip install -r requirements-lock.txt` kullanılabilir.

## Kaynaklar

Yöntemin kavramsal çerçevesi: [TDV İslâm Ansiklopedisi — Arûz](https://islamansiklopedisi.org.tr/aruz), [Kafiye](https://islamansiklopedisi.org.tr/kafiye), [Redif](https://islamansiklopedisi.org.tr/redif--edebiyat). Bunlar yazılım kurallarını doğrulayan bir benchmark değildir. Yerel sözlük notları bu kaynaklardan toplu aktarılmamıştır. TDK sorguları için [Güncel Türkçe Sözlük](https://sozluk.gov.tr/) kullanılır; TDK tanımları yerel editoryal notlardan ayrı gösterilir. [FastAPI statik dosyalar](https://fastapi.tiangolo.com/tutorial/static-files/).

Fuzûlî ve Bâkî örnekleri kamu malı klasik eserlerin yaygın Latin harfli aktarımlarıdır; eleştirel edisyon veya kaynak nüsha iddiası yoktur. Üçüncü örnek bu proje için yazılmış yöntem deneyidir.
