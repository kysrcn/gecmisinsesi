SAMPLES = [
 {'title': 'Fuzûlî · Su Kasidesi (matla)', 'text': 'Saçma ey göz eşkden gönlümdeki odlara su\nKim bu denlü dutuşan odlara kılmaz çâre su', 'note': 'Yaygın Latin harfli aktarım; nüsha ve çevriyazı farklılıkları vardır. Bilinen kalıp: Fâilâtün / Fâilâtün / Fâilâtün / Fâilün. Otomatik aday bununla örtüşmeyebilir.'},
 {'title': 'Bâkî · Âvâze', 'text': 'Âvâzeyi bu âleme Dâvûd gibi sal\nBâkî kalan bu kubbede bir hoş sadâ imiş', 'note': 'Yaygın aktarım. Bu iki dizenin birbiriyle kafiyeli olduğu varsayılmaz.'},
 {'title': 'Yöntem deneyi · ek redifi', 'text': 'Yollarda kaldı gözlerim\nDefterde kaldı sözlerim', 'note': 'Uygulama için yazılmış deneme; divan şiiri veya aruz örneği değildir. Beklenen aday: lerim redifi, öz kafiyesi.'}
]
LEXICON = {
 'eşk': [{'meaning': 'Gözyaşı.', 'context': 'Göz ve ağlama imgeleriyle birlikte âşığın acısını anlatır.', 'cues': ['göz', 'su']}],
 'od': [{'meaning': 'Ateş.', 'context': 'Gönül bağlamında aşkın yakıcılığı; gerçek ateş anlamı da mümkündür.', 'cues': ['gönlümdeki', 'dutuşan']}],
 'gönül': [{'meaning': 'Kalp; duygu ve aşkın merkezi.', 'context': 'Şiirde çoğunlukla iç dünyayı anlatır.', 'cues': ['aşk']}],
 'su': [{'meaning': 'Su.', 'context': 'Ateşi söndürme imgesiyle aşkın dinmeyişini görünür kılar.', 'cues': ['odlara', 'dutuşan']}, {'meaning': 'Su; arınma ve hayat çağrışımı.', 'context': 'Dinî şiirde çağrışımlar bütün şiirle değerlendirilmelidir.', 'cues': ['rahmet']}],
 'âvâze': [{'meaning': 'Ses; ün, şöhret.', 'context': 'Âleme salmak ifadesinde duyurmak ve kalıcı bir iz bırakmak.', 'cues': ['âleme', 'sal']}],
 'sadâ': [{'meaning': 'Ses, yankı.', 'context': 'Hoş sadâ, geride kalan güzel hatırayı çağrıştırır.', 'cues': ['hoş', 'kalan']}],
 'çâre': [{'meaning': 'Çözüm; derman.', 'context': 'Aşk derdine çare arayışı.', 'cues': ['odlara', 'su']}],
 'bâkî': [{'meaning': 'Kalıcı, geriye kalan.', 'context': 'Kalan sözüyle kalıcılık anlamı öne çıkar; ayrıca şairin mahlasıdır.', 'cues': ['kalan']}]
}
ALIASES = {'eşkden': 'eşk', 'odlara': 'od', 'gönlümdeki': 'gönül', 'âvâzeyi': 'âvâze', 'çare': 'çâre', 'sada': 'sadâ', 'avaze': 'âvâze', 'baki': 'bâkî'}
