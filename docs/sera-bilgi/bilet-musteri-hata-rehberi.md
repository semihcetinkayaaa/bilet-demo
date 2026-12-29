# Bilet sitesi — müşteri hata rehberi

Bu belge semihcetinkaya.tech bilet sitesinde müşterinin karşılaşabileceği hataları ve müşteriye ne söyleneceğini anlatır. Müşteriyle konuşan agent'lar (web sitesi widget'ı, telefon) içindir. İç sistemler, sunucular ve alarmlar burada yoktur; onlar "Bilet — ops hata runbook" belgesindedir.

## Genel kurallar: müşteriye nasıl yardım edilir

Aranan kelimeler: hata, sorun, olmuyor, çalışmıyor, yardım, destek, param çekildi mi, para kesildi, iade, kart bilgisi.

- Önce ekrandaki hata mesajını müşteriden öğren ya da ekran görüntüsünden oku. Bu belgede her hatanın sitede birebir görünen metni vardır.
- Siteye gerçek kart bilgisi girilmez: ödeme bir demo ödemesidir, karttan gerçekten para çekilmez. Müşteriden asla kart numarası, son kullanma tarihi, CVC ya da şifre isteme.
- Sipariş kodu BLT- ile başlar ve 6 karakter devam eder (ör. BLT-7K3QX9). Siparişle ilgili her soruda önce sipariş kodunu iste.
- Çözemediğin, bu belgede olmayan ya da birden fazla müşteriyi etkiliyor gibi görünen bir sorunda müşteriye destek ekibinin ilgileneceğini söyle; tahmin yürütme.

## Ödeme reddedildi (demo test kartı)

Aranan kelimeler: ödeme reddedildi, kart reddedildi, ödeme olmadı, ödeme başarısız, kartım geçmedi, param çekildi mi, para kesildi, iade, 402.

Ekranda görünen: "Ödeme reddedildi (demo test kartı)". Sipariş durumu: "Ödeme başarısız".

Neden: Numarası 0002 ile biten kart (ör. 4000 0000 0000 0002) reddedilen ödemeyi denemek için ayrılmış bir test kartıdır. Bu kartla ödeme her zaman reddedilir. Karttan para çekilmez.

Müşteriye söylenecek: Reddedilen sipariş tekrar ödenemez. Etkinlik sayfasından biletleri yeniden seçip yeni bir sipariş oluşturması ve ödeme sayfasında başarılı demo kartını (4242 4242 4242 4242, ileri bir son kullanma tarihi, herhangi 3 haneli CVC) kullanması gerekir.

## Bu sipariş artık ödenemez

Aranan kelimeler: sipariş ödenemez, ödeyemiyorum, tekrar ödeme, yeniden öde, 409.

Ekranda görünen: "Bu sipariş artık ödenemez".

Neden: Sipariş daha önce reddedildi ("Ödeme başarısız"), iptal edildi ya da bilet tükendiği için başarısız oldu. Yalnızca "Ödeme bekleniyor" durumundaki siparişler ödenebilir.

Müşteriye söylenecek: Bu sipariş kapanmıştır, para çekilmemiştir. Etkinlik sayfasından yeni bir sipariş oluşturabilir. Sipariş zaten "Ödendi" durumundaysa biletleri geçerlidir; ödeme düğmesine tekrar basması gerekmez (aynı siparişe ikinci kez ödeme alınmaz).

## Biletler tükendi / yeterli bilet kalmadı

Aranan kelimeler: tükendi, bilet kalmadı, yer yok, kontenjan, sold out, kapasite.

Ekranda görünen: "'Bilet tipi adı' biletleri tükendi" (ödeme sırasında) ya da "'Bilet tipi adı' için yeterli bilet kalmadı" (sipariş oluştururken).

Neden: Bilet tipi kontenjanı doldu. Kontenjan ödeme anında düşer: sepete eklemek bilet ayırmaz, aynı anda ödeyen başka bir müşteri son biletleri almış olabilir. Ödeme sırasında tükenirse sipariş "Ödeme başarısız" olur ve para çekilmez.

Müşteriye söylenecek: O bilet tipi için yer kalmadı. Etkinlik sayfasında başka bir bilet tipi (ör. farklı kategori) hâlâ satışta olabilir; varsa daha az adetle tekrar denemesini öner. Yeni kontenjan açılıp açılmayacağı konusunda söz verme.

## Etkinliğin satışı sona erdi

Aranan kelimeler: satış sona erdi, satış bitti, etkinlik başladı, geç kaldım, etkinlik bulunamadı.

Ekranda görünen: "Etkinliğin satışı sona erdi", "Bu etkinliğin satışı sona erdi" ya da "Etkinlik bulunamadı ya da satışı sona erdi".

Neden: Etkinlik başlama saatine ulaştı; başlamış etkinliğe bilet satılmaz. Ödeme adımında bekleyen sipariş bu durumda otomatik olarak "İptal edildi" olur ve para çekilmez.

Müşteriye söylenecek: Bu etkinliğe artık bilet alınamaz. Ana sayfadan yaklaşan diğer etkinliklere bakabilir.

## Siparişte bilet sayısı ve etkinlik sınırları

Aranan kelimeler: en fazla 10 bilet, fazla bilet almak istiyorum, 11 bilet, 15 bilet, 20 bilet, toplu alım, grup bileti, çok bilet, iki etkinlik, aynı bilet tipi, sepet, 422.

