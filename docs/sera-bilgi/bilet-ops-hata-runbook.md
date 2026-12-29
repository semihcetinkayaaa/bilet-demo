# Bilet sitesi — ops hata runbook

Bu belge bilet sitesinin (bilet.semihcetinkaya.tech) alarmlarında ve hata durumlarında iç ekibin ne yapacağını anlatır. Yalnızca iç ekip agent'ları (nöbet aramaları, Slack, Teams, iç ekip widget'ı) içindir; müşteriyle konuşan agent'lara bağlanmaz. Araç adları SERA'nın ops araçlarıdır (salt okunur): agent bunlarla durumu kontrol eder, sistemde değişiklik yapmaz. Değişiklikleri (yeniden başlatma, deploy, ayar) nöbetçi kendisi yapar.

## Genel akış: bir alarm geldiğinde

Aranan kelimeler: alarm, alert, olay, incident, nöbet, ne yapmalıyım, ilk adım.

1. Alarmın adını ve önemini (kritik, uyarı, bilgi) belirle; aşağıda her alarmın kendi bölümü var.
2. Önce `sistem_sagligi` ile site, backend ve veritabanı ayakta mı bak. Biri kapalıysa diğer alarmlar büyük olasılıkla bunun sonucudur.
3. Alarmın bölümündeki araçlarla kontrol et, bulduğunu birkaç cümleyle nöbetçiye özetle.
4. Kritik alarm 15 dakika içinde düzelmezse ya da nedeni bulunamazsa yükselt: `nobetci_kim` ile yedek nöbetçiyi öğren.
5. Müşteriye etki varsa (ödeme alınamıyor, site açılmıyor) müşteri destek ekibine haber verilmesini öner.

Önem seviyeleri: kritik = satış ya da site doğrudan etkileniyor, hemen bakılır; uyarı = bozulma başlıyor, mesai içinde bakılır; bilgi = haber amaçlı, işlem gerekmeyebilir.

## Backend 5xx hataları (kritik)

Aranan kelimeler: 5xx, 500, sunucu hatası, internal server error, backend hatası, API hatası.

Alarm: Son 1 dakikada 5'ten fazla 5xx cevabı.

Kontrol: `son_hatalar` (hangi uçta, en son hata mesajı), `sistem_sagligi`, `api_performansi`.

Olası nedenler ve yapılacaklar:
- Veritabanı bağlantı hatası: "Veritabanı bağlantı hatası" bölümüne geç.
- Hatalar yeni bir deploy'dan hemen sonra başladıysa: Coolify'da bir önceki sürüme dönmeyi (rollback) değerlendir.
- Tek bir uçta yoğunlaşıyorsa (ör. /orders/{kod}/pay): o uçtaki son hata mesajını nöbetçiye ilet; ödeme ucuysa "Ödeme başarısı düştü" bölümüne de bak.
- Backend servisi bellek ya da CPU sınırındaysa: Coolify'da backend servisini yeniden başlat.

Müşteriye etkisi: Müşteriler "Bilet sistemine şu an ulaşılamıyor" ya da "Beklenmeyen bir hata oluştu" görür.

## Veritabanı bağlantı hatası (kritik)

Aranan kelimeler: veritabanı, database, postgres, OperationalError, connection refused, bağlanamadı, could not connect.

Alarm: Backend son 1 dakikada en az bir kez veritabanına bağlanamadı (loglarda OperationalError, "connection timeout expired", "could not connect", "Connection refused").

Kontrol: `sistem_sagligi` (veritabanı ayakta mı), `servis_durumu` ile veritabanı servisi (çalışma süresi yeni mi, bellek), `disk_tahmini`.

Yapılacaklar:
- Veritabanı servisi yeni yeniden başladıysa: birkaç dakika içinde kendiliğinden düzelebilir; hatalar sürüyor mu diye `son_hatalar` ile tekrar bak.
- Disk doluysa veritabanı yazamaz: "Disk doluyor" bölümüne geç.
- Veritabanı servisi kapalıysa: Coolify'da veritabanı servisini başlat, ardından backend'i yeniden başlat.
- Tüm satışlar durur; düzelene kadar müşteri destek ekibine haber verilmeli.

## Ödeme başarısı düştü (kritik)

Aranan kelimeler: ödeme başarısı, reddedilen ödeme, ödeme hatası, payment declined, ödeme oranı.

Alarm: Son 1 saatte reddedilen ödemelerin oranı %30'u 5 dakikadan uzun süre geçti.

Kontrol: `odeme_durumu` (başarılı, reddedilen, bekleyen, başarı oranı), `son_siparisler`, `son_hatalar`.

Yorum: Ödeme demo ödemesidir; numarası 0002 ile biten test kartı her zaman reddedilir. Reddedilmeler birkaç siparişte toplanıyorsa büyük olasılıkla birisi reddedilen ödemeyi deniyordur (test). Tükenen bilet de siparişi "başarısız" yapar: `tukenen_biletler` ile popüler bir etkinlik tükenmiş mi bak.

