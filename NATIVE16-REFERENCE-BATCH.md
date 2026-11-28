# Native16 toplu referans uygulaması

Tek aday sürüm: com.fs.mesajlasma, versionCode 16, versionName 34.32. Önceki teslim Native15 ve kalıcı gm-release sertifikası korunur. Bu çalışma canlı veritabanına veya anahtarlara müdahale etmez.

## Uygulanan toplu farklar

- Görsel düzenleyici siyah tam ekran; hikâye araçları kapalı başlar ve tek tek açılır/kapanır. Orijinal dosya yolu yeniden kodlama yapmaz. Kısa pencereler ekran kenarına oturur, formlar ve profil görselleri tam ekran olur. Mesaja bağlı menü ve görüntüleyici konumları ayrı korunur.
- Galeri/kamera seçiminden sonra gerçek yerel fotoğraf/video önizlemeleri sırayı ve dosya kimliğini korur. Silme, dosya değiştirme ve oturum temizleme geçici adresleri iptal eder.
- Hikâye kartları dikey kapak düzenine geçer. Yeni kapak, orijinal medyadan ayrı küçük bir önizlemedir ve mevcut kimliği doğrulanmış alıcı zarfının içinde şifrelenir. Eski sunucunun 2048 karakter sınırını aşmaz. Liste en fazla üç eşzamanlı ve on iki kapak isteği yapar; bu işler tam medyayı indirmez veya görüntülendi kaydı oluşturmaz. Kapak gelince basılmakta olan düğme değiştirilmez. Kilitte önizleme düğümleri temizlenir.
- Geniş tepki seçici mesaja bağlı kalır, görünür ekran sınırları içinde yerleşir ve kaydırmayla sayfalanır. Aynı sorgu yeniden taranmaz. Kapanmış seçici ve eski sohbet işlemleri yeni ekrana uygulanmaz.
- Arama kaydı menüsünde aynı türde tekrar arama ve kullanıcının açıkça seçtiği 1–5 yıldız değerlendirmesi vardır. Puan yalnız şifreli cihaz çalışma alanında tutulur; sağlayıcıya gönderilmiş bir değerlendirme gibi sunulmaz. Kaydetme başarısızsa önceki değer korunur.
- Fotoğraf yanıtlarında küçük şifreli önizleme gösterilir; tek görüntülemelik, gizli ve bekleyen dosyalardan önizleme üretilmez.
- Küçük görüşme alanları contain/center kullanır. Yazısız vektör kamera/orbit görseli gerçek ilk uzak kareye kadar görünür, ardından kalkar. Kamera kapalı durumu ile bağlantı hazırlığı ayrılır. Kamera değiştirme/yeniden açma sırasında da hareket odaklı video ipucu korunur.
- Native16 ikon, hesap makinesi basılma geri bildirimi, turuncu kenar efektlerini kaldırma, altı tema ve gerçekçi kurgu avatarlar da aynı adayda kalır.

## 153 maddelik kapsamın izlenmesi

REFERENCE-CHECKLIST-153.md maddelerin tek tek kabul listesidir. A–B: stories.js ve hikâye regresyonları. C–F: mevcut sanal mesaj listesi, seçim/alıntı/menü/tepki modülleri ve ilgili gerçek tarayıcı regresyonları. G: arama kartı ve menüsü. H: lisanslı emoji kataloğu/karakter oynatımı. I–J: hazırlama, kalıcı şifreli aktarım, editör, albüm, fotoğraf/video ve tek görüntüleme modülleri. K: ortak görünüm, kaynak/anahtar koruma ve sürüm kapıları. L: call-prelude.js ve call-chat-fixes.js.

Kod kapsamı otomatik olarak fiziksel kabul sayılmaz. Kontrol listesi bu nedenle koşulsuz işaretlenmedi.

## Gerçek doğrulama

- İlk tam JavaScript turunda 825 kontrolden biri eski izole tepki seçici test ortamında başarısızdı; sorun giderildi. Ardından 825/825 geçti. Son fotoğraf-alıntı kontrolü de eklenerek 826/826 tam JavaScript testi geçti. Kamera akışı değiştirme/sohbete dönüş ve yeni UI için son gerçek tarayıcı kontrolleri de ayrıca çalıştırıldı.
- 12 ilgili gerçek Chromium tarayıcı paketi geçti: reference batch, media editor, stories, message context, message selection, picker, reactions, call extras, photo viewer, call screen, PIP ve delete. Son değişen akışlar ayrıca beş paketle yeniden kontrol edildi; hepsi geçti. Tam ekran formun önceki CircleCI hatası dört farklı boyuttaki gerçek tarayıcı kontrolünde düzeltildi.
- 881/881 eski ve 2876/2876 ek WebP varlığı doğrulandı.
- Tam CircleCI regresyonu, Android derlemesi ve imzalama henüz bu toplu değişiklik için bekliyor. Başarısız testler kapatılmıyor.

## Açık sınırlar

Eski hikâyelerde kapak verisi yoksa avatar/kapak zemini kullanılır; bu görseli elde etmek için tüm eski dosyalar gizlice indirilmez. Tam hikâye açılınca asıl medya her zamanki yetkili ve şifreli yoldan gelir. Zarf bütçesine sığmayan yeni kapak da güvenli biçimde atlanır; asıl medya korunur.

Mevcut gizlilik tercihi fotoğrafları bulanık açmayı istiyorsa açık netleştirme davranışı korunur. Düzenlenmiş görselin mevcut dışa aktarma sınırları korunur; orijinali kullan/sade gönderim kaynak dosyayı değiştirmez. 885 gerçek animasyonlu emoji desteği, bütün Unicode kataloğunun animasyonlu olduğu anlamına gelmez.

Gerçek telefon kare akıcılığı, iki cihazlı ses/görüntü kalitesi, Bluetooth, kamera donanımı, arka plan ve canlı sağlayıcı doğrulaması fiziksel test bekler. Bu rapor sıfır donma, birebir tüm piksel eşitliği veya tüm sağlayıcılarda mutlak silinme garantisi vermez. Canlı yönetici girişi ve bekleyen sunucu geçişi bu UI çalışmasıyla otomatik etkinleştirilmez.

Son kaynak kontrolü: profil görseli de çerçevesiz tam ekrana geçti; araçları gizleme/gösterme, gerçek çoklu dokunma, yakınlaştırma ve yatay ekran testi geçti. Doğrudan çağrı akışı bağlama, uzak/yerel görüntüleri değiştirme ve sohbet ekranına dönüşte ilk-kare görselinin güncellenmesi de gerçek Chromium ve sentetik kamera akışlarıyla geçti. Bunlar gerçek iki telefonlu çağrı testi değildir.
