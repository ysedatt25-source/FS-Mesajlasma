# Native20 — çağrı bildirimi güncellemesi

Son kullanıcı talimatı yayın bekletmesini kaldırdı; yeni kapsam tamamlanıp tüm zorunlu kontroller geçtikten sonra aynı kalıcı anahtarla yayın isteniyor. Bu dal henüz bir yayın değildir.

## Kapsam

- Native CallStyle gelen/giden/devam eden arama yüzeyleri, kişi bilgisi, sesli/görüntülü tür, süre ve kapatma.
- Gelen kişi bilgisi FCM'den alınmaz; oturum/binding doğrulanan API'den alınır. FCM yalnızca uyandırma taşır. Kilit ekranı public notification sürümü kimlik göstermez; tam ekran kişi bilgisi de kilitliyken gizlidir.
- Mevcut POST_NOTIFICATIONS/tam ekran izin ekranları, zil kanalları, sessize alma, müsaitlik ve Bluetooth yönlendirmesi korunur.
- Bildirimden yanıtlama yalnızca geçerli çağrıya bağlı tek seferlik istekle, cihaz/PIN güvenli girişinden sonra mevcut cevaplama akışına gider. Mikrofon/kamera izni atlanmaz.
- Devam eden çağrıyı kapatma HTTP endpoint'i oturum, katılımcı ve güncel callId kontrol eder. Eski bildirim yeni çağrıyı kapatamaz.
- Cevapsız çağrı bilgisi yetkili API'den gelir; kabul edilmiş, reddedilmiş, silinmiş, engellenmiş ve sessize alınmış kayıtlar bildirim oluşturmaz. Bildirim açılınca güvenli girişten sonra ilgili sohbet ve aynı türde geri arama işlemi sunulur.
- Giden çağrı aşamaları ve yeniden bağlantı bildirimde güncellenir. Çalıyor durumu karşı cihazın bildirim makbuzuna dayanır; fiziksel sesin duyulduğu garanti edilmez.
- Terminal çağrı push güncellemeleri yüksek öncelikli, kısa ömürlü ve birleştirilmiştir. Mevcut stale/snapshot/duplicate korumaları korunur. Görüşme bittiğinde veya hesap değiştiğinde bildirimler temizlenir.
- Native20'nin tek başarısız regresyonu olan durum menüsü testi, menüyü kullanıcı gibi açarak işlem yapacak şekilde düzeltildi. Hiçbir başarısız test kapatılmadı.

## Gerçek doğrulama

- Yerel JavaScript: 838/838 geçti (tüm emoji arşivleri gerçek önceki imzalı APK SHA256 doğrulanarak geri yüklendi).
- Gerçek API/WebSocket/şifreleme/DOM: 62 senaryo geçti.
- Yeni çağrı endpoint/kimlik/missed/sessize alma/katılımcı/stale kontrolleri ve terminal push testleri geçti.
- Kaynak kimliği testleri: 14/14 geçti. Kaynak manifesti günceldir.
- Tam tarayıcı, JVM ve Android derlemesi CircleCI'de zorunlu kontrol altındadır. Fiziksel cihaz ve iki telefonlu bildirim/arama kabul testleri yapılmadı; bunlar başarılı gösterilmez.

## Yayın

Native20-unpublished.patch.gz üzerine Native20-call-notifications.patch.gz uygulanır. Önceki kalıcı gm-release sertifikası korunur ve gerçek Native19 imzalı APK ile karşılaştırılır. CI tam geçmeden ana dala birleştirme/imzalama yoktur. Canlı sunucuya geçmeden önce önceki nottaki yalnızca FS veritabanını kapsayan tutarlı yedek ve deployment geri dönüş planı uygulanır; başka projelere dokunulmaz.