Yapılacaklar: Test ya da tükenme ise bilgi ver, işlem gerekmez. 5xx hatalarıyla birlikte geliyorsa "Backend 5xx hataları" bölümüne geç.

## Satış durdu (kritik)

Aranan kelimeler: satış durdu, sipariş yok, ödeme gelmiyor, hiç satış yok.

Alarm: Son 2 saatte hiç ödeme alınmadı (15 dakika boyunca).

Kontrol: `sistem_sagligi`, `satis_ozeti`, `odeme_durumu`, `bekleyen_siparisler`, `yaklasan_etkinlikler`.

Yorum ve yapılacaklar:
- Site ya da backend kapalıysa asıl sorun odur; ilgili bölüme geç.
- Bekleyen sipariş varken ödeme yoksa ödeme adımı bozuk olabilir: `son_hatalar` ile /pay ucuna bak.
- Her şey ayaktaysa ve gece saatiyse ya da yaklaşan etkinlik azsa gerçekten talep olmayabilir; bunu nöbetçiye söyle, yanlış alarm olarak not et.

## Ciro düşüşü (kritik)

Aranan kelimeler: ciro düştü, gelir düştü, satış azaldı, ciro düşüşü.

Alarm: Son 1 saatin cirosu, son 7 günün aynı saat ortalamasının yarısının altında (10 dakika boyunca).

Kontrol: `satis_ozeti` (normale göre karşılaştırma), `bugunku_satis`, `odeme_durumu`, `sistem_sagligi`.

Yapılacaklar: Teknik bir sorun (5xx, veritabanı, ödeme oranı) varsa önce onu çöz. Teknik sorun yoksa düşüş talep kaynaklı olabilir (ör. dün büyük bir etkinliğin satışı açılmıştı); karşılaştırmayı nöbetçiye özetle.

## Bekleyen ödemeler birikti (uyarı)

Aranan kelimeler: bekleyen ödeme, takılı sipariş, ödeme bekleniyor, pending, askıda sipariş.

Alarm: 15'ten fazla sipariş 15 dakikadan uzun süredir "Ödeme bekleniyor" durumunda (10 dakika boyunca).

Kontrol: `bekleyen_siparisler` (hangi siparişler, ne kadar süredir), `odeme_durumu`, `api_performansi`.

Yorum: Müşteriler sipariş oluşturup ödeme sayfasında vazgeçebilir; bu tek başına hata değildir. Birikme çoksa ve ödeme ucu yavaş ya da hata veriyorsa müşteriler ödeyemiyordur. Bekleyen siparişler bilet ayırmaz; etkinlik başlarken ödenmeye çalışılırsa otomatik iptal olur.

## API yavaşladı (uyarı)

Aranan kelimeler: yavaş, gecikme, yanıt süresi, latency, p95, site yavaş.

Alarm: Son 10 dakikada isteklerin %5'i 1,5 saniyeden uzun sürüyor (10 dakika boyunca).

Kontrol: `api_performansi` (en yavaş uçlar), `servis_durumu` (backend ve veritabanı CPU ve bellek), `sistem_sagligi`.

Yapılacaklar: Yavaşlık tek uçtaysa o uç ve son değişiklik nöbetçiye iletilir. Sunucu genelinde CPU ya da bellek yüksekse "CPU uzun süre yüksek" ve "Bellek tükeniyor" bölümlerine bak. Sipariş patlamasıyla birlikte geliyorsa yoğunluk kaynaklıdır.

## Olası kaba kuvvet saldırısı (kritik)

Aranan kelimeler: kaba kuvvet, brute force, saldırı, başarısız giriş, şifre deneme, giriş denemesi.

Alarm: Son 1 dakikada 15'ten fazla başarısız giriş denemesi.

Kontrol: `giris_durumu` (başarısız girişler, nedenleri, kilitlenen hesaplar, saldırı belirtisi).

Yorum: Site art arda 5 hatalı denemede hesabı 15 dakika kilitler; bu kendiliğinden bir korumadır. Denemeler tek kaynaktan ve çok sayıda farklı hesaba yapılıyorsa saldırı olasılığı yüksektir.

Yapılacaklar: Saldırı sürüyorsa nöbetçi Cloudflare'de kaynağı engellemeyi ya da giriş sayfası için ek koruma (challenge) açmayı değerlendirir. Kişisel bilgi (e-posta, IP) Slack'e ya da sesli özete yazılmaz.

## Çok sayıda hesap kilitlendi (uyarı)

Aranan kelimeler: hesap kilitlendi, kilitli hesap, giriş yapamıyor, locked.

Alarm: Son 5 dakikada 3'ten fazla hesap kilitlendi.

