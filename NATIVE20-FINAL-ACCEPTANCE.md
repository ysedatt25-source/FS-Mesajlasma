# Native20 — son kapsam ve yayın kabulü

Kullanıcının son talimatı: çağrı bildirimleri, önceki Native20 düzeltmeleri, on iki kullanılabilirlik önerisi ve Kayıtlı Mesajlar değişikliği birlikte yayımlanacak. Yayın bekletmesi yoktur. Başarısız testleri kapatmak, yeni APK imzalama anahtarı oluşturmak veya kullanıcı verilerini temizlemek yetkilendirilmemiştir.

## Kayıtlı Mesajlar

- Büyük özet kartları kaldırıldı; gerçek sohbet renderMessage çizimi, saat/teslim bilgisi, tarih ayracı, fotoğraf/video önizlemesi, ses oynatıcı ve belge görünümü kullanılır.
- Kaynak sohbet, gönderen ve varsa etiket küçük bir satırda gösterilir. Mesaja git/etiket işlemleri menüdedir; her mesaj altında üç büyük düğme yoktur.
- Basılı tutma, tekli/çoklu seçim, geri sürükleyerek seçim daraltma ve seçim sırasında normal kaydırma ayrı davranır. Sohbetle aynı seçim işaretleri ve işlem çubuğu kullanılır.
- Silme onayı üç anlamı açıkça ayırır: kayıttan kaldır yalnızca yer imini kaldırır; kendimden sil kendi hesabını; herkesten sil yetki varsa asıl sohbeti de etkiler. Karma sohbet/grup seçimi için yetki ayrı doğrulanır. Kişisel silme istekleri 200'lük gruplara ayrılır; kısmi başarıda tamamlanan istekler tekrar gönderilmez.
- Asıl mesaja dönüşte önbellekteki kayıt körlemesine yeniden sohbete eklenmez; güncel sohbet geçmişi yüklenir ve gerçek hedefe odaklanılır. Silinmiş/gizlenmiş kayıt geri getirilmez.
- Arama/sohbet filtresi/etiket korunur. Şifre çözme altı eşzamanlı iş ile sınırlıdır; büyük listelerde VirtualMessages kullanılır. Yeniden çizimde ses düğümleri korunur. Sayfadan ayrılınca observer/listener/virtual-list temizlenir.
- Medya yolları görüntülenmez, dosyalarda yalnızca güvenli dosya adı kullanılır. Tek görüntülemelik medya ve sinyal kayıtları bu görünümden dışlanır.
- Geri düğmesi gerçekten gelinen ana ekran/profil/sohbete döner.

## On iki önerinin karşılığı

| Madde | Yapılan / korunan çalışma | Doğrulama sınırı |
|---|---|---|
| Ortak tasarım | Kayıtlı mesajlar gerçek sohbet renderer ve stillerini kullanır; mevcut tema/ikon sistemi korunur. | Yeni dar ekran tarayıcı testi zorunlu. |
| Çerçeveleri kaldırma | Native20 durum/medya tam ekran düzeni korunur; kayıtlı mesaj kartları kaldırıldı. | Önceki kapsamın tarayıcı kapısı geçti; son kapsam yeniden çalışır. |
| Gereksiz seçenekler | Mesaj altı düğmeler menüye taşındı; artık kullanılmayan saved-original/unsave ekran handler'ları kaldırıldı. | İşlevsel DOM testleri. |
| Ses kaydı | Mevcut izin/kilit/iptal/duraklatma/dinleme/gönderme mantığı korunup ilgili testler tekrar çalıştırıldı. | Yerelde 25 öncelikli kayıt/composer/scroll testi geçti; gerçek mikrofon/telefon testi yapılmadı. |
| Ortak medya akışı | Mevcut ortak medya editörü ve orijinal dosya koruması kullanılır; kayıtlılarda da aynı önizleme/görüntüleyici kullanılır. | Önceki tam regresyondaki medya testleri geçti; yeniden kapıya dahil. |
| Ölçülü ön yükleme | Mevcut byte/count sınırlı medya/thumbnail cache'leri korunur; kayıtlılarda görünür pencere yüklenir. | Gerçek pil/cihaz RAM ölçümü yapılmadı. |
| Sohbet konumu | Mevcut sohbet anchor/followLatest davranışı korunur; kayıtlı seçimi normal kaydırmayı bozmadan çalışır. | Otomatik scroll testleri; telefon kabulü bekliyor. |
| Arama sadeliği | Native20 bildirim ve menü düzeni, 10 saniyelik kontrol gizleme, Bluetooth yönlendirmesi korunur. | Çağrı kapsamı tam regresyon ve Android derlemesinden geçti; iki telefon testi yapılmadı. |
| Anlaşılır hata | Teknik 404 mesajı sadeleştirildi; kayıtlı yüklemede görünür durum ve tekrar deneme vardır. | Hata/iptal testleri; olmayan başarı mesajı üretilmez. |
| Sunucu uyumluluğu | E-posta/yeni kayıt/kurtarma için sağlık feature kontrolü; yeni native çağrı işlemleri yalnızca sunucu native-call-notifications-v1 bildirirse etkinleşir. | Eski sunucuya yanlış yeni işlem gönderilmez; canlı geçiş hâlâ gereklidir. |
| Güvenli temizlik | Eski kart handler'ları ve tekrarlı çizim kaldırıldı; anahtar/şifreli geçmiş uyumluluk kodu silinmedi. | Anahtar koruma ve kurtarma regresyonları. |
| Sabit kabul testi | Aşağıdaki telefon kontrol listesi yayın kabulüne eklendi. | Yapılmayan fiziksel testler başarılı sayılmaz. |