Ekranda görünebilecek mesajlar:
- "Bir siparişte en fazla 10 bilet alınabilir": toplam adet 10'u geçemez. Daha fazlası için ikinci bir sipariş oluşturulur.
- "Bir siparişte sadece tek bir etkinlik için bilet alınabilir": farklı etkinliklerin biletleri ayrı siparişlerle alınır.
- "Aynı bilet tipi birden fazla kez seçilmiş": aynı bilet tipi bir kez seçilip adedi artırılmalı.
- "Bilet tipi bulunamadı": sayfa eski kalmış olabilir; sayfayı yenileyip tekrar seçmesini söyle.

## Sipariş bulunamadı / siparişimi göremiyorum

Aranan kelimeler: sipariş bulunamadı, siparişim yok, sipariş sorgulama, sipariş kodu, biletim nerede, 404.

Ekranda görünen: "Sipariş bulunamadı".

Neden: Sipariş kodu yanlış yazılmış olabilir. Kod BLT- ile başlar, toplam 10 karakterdir; büyük-küçük harf fark etmez. 0 (sıfır) ile O harfi ve 1 ile I harfi sık karıştırılır.

Müşteriye söylenecek: "Sipariş sorgula" sayfasında kodu kontrol ederek tekrar yazsın. Kod onay e-postasında ve ödeme sonrası açılan sayfada yazar. Üye girişi yaptıysa "Hesabım → Siparişlerim" bölümünde kendi siparişlerini görebilir.

## Onay e-postası gelmedi

Aranan kelimeler: e-posta gelmedi, mail gelmedi, onay maili, bilet maili, spam, gereksiz.

Neden: Onay e-postası ödeme başarılı olduktan hemen sonra, siparişte yazılan adrese gönderilir. Gecikebilir, gereksiz (spam) klasörüne düşebilir ya da adres yanlış yazılmış olabilir. Nadiren e-posta sunucusundaki bir sorun yüzünden hiç gönderilemez.

Müşteriye söylenecek: Önce spam / gereksiz klasörüne baksın ve birkaç dakika beklesin. Sipariş kodu varsa "Sipariş sorgula" sayfasından siparişin "Ödendi" olduğunu görebilir; e-posta gelmese de bilet geçerlidir. Müşterinin e-posta adresini sohbette tekrar etme. Sorun sürerse destek ekibine iletileceğini söyle.

## Giriş yapamıyorum / şifre hatalı / hesap kilitlendi

Aranan kelimeler: giriş yapamıyorum, şifre hatalı, şifremi unuttum, hesap kilitlendi, çok fazla deneme, oturum açın, 401, 429.

Ekranda görünebilecek mesajlar:
- "E-posta adresi ya da şifre hatalı": e-posta ya da şifre yanlış. Güvenlik nedeniyle site hangisinin yanlış olduğunu söylemez.
- "Çok fazla hatalı deneme. Lütfen N dakika sonra tekrar deneyin.": art arda 5 hatalı denemeden sonra hesap 15 dakika kilitlenir. Süre dolunca kendiliğinden açılır.
- "Oturum açmanız gerekiyor": oturum süresi dolmuş (oturum 30 gün geçerlidir); tekrar giriş yapmalı.
- "Bu e-posta adresiyle zaten bir hesap var. Giriş yapmayı deneyin.": kayıt yerine giriş yapmalı.

Müşteriye söylenecek: Üyelik bilet almak için zorunlu değildir; üye olmadan da bilet alınabilir. Kilit süresini beklemesini öner. Müşteriden şifresini asla isteme.

## Site açılmıyor / bilet sistemine ulaşılamıyor

Aranan kelimeler: site açılmıyor, sayfa yüklenmiyor, ulaşılamıyor, beklenmeyen hata, sistem hatası, 500, 503, çöktü.

Ekranda görünebilecek mesajlar: "Bilet sistemine şu an ulaşılamıyor. Lütfen biraz sonra tekrar deneyin.", "Bilet sistemine şu an ulaşılamıyor olabilir" ya da "Beklenmeyen bir hata oluştu."

Neden: Sitenin arka tarafında geçici bir sorun var. Bu, müşterinin cihazından ya da internetinden kaynaklanmaz.

Müşteriye söylenecek: Geçici bir sorun olduğunu, ekibin bilgilendirildiğini söyle; birkaç dakika sonra sayfayı yenileyerek tekrar denemesini öner. Ödeme sırasında olduysa önce "Sipariş sorgula" sayfasıyla siparişin durumuna baksın: "Ödendi" ise tekrar ödemesin; "Ödeme bekleniyor" ise aynı sipariş güvenle tekrar ödenebilir, iki kez para alınmaz.

## Ödeme bekleniyor durumunda kalan sipariş

Aranan kelimeler: ödeme bekleniyor, sipariş askıda, ödeme tamamlanmadı, yarıda kaldı, takıldı.

Neden: Sipariş oluşturuldu ama ödeme adımı tamamlanmadı (sayfa kapandı, bağlantı koptu ya da ödeme düğmesine basılmadı).

Müşteriye söylenecek: Sipariş sayfasından ödemeyi tamamlayabilir; bekleyen siparişte para çekilmemiştir. Bilet, ödeme tamamlanana kadar ayrılmaz: bu sırada biletler tükenebilir. Etkinlik başlarsa bekleyen sipariş otomatik iptal olur.
