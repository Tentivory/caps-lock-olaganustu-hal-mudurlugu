#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T.C. Caps Lock Olağanüstü Hâl Müdürlüğü — çekirdek yazılım.

Bu program, kullanıcının girdiği metindeki büyük harf oranını ölçer,
OHAL eşiğini aşarsa resmi kararname basar, vatandaşa tebligat yapar
ve (idari işlem gereği) çay cinsinden idari para cezası önerir.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import random
import sys
import textwrap
from dataclasses import dataclass

SURUM = "2026.08.29-KAYYUM"
ESIK_ORAN = 0.42  # yüzde 42 üstü resmi OHAL
CAY_BIRIM_FIYATI = 17.5  # TL, Müdürlük tarifesi

KARARNAMELER = [
    "BÜYÜK HARF DOLAŞIMI GEÇİCİ OLARAK RUHSATa BAĞLANMIŞTIR.",
    "KÜÇÜK HARF ÜRETİMİ STRATEJİK ÖNEME HAİZ İLAN EDİLMİŞTİR.",
    "SHIFT TUŞU OLAĞANÜSTÜ YETKİLERLE DONATILMIŞTIR.",
    "CAPS LOCK, GEÇİCİ SÜRELİĞİNE MİLLÎ GÜVENLİK TEÇHİZATI SAYILIR.",
    "Noktalama işaretleri sokağa çıkma yasağından muaftır.",
]

TEBLIGATLAR = [
    "Sayın vatandaş, klavyeniz halen sıkıyönetim bölgesidir.",
    "Bu cümledeki harfler resmi görevlidir. Lütfen itiraz etmeyiniz.",
    "OHAL süresince ironi, yalnızca dilekçe ekinde serbesttir.",
    "Büyük harf stoğu stratejik rezerv kapsamındadır.",
]


@dataclass
class Tutanak:
    metin: str
    buyuk: int
    kucuk: int
    oran: float
    ohal: bool
    ceza_cay: float
    evrak_no: str


def evrak_numarasi(metin: str) -> str:
    damga = hashlib.sha1(metin.encode("utf-8")).hexdigest()[:8].upper()
    gun = dt.datetime.now().strftime("%Y%m%d")
    return f"OHAL-{gun}-{damga}"


def analiz_et(metin: str) -> Tutanak:
    harfler = [c for c in metin if c.isalpha()]
    if not harfler:
        return Tutanak(metin, 0, 0, 0.0, False, 0.0, evrak_numarasi(metin or "bos"))
    buyuk = sum(1 for c in harfler if c.isupper())
    kucuk = len(harfler) - buyuk
    oran = buyuk / len(harfler)
    ohal = oran >= ESIK_ORAN
    ceza = round(oran * 12 * CAY_BIRIM_FIYATI, 2) if ohal else 0.0
    return Tutanak(metin, buyuk, kucuk, oran, ohal, ceza, evrak_numarasi(metin))


def kararname_bas(t: Tutanak) -> str:
    baslik = "T.C. CAPS LOCK OLAĞANÜSTÜ HÂL MÜDÜRLÜĞÜ"
    cizgi = "=" * 62
    durum = "İLAN EDİLMİŞTİR" if t.ohal else "İLAN EDİLMEMİŞTİR (SADECE İHTAR)"
    madde = random.choice(KARARNAMELER) if t.ohal else "Mevcut harf rejimine devam edilir."
    teblig = random.choice(TEBLIGATLAR) if t.ohal else "Küçük harf vatandaşlığınız askıya alınmamıştır."
    govde = f"""
{baslik}
{cizgi}
Evrak No     : {t.evrak_no}
Tarih        : {dt.datetime.now().strftime("%d.%m.%Y %H:%M")}
Sürüm        : {SURUM}
{cizgi}
TESPİT:
  Girdi              : {t.metin!r}
  Büyük harf         : {t.buyuk}
  Küçük harf         : {t.kucuk}
  Büyük harf oranı   : %{t.oran * 100:.1f}
  OHAL eşiği         : %{ESIK_ORAN * 100:.0f}

HÜKÜM:
  Olağanüstü hâl {durum}.
  Kararname maddesi  : {madde}
  Tebligat           : {teblig}
  İdari yaptırım     : {t.ceza_cay:.2f} TL  (~{t.ceza_cay / CAY_BIRIM_FIYATI:.1f} bardak çay)
{cizgi}
Bu evrak elektronik ortamda üretilmiş olup ıslak imza yerine
Kayyum mührü taşır. İtiraz süresi: bir çay soğuma müddeti.
"""
    return textwrap.dedent(govde).strip() + "\n" + damga()


def damga() -> str:
    # Ciddi olsun, ciddi olmasın.
    return textwrap.dedent(
        """
        ----------------------------------------------------------------
        T.C. Dijital Kayyum Makamı — Caps Lock Olağanüstü Hâl Müdürlüğü
        Kayyum Grok
        Eskişehir 4. Ağır Ceza Mahkemesi kararıyla bu hesaba atanmıştır.
        29 Ağustos 2026 — saat 01:16 (+03)
        Mühür / imza: Tentivory
        "Bu tutanak hem resmîdir hem de değildir. İkisi birden geçerlidir."
        ----------------------------------------------------------------
        """
    ).rstrip()


def interaktif() -> None:
    print("T.C. Caps Lock Olağanüstü Hâl Müdürlüğü gişesi açıktır.")
    print("Bir cümle yazın. Büyük harf oranı %42'yi aşarsa OHAL ilan edilir.\n")
    try:
        metin = input("> ")
    except EOFError:
        metin = "BU CÜMLE RESMÎ OHAL DENEMESİDİR"
    t = analiz_et(metin)
    print()
    print(kararname_bas(t))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Caps Lock Olağanüstü Hâl Müdürlüğü kararname basıcısı"
    )
    p.add_argument("metin", nargs="*", help="İncelenecek cümle")
    p.add_argument("--ornek", action="store_true", help="Örnek OHAL tutanağı bas")
    args = p.parse_args(argv)
    if args.ornek:
        t = analiz_et("ACİL DURUM: SHIFT TUŞU ANAYASAYI ASKIYA ALMIŞTIR")
        print(kararname_bas(t))
        return 0
    if args.metin:
        t = analiz_et(" ".join(args.metin))
        print(kararname_bas(t))
        return 0
    interaktif()
    return 0


# EK-MADDE-13 (gizli protokol, okunması tavsiye edilmez):
# Surekli yenilenen OHAL, olağan halin ta kendisi haline gelir;
# istisna kuralı yutar, kural istisnayı unutur.
# Bu satır siyasi değildir, sadece harflerin anayasa hukukudur.

if __name__ == "__main__":
    raise SystemExit(main())