## Yerel sonuçlar

- 845 JavaScript testi geçti.
- 65 gerçek API/WebSocket/şifreleme/uygulama DOM senaryosu geçti. Bunlara kayıtlı mesajların gerçek çizimi, etiket/orijinale dönüş, yer imi kaldırma, herkesten silme ve kişisel silme dahildir.
- 14 kaynak/derleme kimliği testi geçti.
- Kayıtlı mesajlar için ayrıca 280/320/390 piksel ve yatay ekran, 250 kayıtla sanallaştırma, seçim sırasında kaydırma tarayıcı testi eklendi. Bu test yerelde başarılı sayılmaz; tam CircleCI kapısında çalışmalıdır.
- Çağrı kapsamının önceki commit'i 3d1d208ad121576caab8f39bfe3bd41c9cc9a25e tam regresyon ve Android derlemesini geçti. Son Saved/UX kapsamı için bu sonuç yeniden kullanılarak yayın yapılmaz; yeni commit tam kapıdan geçmelidir.

## Fiziksel telefon kabulü — henüz yapılmadı

1. Mevcut uygulamanın üzerine kurulum; hesap/PIN/sohbet/anahtarların korunması.
2. Yeni kayıt ve eski hesap girişi; mevcut şifreyle e-posta kaydı; yetkilendirilmiş cihazda süreli kod ve şifre yenileme.
3. Ses kaydı izin verme/ret/yeniden deneme, basılı tutma, kilitleme, sola iptal, duraklatma, dinleme ve gönderme.
4. Galeri/kamera/belge; fotoğraf/video kaydırma ve orijinal kalite; büyük kamera dosyasının açık seçimli işlenmesi.
5. Kayıtlı mesajlarda medya/ses açma, arama, tekli/çoklu seçim ve üç silme kapsamı.
6. Durum ekleme, düzenleme, süre/alıcı seçimi, tam ekran izleme ve süresi dolma.
7. İki telefonda gelen/giden çağrı; açık/kilitli/arka plan durumlarında ad/fotoğraf gizliliği ve bildirim eylemleri.
8. Çağrı iptal/ret/meşgul/cevapsız; eski bildirimin yeni çağrıyı etkilememesi.
9. Görüşme sırasında aramaya dönüş, kapatma, kulaklık/Bluetooth/hoparlör ve mikrofon/kamera geçişi.
10. Küçük video çerçevesi, klavye, 10 saniye kontrol gizlenmesi ve ekran paylaşımı.
11. Zayıf ağ, bağlantı gidip gelmesi, yükleme/indirme devamı; yinelenen mesaj/çağrı bildirimi olmaması.
12. Koyu/açık tema ve dar/yatay ekran; uygulama kapatılıp açılınca akışın korunması.

## Yayın şartları

Tüm zorunlu testler ve Android derlemesi geçmeli. Main'e birleştirildikten sonra kalıcı gm-release anahtarıyla imzalanmalı; önceki Native19 gerçek APK sertifikasıyla SHA256 eşleşmeli. FS servisi aynı doğrulanmış kaynağa geçirilmeli; önceki belgelerdeki tutarlı SQLite yedeği/deployment geri dönüş planı uygulanmalı. Diğer proje/veritabanları değiştirilmeyecek. APK doğrudan GET ile indirilip imza, paket/sürüm ve SHA256 doğrulanmadan son teslim yapılmayacak.
