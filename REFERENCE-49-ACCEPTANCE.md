# 49 maddelik referans paketi — Native19

Bu dosya kod kapsamını ve kabul ölçütlerini kaydeder. “Kodda mevcut” fiziksel Android kabulü anlamına gelmez. Yeni paket bütün zorunlu CircleCI grupları geçmeden imzalanamaz. Gerçek mikrofon, kamera, klavye, Bluetooth ve iki telefonlu arama kabulü cihaz üzerinde yapılmalıdır.

| No | Uygulanan davranış | Kaynak alanı |
|---|---|---|
| 1 | Fotoğraf kendi oranında, küçük mesaj yüzeyinde | app.js, reference-media.css |
| 2 | Video kapağı, ortada oynat, küçük süre | app.js, document-preview.js |
| 3 | Küçük saat ve teslim işaretleri | app.js, style.css |
| 4 | Fotoğraf/video teknik yolu ve görünür dosya adı yok | app.js, reference-media.css |
| 5 | Çoklu fotoğraf albümü ve 2×2 gruplama | app.js, album-download.js |
| 6 | Sabit önizleme alanı ve ölçümde korunan kaydırma | virtual-list.js, photo-preview.js |
| 7 | Medyadan doğrudan tam ekran görüntüleyici | app.js |
| 8 | Siyah, çerçevesiz tam ekran | polish.css, reference-media.css |
| 9 | Oranı bozmayan contain gösterimi | photo-gestures.js, video-player.js |
| 10 | Küçük geri, gönderen/tarih ve indirme | app.js, reference-media.css |
| 11 | Aynı sohbetin eski fotoğraf/video metaverilerini otomatik ekleyip sağa–sola gezinme | extendChatPhotos, album-viewer.js |
| 12 | Çift dokunma, iki parmak yakınlaştırma ve sürükleme | photo-gestures.js |
| 13 | Oynat/duraklat, süre, zaman çizgisi ve hız | video-player.js |
| 14 | Dokunmayla ve zamanlayıcıyla gizlenen video kontrolleri | video-player.js |
| 15 | Açık medyaya doğrudan şifreli cevap ve hızlı tepkiler | app.js viewer-send/viewer-react |
| 16 | Görüntüleyici kapanınca aynı sohbet konumu | app.js, virtual-list.js |
| 17 | Geçişte/kapatmada önceki oynatıcıyı ve URL'leri bırakma | album-viewer.js, video-player.js |
| 18 | Dikey hikâye kapakları, küçük avatar ve isim | stories.js, polish.css |
| 19 | Görüldü/görülmedi ve parçalı halkalar | stories.js |
| 20 | Tam ekran, çerçevesiz hikâye | stories.js, reference-media.css |
| 21 | İnce ilerleme, kişi ve zaman üst bilgisi | stories.js |
| 22 | Yatay fotoğrafı kesmeden siyah alanda gösterme | reference-media.css |
| 23 | Önceki/sonraki hikâye ve kişi hareketleri | stories.js |
| 24 | Basılı tutma sırasında duraklatma | stories.js |
| 25 | Küçük cevap kutusu, hızlı tepki ve beğeni | stories.js |
| 26 | Cevap/klavye etkileşiminde hikâyeyi duraklatma | stories.js |
| 27 | Sonraki tek hikâyenin sınırlı şifreli ön yüklemesi | stories.js |
| 28 | Android 13+ sistem fotoğraf seçicisi; eski Android/desteklenmeyen sağlayıcıda belge seçici geri dönüşü | MainActivity.java |
| 29 | Fotoğraf/video küçük resimleri, video süreleri, yerel albüm seçimi | MainActivity.java, attachment-menu.js |
| 30 | Siyah alanda büyük, oranı korunan düzenleme önizlemesi | media-editor.js, reference-media.css |
| 31 | Hikâyede doğrudan müzik, kırpma, çıkartma, yazı ve çizim araçları | stories.js, media-editor.js, story-music.js |
| 32 | Başlangıçta kapalı, yalnızca seçilen araç paneli | media-editor.js |
| 33 | Gerçek filtre küçük resimleri ve orijinal seçenek; yukarı sürükleme/küçük okla açma | media-editor.js, stories.js |
| 34 | Küçük açıklama, hedef kitle ve belirgin yuvarlak paylaş | stories.js, reference-media.css |
| 35 | Dört seçenekli hedef kitle alt paneli | stories.js |
| 36 | Kişi arama/seçimlerini hedef kitle panelinde tutma | stories.js |
| 37 | 6/12/24/48 saat seçenekleri | stories.js |
| 38 | İptalde orijinali koruma; değişmemiş fotoğraf ve videoda aynı File ile kodlamasız gönderim | media-editor.js |
| 39 | Mikrofon izni/bırakma/iptal/tekrar deneme, kilitleme, ön dinleme ve açık gönderme | composer-action.js, voice-recorder.js, app.js |
| 40 | Ortalanmış kişi adı, ayrı yuvarlak kontroller, siyah dock yok | reference-media.css |
| 41 | Arama kontrolleri 10 saniye/dokunmayla gizlenir; dokunmayla döner | call-chat-fixes.js, app.js |
| 42 | Küçük kamera tam kadraj, sürüklenebilir | call-chat-fixes.js, polish.css |
| 43 | Alttayken takip, geçmiş okunurken konum koruma; medya boyutu değişince de koruma | virtual-list.js, app.js |
| 44 | Alıntıdan asıl mesaja gidip mesaja dokunarak cevap konumuna dönme | app.js |
| 45 | Yukarı kaydırırken kilitli tek istekle otomatik geçmiş; eski-yükle düğmesi yok | app.js |
| 46 | Sağlayıcının dosya boyutu/sütun hatası giderildi; gerçek >50 MiB kameraya orijinali koruyan açık hazırlama akışı | FSFileProvider.java, camera-photo.js, app.js |
| 47 | Emoji dokunuşunda yazma odağını/klavyeyi koruma | app.js |
| 48 | Seçim varken normal kaydırma; yalnızca bilinçli basılı sürüklemeyle aralık seçimi | app.js, reaction-gestures.js |
| 49 | Kullanılmayan wrapper/import temizliği, eski arama CSS kurallarının birleştirilmesi, hidden ve müzik/düzenleme çakışmalarının giderilmesi | aşağıdaki denetim |

