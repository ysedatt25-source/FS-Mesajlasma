# Native20 — yayın bekletiliyor

Önceki yayın bekletme talimatı, kullanıcının çağrı bildirimlerini de ekleyerek tam yayın yapılmasını isteyen son talimatıyla kaldırıldı. Başarılı tam regresyon/derleme ve mevcut anahtar doğrulaması hâlâ yayın şartıdır. Güncel kapsam NATIVE20-CALL-NOTIFICATIONS.md dosyasındadır.

Kaynak: Native19 / 06b42314b0e0e6aad0c529690e0092d01abc0b6a üzerine Native20-unpublished.patch.gz. CircleCI aynı kaynak zincirini ve güncellenmiş FS-FINAL-SHA256.txt manifestini doğrular. Başarısız hiçbir test devre dışı bırakılmadı.

## Değişiklikler

- Yeni kayıt için e-posta sunucuda ve istemcide zorunlu; mevcut hesaplar e-posta olmadan normal giriş yapabilir.
- Mevcut şifreyle e-posta kaydı ve cihaz kurtarma yetkilendirmesi; SMTP gerektirmez. Kaydedilen adres posta kutusu sahipliği doğrulanmış gibi işaretlenmez.
- Kurtarma kodu için telefon/e-posta eşleşmesine ek olarak önceden yetkilendirilmiş cihazın çıkarılamayan ECDSA anahtarıyla 120 saniyelik sunucu challenge imzası gerekir. Kod 10 dakika/tek kullanım; istek hız sınırları, no-store yanıtları, parola değişiminde oturum iptali. Bilinmeyen hesap challenge yanıtı hesap varlığını açıklamaz.
- APK kalıcı imzalama anahtarı ve mesaj şifreleme kimliği değiştirilmez. Yeni cihaz kurtarma anahtarı yalnızca hesap kurtarma imzası içindir; APK anahtarı değildir.
- Profilde iki manuel anahtar yedeği düğmesi, mesajdaki eski anahtar düğmesi ve bunların uygulama ekranları/handler/importları kaldırıldı. Depodaki şifreli anahtarlar, otomatik kimlik mekanizması ve mevcut yedek uyumluluğu korunur.
- Durum izleme/paylaşım için ayrı tam ekran yerleşim; premium profil/modal stillerinden ayrılır. Eski composer override blokları kaldırıldı.
- Durum sahibinin yönetim işlemleri üst menüye taşındı. Kompakt başlık/progress ve cevap alanı; fotoğraf/video oranı korunur.
- Paylaşım araçları tek üst satırda gerçek SVG ikonlar; medya seçme açıklama satırında, seçilen medyada alt kamera/kolaj şeridi görünmez. Filtreler için yukarı kaydırma, kompakt açıklama/alıcı/gönder alanı korunur.
- Durumlar için en fazla iki şifreli medya kaydı bellekte tutulur. Her açılışta güncel yetkilendirme alınır. Kilitleme/hesap temizliğinde cache boşalır; süresi dolan öğeler çıkarılır. Asıl medya yeniden sıkıştırılmaz.
- Mevcut adaptif 1080p/30fps tercihli WebRTC, ses önceliği ve ICE yeniden bağlanma davranışı korunur; sabit yüksek bitrate zorlanmaz.
- Sürüm kodu 20 hazırlandı. Gelecekteki imzalama önceki gerçek Native19 APK SHA256/cert karşılaştırmasını gerektirir; bu dalda imzalama çalışmaz.

## Doğrulama

- Yerel JavaScript: 837/837 geçti.
- Gerçek API/WebSocket/şifreleme/DOM: 62 senaryo geçti.
- Kaynak/derleme kimliği: 14/14 geçti.
- Yeni kurtarma imzası, yanlış cihaz, challenge tekrar kullanımı, tek kullanımlık kod, oturum iptali ve değişmeyen mesaj anahtarı doğrulandı.
- Yerel Chromium, ortamın socket kısıtı nedeniyle başlatılamadı; görsel test başarılı sayılmadı. Tam görsel/regresyon kapısı CircleCI'de zorunludur.
- Fiziksel Android, iki telefonla ses/video kalitesi ve gecikme testi yapılmadı. Donma/kesilme olmayacağına dair garanti verilmez.

## Yayın öncesi kalan kapı

CircleCI'nin tamamının geçmesi, ek kullanıcı taleplerinin işlenmesi, canlı sunucunun aynı kaynağa veri kaybı olmadan geçirilmesi ve fiziksel cihaz kabulü. Bu not bir yayın/teslim başarı bildirimi değildir.

## Geri dönüş planı (henüz uygulanmadı)

1. Yalnızca FS servisinin etkin deployment/start command bilgisini ve mevcut /data volume bağını kaydet; diğer projelere dokunma.
2. Yayın öncesinde çevrimiçi SQLite backup API ile tutarlı geçici yedek al; integrity_check ve tablo sayımlarını doğrula. Yedek oluşturma başarısızsa geçişi durdur.
3. Yeni kaynakta yalnızca recovery_devices tablosu eklenir; kullanıcı/mesaj/anahtar tablolarına veri taşıma veya silme uygulanmaz. Aynı /data yolu korunur.
4. Yeni API/health, mevcut hesap girişi ve şifreli mesaj erişimi başarısızsa önceki deployment komutuna dön. Eski sunucu ek tabloyu kullanmaz; yeni veritabanını eski yedekle otomatik değiştirme, yeni mesajları kaybettirme.
5. Tutarlı yedek yalnızca gerçek bozulma ve ayrıca değerlendirilmiş veri geri yükleme kararı için kullanılır. Kabul sonrası geçici yedek kaldırılır; kalıcı ek yedekleme politikası oluşturulmaz.
