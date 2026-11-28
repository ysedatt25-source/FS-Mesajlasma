# FS Mesajlaşma

Android paket kimliği: `com.fs.mesajlasma`. Kalıcı APK imzası korunur; yeni imzalama anahtarı üretilmez.

## Güncel aday: 34.32 Native16

Üç referans videonun 151 maddelik dökümü ve iki ek görüntülü arama talebi tek geliştirme adayında birleştirildi. **Native16 nihai APK henüz yayımlanmadı.** Tam CircleCI regresyonu, Android derlemesi ve aynı sertifikayla imzalama kapıları geçmeden sürüm tamamlanmış sayılmaz.

- [153 maddelik kabul listesi](REFERENCE-CHECKLIST-153.md)
- [Toplu değişiklikler, gerçek test kanıtı ve sınırlar](NATIVE16-REFERENCE-BATCH.md)
- [Geliştirme ve inceleme kaydı](https://github.com/ysedatt25-source/FS-Mesajlasma/pull/5)
- [CircleCI](https://app.circleci.com/pipelines/github/ysedatt25-source/FS-Mesajlasma)

Kaynak, `FS-Native16-Verified-Source.zip` tabanı ve `Native16-reference-ui.patch.gz` birlikte değerlendirilerek elde edilir. ZIP tek başına son değişikliklerin tamamını içermez. CircleCI her iki kaynağın SHA256 değerini denetler, yamayı otomatik uygular ve birleşik tam dosya manifestini doğrular. Bütün testler zorunludur; derleme ve imzalama aynı doğrulanmış kaynak kimliğine bağlıdır.

Yerel son toplu doğrulama: 826/826 JavaScript testi geçti. İlgili gerçek Chromium medya, hikâye, seçim, menü, tepki, görüşme ve profil yakınlaştırma paketleri geçti. Bunlar gerçek iki Android telefon arasında arama kalitesi veya fiziksel kare akıcılığı testi değildir.

## Önceki imzalı cihaz testi adayı

[34.32 Native15 imzalı APK](https://output.circle-artifacts.com/output/job/70e2a823-f229-468f-b98e-cb5df9363259/artifacts/0/signed-device-test-candidate/FS-Mesajlasma-34.32-Native15-imzali.apk)

Kalıcı sertifika SHA256: `9c2daf267765845ed6ffa497d8f592ac23f336c17e54383f9a2fa9bbbaf341b4`.

Native16 imzalayıcısı önceki gerçek APK'yı indirir, sertifikaları ve paket kimliğini karşılaştırır; sürüm kodunun 15'ten 16'ya yükselmesini zorunlu tutar. İmzalama yalnız ana dalda mevcut CircleCI imzalama bağlamıyla yapılır.

## Canlı ortam ve açık doğrulamalar

Bu aday canlı veritabanını, kullanıcı hesaplarını veya mevcut şifreleme anahtarlarını değiştirmez. Canlı yönetici girişi ve bekleyen sunucu geçişi otomatik etkinleştirilmiş değildir. Fiziksel Android, iki cihazlı ses/görüntü, Bluetooth ve arka plan doğrulamaları ayrıca raporlanır. Yeni kapak verisi olmayan eski hikâyelerde güvenli kapak/avatara dönüş vardır. Tüm Unicode emojilerinin animasyonlu olduğu veya sağlayıcıların tüm yedeklerinde mutlak silinme sağlandığı iddia edilmez.
