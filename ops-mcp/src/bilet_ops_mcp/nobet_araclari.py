"""Nöbet araçları: Purpleline'dan (nöbet yönetim platformu) nöbetçi bilgisi.

Purpleline entegrasyon API'si ekibe özel, sadece okuma yetkili bir anahtarla (pl_...) okunur.
Telefon numaraları sesli OKUNMAZ; sadece kayıtlı olup olmadığı söylenir.
"""

from datetime import UTC, datetime, timedelta

import httpx

from bilet_ops_mcp import speak as s
from bilet_ops_mcp.config import settings
from bilet_ops_mcp.server import READ_ONLY, UA, friendly, mcp


class PurplelineHata(Exception):
    def __init__(self, sesli: str):
        super().__init__(sesli)
        self.sesli = sesli


async def purpleline(path: str, params: dict | None = None) -> dict:
    if not (settings.purpleline_url and settings.purpleline_token):
        raise PurplelineHata("Nöbet sistemi (Purpleline) bağlantısı ayarlanmamış, nöbetçi bilgisini göremiyorum.")
    try:
        async with httpx.AsyncClient(timeout=5, headers=UA | {"X-Api-Key": settings.purpleline_token}) as c:
            r = await c.get(f"{settings.purpleline_url.rstrip('/')}{path}", params=params)
    except httpx.HTTPError:
        raise PurplelineHata("Nöbet sistemine (Purpleline) şu an ulaşamıyorum.") from None
    if r.status_code == 401:
        raise PurplelineHata("Nöbet sistemi anahtarımı kabul etmedi; anahtar iptal edilmiş olabilir.")
    if r.status_code >= 400:
        raise PurplelineHata("Nöbet sistemi bu isteğe hata verdi.")
    return r.json()


def _dt(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def _kisi(shift: dict) -> str:
    p = shift["person"]
    return p["name"] + ("" if p.get("phone") else " (telefonu kayıtlı değil, alarm arayamaz)")


def _seviye(level: int) -> str:
    return "birincil" if level == 1 else "yedek"


def _aralik(gun: int) -> dict:
    """Şimdiden N gün sonrasına kadar (Purpleline en fazla 31 gün kabul eder)."""
    now = datetime.now(UTC).replace(microsecond=0)
    return {"start": now.isoformat(), "end": (now + timedelta(days=gun)).isoformat()}


def _zaman_param(zaman: str) -> str | None:
    z = (zaman or "").strip()
    if not z or z.lower() in {"şimdi", "simdi", "şu an", "su an", "now"}:
        return None
    try:
        datetime.fromisoformat(z.replace("Z", "+00:00"))
    except ValueError:
        raise PurplelineHata("Zamanı anlayamadım. Örneğin yarın saat üç için 2026-12-01T03:00 biçiminde sorabilirim.") from None
    return z


@mcp.tool(annotations=READ_ONLY)
@friendly
async def nobetci_kim(zaman: str = "") -> str:
    """Şu an (ya da verilen zamanda) kim nöbetçi: birincil ve yedek nöbetçi, vardiyanın bitişi, sıradaki nöbetçi.

    zaman: boşsa şu an. Belirli bir an için ISO biçimi, Türkiye saati: '2026-12-01T03:00'.
    """
    try:
        at = _zaman_param(zaman)
        d = await purpleline("/api/v1/oncall", {"at": at} if at else None)
    except PurplelineHata as e:
        return e.sesli
    ne_zaman = "Şu an" if not at else f"{s.when(_dt(d['at']))} itibarıyla".capitalize()
    p, y = d.get("primary"), d.get("secondary")
    parts = []
    if p:
        parts.append(f"{ne_zaman} {d['team']['name']} ekibinin birincil nöbetçisi {_kisi(p)}; "
                     f"vardiyası {s.when(_dt(p['ends_at']))} bitiyor.")
    else:
        parts.append(f"{ne_zaman} {d['team']['name']} ekibinin birincil nöbetçisi YOK.")
    parts.append(f"Yedek nöbetçi {_kisi(y)}." if y else "Yedek nöbetçi yok.")
    lider = d.get("leader")
    if lider:
        tel = "" if lider.get("phone") else " (telefonu kayıtlı değil)"
        parts.append(f"Takım lideri {lider['name']}{tel}; nöbetçilere ulaşılamazsa o aranır.")
    else:
        parts.append("Takım lideri atanmamış.")
    if d.get("call_name"):
        if not p or p["person"]["name"] != d["call_name"]:
            parts.append(f"Alarm olursa {d['call_name']} aranır.")
    else:
        parts.append("Alarm olursa aranabilecek telefonu kayıtlı bir nöbetçi yok; yedek numara aranır.")
    nxt = [x for x in d.get("next", []) if x["level"] == 1][:1]
    if nxt:
        parts.append(f"Sıradaki birincil nöbetçi {nxt[0]['person']['name']}, {s.when(_dt(nxt[0]['starts_at']))} başlıyor.")
    return " ".join(parts)


@mcp.tool(annotations=READ_ONLY)
@friendly
async def nobet_takvimi(gun: int = 7, adet: int = 8) -> str:
    """Önümüzdeki N gündeki nöbet vardiyaları: kim, ne zaman, birincil mi yedek mi."""
    gun = max(1, min(int(gun), 31))
    try:
        d = await purpleline("/api/v1/shifts", _aralik(gun))
    except PurplelineHata as e:
        return e.sesli
    shifts = d.get("shifts", [])
    if not shifts:
        return f"Önümüzdeki {gun} gün için girilmiş nöbet vardiyası yok."
    items = [f"{s.when(_dt(x['starts_at']))} ile {s.when(_dt(x['ends_at']))} arası {_seviye(x['level'])} {x['person']['name']}"
             for x in shifts[:max(1, min(adet, 15))]]
    more = f" Toplam {len(shifts)} vardiya var, ilk {len(items)} tanesini söyledim." if len(shifts) > len(items) else ""
    return f"Önümüzdeki {gun} günün nöbetleri: " + "; ".join(items) + "." + more


@mcp.tool(annotations=READ_ONLY)
@friendly
async def nobet_bosluklari(gun: int = 7) -> str:
    """Önümüzdeki N günde birincil nöbetçisi OLMAYAN saat aralıkları (kimsenin nöbetçi olmadığı zamanlar)."""
    gun = max(1, min(int(gun), 31))
    try:
        d = await purpleline("/api/v1/gaps", _aralik(gun))
    except PurplelineHata as e:
        return e.sesli
    gaps = d.get("gaps", [])
    if not gaps:
        return f"Önümüzdeki {gun} günde her saatin birincil nöbetçisi var, boşluk yok."
    items = [f"{s.when(_dt(g['starts_at']))} ile {s.when(_dt(g['ends_at']))} arası" for g in gaps[:5]]
    more = f" Toplam {len(gaps)} boşluk var." if len(gaps) > 5 else ""
    return f"Önümüzdeki {gun} günde {len(gaps)} aralıkta birincil nöbetçi yok: " + "; ".join(items) + "." + more
