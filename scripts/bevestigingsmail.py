#!/usr/bin/env python3
"""
De bevestigingsmail van De Koekenbakker.

Zodra Zara een bestelling in de portal op "Bevestigd" zet, hoort de klant dat
te horen. Deze taak draait overdag elke tien minuten, kijkt welke bevestigde
bestellingen nog geen mailtje hebben gehad, en stuurt dat alsnog: bedankt,
Zara heeft 'm goedgekeurd, hier is je besteloverzicht, je bestelnummer en de
link waarmee je 'm kunt volgen.

Dubbel kan niet: na het versturen zet hij `mailVerstuurd` bij de bestelling.
Gaat er iets mis, dan komt dat als `mailFout` in de portal te staan, zodat je
het daar ziet in plaats van alleen in een logboek.

Wat hij nodig heeft (dezelfde GitHub-secrets als het weekbericht):

  FIREBASE_SA        de sleutel van het serviceaccount, als JSON
  MAIL_AFZENDER      het Gmail-adres waarvandaan verstuurd wordt
  MAIL_WACHTWOORD    een app-wachtwoord van dat account

MAIL_ONTVANGERS is hier niet nodig: de ontvanger is de klant zelf.

Let op: dezelfde mail wordt ook opgebouwd in vercel/api/bevestiging.js, dat
hem meteen verstuurt zodra Zara op Bevestigen tikt. Pas je de tekst hier aan,
pas dan ook die aan — anders krijgt de ene klant een ander mailtje dan de
andere.
"""

import os
import re
import json
import smtplib
import datetime
from email.message import EmailMessage
from email.utils import formataddr
from zoneinfo import ZoneInfo

import requests
from google.oauth2 import service_account
import google.auth.transport.requests

PROJECT = os.environ.get("FIREBASE_PROJECT", "de-koekenbakker-ed75f")
RUIMTE = os.environ.get("RUIMTE", "zara")
SITE = os.environ.get("SITE_URL", "https://dekoekenbakkerzara.nl")
VOLGLINK = SITE + "/?code="
OPHAALADRES = os.environ.get("OPHAALADRES", "Admiraal de Ruyterstraat 76, Oud-Beijerland")
HIER = ZoneInfo("Europe/Amsterdam")

# Hoe oud een bestelling hoogstens mag zijn om er nog een mailtje over te
# sturen. Zo kan een oude bestelling die ooit op Bevestigd is blijven staan
# nooit alsnog een bericht uit het niets veroorzaken.
MAX_DAGEN = int(os.environ.get("MAX_DAGEN", "21"))
# En een vaste ondergrens: bestellingen van voor de dag dat deze taak bestond
# krijgen nooit meer een mailtje. Toen was er nog geen bevestigingsmail, dus
# wie toen besteld heeft is allang geholpen en zou zich alleen maar afvragen
# waar dat bericht ineens vandaan komt.
VANAF = os.environ.get("MAIL_VANAF", "2026-12-10")
# En hoeveel er per keer weggaan. Meer dan dit is nooit normaal, dus dan is er
# iets anders aan de hand en stoppen we liever even.
MAX_PER_KEER = int(os.environ.get("MAX_PER_KEER", "15"))

KLEUR = {"papier": "#FAF4EA", "inkt": "#2E2217", "karamel": "#8E5A3B",
         "zacht": "#7E6950", "lijn": "#DCCDB4", "zand": "#F1E8D8"}


# ---------------------------------------------------------------- Firestore

def waarde(v):
    """Eén veld uit het Firestore-antwoord omzetten naar gewoon Python."""
    if "stringValue" in v: return v["stringValue"]
    if "integerValue" in v: return int(v["integerValue"])
    if "doubleValue" in v: return float(v["doubleValue"])
    if "booleanValue" in v: return v["booleanValue"]
    if "timestampValue" in v: return v["timestampValue"]
    if "nullValue" in v: return None
    if "arrayValue" in v: return [waarde(x) for x in v["arrayValue"].get("values", [])]
    if "mapValue" in v: return {k: waarde(x) for k, x in v["mapValue"].get("fields", {}).items()}
    return None


