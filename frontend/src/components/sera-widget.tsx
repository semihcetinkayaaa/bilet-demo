// SERA müşteri destek sohbeti (sağ alttaki balon). Anahtar SERA panelinde: Kanallar → widget kanalı → Gömme kodu.
// SERA_WIDGET_ANAHTAR boşsa widget hiç yüklenmez. Anahtar gizli değildir (sayfanın kaynağında görünür);
// widget yalnızca SERA panelinde izin verilen sitelerde açılır.
// Not: değerler derleme sırasında okunur; Coolify'da değiştirince yeniden Deploy gerekir.
const ANAHTAR = process.env.SERA_WIDGET_ANAHTAR ?? "";
const SERA_ADRESI = (process.env.SERA_URL || "https://sera.semihcetinkaya.tech").replace(/\/$/, "");

export function SeraWidget() {
  if (!/^sw_[A-Za-z0-9_-]{16,40}$/.test(ANAHTAR)) return null;
  // Sade <script defer>: sayfanın HTML'inde yer alır, sayfa okununca çalışır (data-sera özelliği korunur)
  return <script src={`${SERA_ADRESI}/widget.js`} data-sera={ANAHTAR} defer />;
}