Kontrol: `giris_durumu`. Kaba kuvvet alarmıyla birlikte geliyorsa o bölüme bak.

Yapılacaklar: Kilitler 15 dakika sonra kendiliğinden açılır; elle açmak gerekmez. Kaba kuvvet belirtisi yoksa ve kilitler bir deploy sonrası başladıysa giriş akışında hata olabilir: nöbetçiye ilet.

## Onay e-postası gönderilemedi (uyarı)

Aranan kelimeler: e-posta gönderilemedi, mail gitmedi, SMTP, onay maili, e-posta hatası.

Alarm: Son 5 dakikada en az bir onay e-postası gönderilemedi (loglarda "… için e-posta gönderilemedi").

Kontrol: `son_hatalar` (SMTP hata mesajı).

Yorum: Ödeme başarılıdır, bilet geçerlidir; yalnızca e-posta gitmemiştir. Müşteri siparişini "Sipariş sorgula" sayfasından görebilir.

Yapılacaklar: Hata kimlik doğrulama ya da bağlantı hatasıysa SMTP ayarları ve e-posta sağlayıcısının durumu kontrol edilir (Coolify'daki SMTP_* ayarları). Tek seferlik zaman aşımıysa izlemek yeterli.

## Disk doluyor (kritik)

Aranan kelimeler: disk dolu, disk doluyor, yer kalmadı, depolama, no space left.

Alarm: Sunucu diski 10 dakikadan uzun süre %85'in üzerinde.

Kontrol: `disk_tahmini` (doluluk ve son 6 saatlik hıza göre ne zaman dolacağı), `servis_durumu`.

Yapılacaklar: Dolma süresi saatler içindeyse acil: eski Docker imajları ve build önbelleği temizlenir, log saklama süresi (Loki) kontrol edilir. Disk %100 olursa veritabanı yazamaz ve satış durur.

## Bellek tükeniyor (uyarı) ve CPU uzun süre yüksek (uyarı)

Aranan kelimeler: bellek, RAM, memory, CPU, işlemci, yük, load.

Alarmlar: Bellek kullanımı 10 dakika boyunca %90'ın üzerinde; CPU 15 dakika boyunca %90'ın üzerinde.

Kontrol: `servis_durumu` (hangi servis ne kadar kullanıyor), `api_performansi`, `satis_ozeti`.

Yapılacaklar: Tek bir servis (ör. backend, n8n, Grafana) kaynağı tüketiyorsa nöbetçi Coolify'da o servisi yeniden başlatmayı değerlendirir. Yoğunluk satış kaynaklıysa (sipariş patlaması) geçicidir, izlenir.

## Sunucu metrikleri gelmiyor (kritik)

Aranan kelimeler: metrik yok, node-exporter, veri gelmiyor, izleme çalışmıyor, Prometheus.

Alarm: node-exporter'dan 5 dakikadır veri alınamıyor.

Kontrol: `sistem_sagligi` (site ve backend ayakta mı).

Yorum: Site çalışıyorsa sorun yalnızca izleme tarafındadır (node-exporter ya da Prometheus servisi); satış etkilenmez ama sunucu alarmları körleşir. Site de kapalıysa sunucunun kendisi erişilemez olabilir: hemen yükselt.

## Sipariş patlaması (uyarı), Ciro artışı (bilgi), Tükenmek üzere olan biletler (bilgi)

Aranan kelimeler: sipariş patlaması, ciro artışı, yoğunluk, tükenmek üzere, doluluk, kampanya.

Anlamları: Son 1 saatte sipariş ya da ciro normalin 2 katını geçti; yaklaşan etkinliklerde bir bilet tipinin %90'ından fazlası satıldı.

Kontrol: `en_cok_satanlar`, `etkinlik_doluluk`, `etkinlik_satisi`, `api_performansi`.

Yapılacaklar: Genellikle iyi haberdir, işlem gerekmez. Yoğunluk sırasında API yavaşlarsa "API yavaşladı" bölümüne bak. Tükenmek üzere olan etkinlik için kontenjan artırma kararı iş tarafınındır.

## Yükseltme ve nöbet

Aranan kelimeler: yükselt, escalation, yedek nöbetçi, kime haber, nöbetçi kim, ulaşamıyorum.

- Şu anki birincil ve yedek nöbetçi: `nobetci_kim`. Önümüzdeki vardiyalar: `nobet_takvimi`. Nöbetçisi olmayan saatler: `nobet_bosluklari`.
- Kritik alarmda nöbetçiye ulaşılamazsa ya da 15 dakika içinde düzelme yoksa yedek nöbetçiye geçilir.
- Kişisel veri (müşteri e-postası, telefon, kart, IP) alarm özetlerine, Slack'e ya da sesli konuşmaya yazılmaz; sipariş yalnızca koduyla (BLT-…) anılır.