def verbinding():
    gegevens = json.loads(os.environ["FIREBASE_SA"])
    inlog = service_account.Credentials.from_service_account_info(
        gegevens, scopes=["https://www.googleapis.com/auth/datastore"])
    inlog.refresh(google.auth.transport.requests.Request())
    return {"Authorization": "Bearer " + inlog.token, "Content-Type": "application/json"}


def haal_bevestigde(kop):
    """Alle bestellingen die op Bevestigd staan, over alle weken heen."""
    url = ("https://firestore.googleapis.com/v1/projects/%s/databases/(default)/documents"
           "/koekenbakker/%s:runQuery" % (PROJECT, RUIMTE))
    vraag = {"structuredQuery": {
        "from": [{"collectionId": "bestellingen"}],
        "where": {"fieldFilter": {"field": {"fieldPath": "status"},
                                  "op": "EQUAL", "value": {"stringValue": "bevestigd"}}}}}
    antwoord = requests.post(url, headers=kop, json=vraag, timeout=60)
    antwoord.raise_for_status()
    uit = []
    for rij in antwoord.json():
        if "document" not in rij:
            continue
        d = {k: waarde(v) for k, v in rij["document"].get("fields", {}).items()}
        d["_pad"] = rij["document"]["name"]
        d["_tijd"] = rij["document"].get("createTime", "")
        uit.append(d)
    uit.sort(key=lambda b: b.get("_tijd", ""))
    return uit


def schrijf(kop, pad, velden):
    """Een paar velden bij een bestelling zetten, zonder de rest aan te raken."""
    masker = "&".join("updateMask.fieldPaths=" + k for k in velden)
    url = "https://firestore.googleapis.com/v1/%s?%s" % (pad, masker)
    body = {"fields": {k: {"stringValue": v} for k, v in velden.items()}}
    antwoord = requests.patch(url, headers=kop, json=body, timeout=30)
    antwoord.raise_for_status()


def tijd_van(tekst):
    """De createTime van Firestore als datum. Lukt het niet, dan nemen we aan
    dat de bestelling van nu is — liever een mailtje te veel dan geen."""
    try:
        return datetime.datetime.strptime(str(tekst)[:19], "%Y-%m-%dT%H:%M:%S") \
            .replace(tzinfo=datetime.timezone.utc)
    except Exception:
        return datetime.datetime.now(datetime.timezone.utc)


# ---------------------------------------------------------------- het bericht

def euro(n):
    return ("€ %.2f" % (n or 0)).replace(".", ",")