## Araç ayrıntıları

Fotoğrafta kırpma oranı, 90° döndürme, önizlemeyi sürükleme/iki parmak yakınlaştırma, filtre ve gerçek küçük resimleri, parlaklık/kontrast/doygunluk, renkli/boyutlandırılabilir ve taşınabilir yazı, taşınabilir/boyutlandırılabilir çıkartmalar, renk/kalınlık seçilen çizim, geri al/çizimleri temizle bulunur. Videoda desteklenen yerel kesme/kalite işlemi ve orijinali kodlamadan gönderme korunur. Hikâye müziği yerel ses dosyasından seçilir; dinleme, bölüm, ses düzeyleri, değiştirme/kaldırma bulunur. Ticari bir müzik kataloğu bağlandığı iddia edilmez.

## Kamera sınırı

Sunucu sınırı 50 MiB olarak korunur. Normal kamera fotoğrafı yeniden kodlanmaz. Gerçek büyük kamera dosyasında kullanıcı önce orijinal çözünürlükte PNG kopyayı seçebilir; bu, çözülen görüntü piksellerini korur. Bellek güvenliği için bu yol en fazla 32 megapiksel işler. PNG de sınıra inmiyorsa HD JPEG (en uzun kenar 4096, JPEG kalite 1) ancak açık seçimle hazırlanır. Orijinal dosya değiştirilmez; kalite/çözünürlük sessizce düşürülmez. Desteklenmeyen veya çok büyük dosya başarı gibi gösterilmez.

## Gerçek doğrulama ve kalan kabul

- Önceki Native19 CI: 116/118 grup geçti. İki başarısızlık: eski hata metni beklentisi ve manuel yukarı kaydırmayı bozan alt-takip ölçümü; ikisi de düzeltildi. Testler devre dışı bırakılmadı.
- Son yerel çalışmada 833/833 Node testi, 62/62 gerçek API/şifreli mesajlaşma DOM senaryosu ve 14 kaynak-kimliği testi geçti; yeni Chromium kamera/arama kabulü zorunlu CI'ye eklendi.
- Tarayıcı testleri gerçek Android mikrofonu, işletim sistemi klavyesi veya iki cihazlı görüşme kabulünün yerini tutmaz.
- Kamera hazırlama, eski medya gezinme, cevap yönlendirmesi, yetkisiz/tek-görüntülemelik engelleri ve tekrarlı gönderme koruması için regresyonlar bulunur.

## Proje temizliği

95 JavaScript modülü sözdizimi/ithalat analizi, 145 Python modülü sözdizimi ve aynı kapsamda yeniden tanım taramasından geçirildi. Kullanılmayan sendRecentPhoto ara fonksiyonu ve üç kullanılmayan import kaldırıldı; güvenlik testi gerçek kullanılan sendRecentPhotos girişini kontrol eder. Eski arama adı/dock stilleri sekiz eski kuraldan tek sahibine toplandı. hidden özelliğinin bileşen display kurallarıyla ezilmesi merkezî olarak engellendi. Çıkartma için eski iç içe aç/kapa yolu kaldırılıp ayrı araç paneli kullanıldı. Müzik işleminin geçici düzenleme durumunu oturum kapanması sanarak kalıcı iptal etmesi giderildi. Çalışan şifreleme, kurtarma, hesap/PIN, çağrı taşıma ve canlı veritabanı kodları toplu silinmedi.

## Yayın

Paket com.fs.mesajlasma, sürüm kodu 19, mevcut gm-release / fs-release-signing. Önceki gerçek Native18 APK özeti ve aynı sertifika karşılaştırması zorunlu. Yeni anahtar yok. Canlı veritabanı/şema değişikliği yok. Geri dönüş, Native18 kaynaklarının daha yüksek sürüm koduyla aynı anahtarla derlenmesidir; uygulama veya kullanıcı verisi silinmez.