def veilig(t):
    return (str(t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def voornaam_van(naam):
    deel = str(naam or "").strip().split()
    return deel[0] if deel else ""


def mailt_eruit(adres):
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$", str(adres or "").strip()))


def adres_uit_contact(contact):
    """Een bestelling van voor het aparte e-mailveld heeft alles in één
    contactregel staan. Het stukje met een apenstaartje erin is dan het adres."""
    for deel in re.split(r"[,;·|/\s]+", str(contact or "")):
        if mailt_eruit(deel):
            return deel
    return ""


def bouw_bericht(b):
    code = b.get("code") or ""
    naam = voornaam_van(b.get("naam"))
    hoi = "Hoi %s!" % veilig(naam) if naam else "Hoi!"
    link = VOLGLINK + code

    regels, totaal = [], 0.0
    for r in b.get("regels") or []:
        aantal = r.get("aantal") or 1
        bedrag = aantal * (r.get("stuk") or 0)
        totaal += bedrag
        naam = veilig(r.get("naam") or r.get("id"))
        # Eerst de korting. De webshop schrijft de combideal weg met gratis=True,
        # dus die vlag mag hier niet voorgaan — anders stond er "1× 4 voor
        # € 12 — gratis" en klopte het totaal eronder niet met de regels.
        if bedrag < 0 or r.get("id") == "bundel":
            wat, prijs = "Korting · %s" % naam, "− " + euro(abs(bedrag))
        elif r.get("gratis"):
            wat, prijs = "%d× %s" % (aantal, naam), "gratis"
        else:
            wat, prijs = "%d× %s" % (aantal, naam), euro(bedrag)
        regels.append(
            "<tr><td style='padding:7px 0;border-bottom:1px solid %s'>%s</td>"
            "<td style='padding:7px 0;border-bottom:1px solid %s;text-align:right;white-space:nowrap'>%s</td></tr>"
            % (KLEUR["lijn"], wat, KLEUR["lijn"], prijs))

    bedrag = b.get("bedrag")
    if bedrag is None:
        bedrag = totaal

    if b.get("levering") == "Bezorgen":
        waar = "Ik breng ze bij je langs%s." % ((": " + veilig(b["adres"])) if b.get("adres") else "")
    else:
        moment = b.get("moment") or ""
        wanneer = ("<b>%s</b>" % veilig(moment)) if moment and moment != "In overleg" \
            else "een moment dat we samen afspreken"
        waar = "Ophalen doe je %s bij mij thuis:<br>%s" % (wanneer, veilig(OPHAALADRES))

    onderwerp = "Je bestelling is bevestigd · %s" % code

    html = """<div style="font-family:Helvetica,Arial,sans-serif;max-width:560px;margin:0 auto;
  background:%(papier)s;color:%(inkt)s;padding:26px;border-radius:16px">
  <h1 style="font-size:23px;margin:0 0 6px">Bedankt voor je bestelling!</h1>
  <p style="margin:0 0 18px;font-size:15px;line-height:1.55">%(hoi)s Ik heb je bestelling
    gezien en goedgekeurd. Op de bakdag draai ik je koekjes met de hand en bak ik ze dezelfde
    dag nog, zodat ze vers zijn als je ze ophaalt.</p>

  <div style="background:%(zand)s;border-radius:12px;padding:14px 16px;margin-bottom:20px">
    <div style="font-size:13px;color:%(zacht)s;text-transform:uppercase;letter-spacing:.08em">Je bestelnummer</div>
    <div style="font-size:26px;font-weight:700;letter-spacing:.04em">%(code)s</div>
  </div>

  <h2 style="font-size:16px;margin:0 0 8px">Je bestelling</h2>
  <table style="width:100%%;border-collapse:collapse;font-size:15px;margin-bottom:18px">
    %(regels)s
    <tr><td style="padding-top:10px;font-weight:700">Totaal</td>
        <td style="padding-top:10px;text-align:right;font-weight:700">%(totaal)s</td></tr>
  </table>

  <p style="margin:0 0 20px;font-size:15px;line-height:1.55">%(waar)s<br>
    <span style="color:%(zacht)s">Betalen doe je bij het ophalen, contant of met een tikkie.</span></p>

  <p style="margin:0 0 22px">
    <a href="%(link)s" style="display:inline-block;background:%(karamel)s;color:%(papier)s;
       text-decoration:none;font-weight:700;padding:13px 22px;border-radius:999px">Volg je bestelling &rarr;</a></p>

  <p style="color:%(zacht)s;font-size:13px;line-height:1.6;margin:0">
    Met die link zie je altijd waar je koekjes zijn: van bevestigd tot in de oven,
    ingepakt en klaar om op te halen. Kwijtgeraakt? Vul je bestelnummer %(code)s in bij
    <a href="%(site)s/#volgen" style="color:%(karamel)s">Volg je bestelling</a> op de website.</p>

  <p style="color:%(zacht)s;font-size:13px;margin-top:18px">
    Klopt er iets niet? Antwoord gewoon op dit mailtje, dan kijk ik ernaar.</p>
</div>""" % {"papier": KLEUR["papier"], "inkt": KLEUR["inkt"], "karamel": KLEUR["karamel"],
             "zacht": KLEUR["zacht"], "zand": KLEUR["zand"],
             "hoi": hoi, "code": veilig(code), "regels": "".join(regels),
             "totaal": euro(bedrag), "waar": waar, "link": link, "site": SITE}

    plat = [hoi.replace("&amp;", "&"), "",
            "Ik heb je bestelling gezien en goedgekeurd. Bedankt!",
            "", "Bestelnummer: %s" % code, "", "JE BESTELLING"]
    for r in b.get("regels") or []:
        aantal = r.get("aantal") or 1
        som = aantal * (r.get("stuk") or 0)
        naam = r.get("naam") or r.get("id")
        if som < 0 or r.get("id") == "bundel":
            plat.append("  Korting · %s — -%s" % (naam, euro(abs(som))))
        elif r.get("gratis"):
            plat.append("  %d× %s — gratis" % (aantal, naam))
        else:
            plat.append("  %d× %s — %s" % (aantal, naam, euro(som)))
    plat += ["  Totaal: %s" % euro(bedrag), ""]
    if b.get("levering") == "Bezorgen":
        plat.append("Ik breng ze bij je langs%s." % ((": " + b["adres"]) if b.get("adres") else ""))
    else:
        plat.append("Ophalen: %s" % (b.get("moment") or "een moment dat we samen afspreken"))
        plat.append("Adres: %s" % OPHAALADRES)
    plat += ["Betalen doe je bij het ophalen.", "",
             "Volg je bestelling: %s" % link, "",
             "Klopt er iets niet? Antwoord gewoon op dit mailtje."]

    return onderwerp, html, "\n".join(plat)


def verstuur(naar, onderwerp, html, plat):
    # Een meegekopieerde spatie laat Gmail de verbinding verbreken; het
    # app-wachtwoord wordt nu eenmaal in vier groepjes getoond.
    afzender = os.environ["MAIL_AFZENDER"].strip()
    wachtwoord = "".join(os.environ["MAIL_WACHTWOORD"].split())

    bericht = EmailMessage()
    bericht["Subject"] = onderwerp
    bericht["From"] = formataddr(("De Koekenbakker", afzender))
    bericht["To"] = naar
    bericht["Reply-To"] = afzender
    bericht.set_content(plat)
    bericht.add_alternative(html, subtype="html")

    fouten = []
    for poort in (465, 587):
        try:
            if poort == 465:
                post = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30)
            else:
                post = smtplib.SMTP("smtp.gmail.com", 587, timeout=30)
                post.starttls()
            with post:
                post.login(afzender, wachtwoord)
                post.send_message(bericht)
            return
        except smtplib.SMTPAuthenticationError as fout:
            raise RuntimeError(
                "Gmail weigert het inloggen (%s). Is MAIL_WACHTWOORD een app-wachtwoord "
                "van precies dit adres?" % fout.smtp_code)
        except Exception as fout:
            fouten.append("poort %d: %s" % (poort, fout))
    raise RuntimeError("Versturen lukte via geen van beide poorten: " + "; ".join(fouten))


# ---------------------------------------------------------------- de taak zelf

def main():
    nu = datetime.datetime.now(HIER)
    kop = verbinding()
    rij = haal_bevestigde(kop)
    print("%d bevestigde bestellingen gevonden." % len(rij))

    grens = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=MAX_DAGEN)
    begin = tijd_van(VANAF + "T00:00:00")
    if begin > grens:
        grens = begin
    weg, fout = 0, 0

    for b in rij:
        code = b.get("code") or "?"
        if b.get("mailVerstuurd"):
            continue
        adres = str(b.get("email") or "").strip() or adres_uit_contact(b.get("contact"))
        if not adres:
            continue                       # geen adres bekend, dus niets te sturen
        if not mailt_eruit(adres):
            print("%s: %r ziet er niet uit als een e-mailadres, overgeslagen." % (code, adres))
            continue
        if tijd_van(b.get("_tijd")) < grens:
            print("%s: van voor %s of ouder dan %d dagen, die laat ik met rust."
                  % (code, grens.date().isoformat(), MAX_DAGEN))
            continue
        if weg >= MAX_PER_KEER:
            print("Grens van %d mailtjes bereikt, de rest gaat de volgende ronde." % MAX_PER_KEER)
            break

        try:
            verstuur(adres, *bouw_bericht(b))
        except Exception as mis:
            fout += 1
            print("%s: versturen mislukt: %s" % (code, mis))
            try:
                schrijf(kop, b["_pad"], {"mailFout": str(mis)[:300]})
            except Exception as ook_mis:
                print("   (en de fout opschrijven lukte ook niet: %s)" % ook_mis)
            continue

        weg += 1
        print("%s: bevestiging verstuurd naar %s." % (code, adres))
        try:
            schrijf(kop, b["_pad"], {"mailVerstuurd": nu.isoformat(timespec="seconds"),
                                     "mailNaar": adres, "mailFout": ""})
        except Exception as mis:
            # Het mailtje is al weg. Zonder merkteken krijgt deze klant er
            # volgende ronde nog een; vervelend, maar niet erg genoeg om de
            # hele taak op te laten vallen.
            print("%s: merkteken zetten lukte niet: %s" % (code, mis))

    print("Klaar: %d verstuurd, %d mislukt." % (weg, fout))


if __name__ == "__main__":
    main()
