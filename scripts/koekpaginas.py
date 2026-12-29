# -*- coding: utf-8 -*-
"""
Maakt een pagina per koekje onder /koekjes/, werkt de koekjes bij die in de
kale HTML van de voorpagina staan, en vult de sitemap.

WAAROM DIT BESTAAT
De winkel haalt zijn assortiment live uit Firestore. Een zoekmachine die
geen JavaScript draait ziet dat niet en krijgt de lijst te zien die in
index.html staat. Als die lijst met de hand wordt bijgehouden loopt hij
vanzelf achter: dan leest Google koekjes die niet meer bestaan, met prijzen
die niet meer kloppen. Daarom haalt dit script het echte assortiment op en
schrijft het alles in één keer weg.

DRAAIEN
    python3 scripts/koekpaginas.py

Doe dat telkens als het assortiment of de prijs verandert, en zet het
resultaat daarna in git. Draait het script niet, dan verandert er niets aan
de winkel zelf: die blijft live uit Firestore lezen. Alleen wat Google
zonder JavaScript ziet, raakt dan achterop.

WAT HET NIET DOET
Teksten verzinnen. Staat er bij een koekje nog geen omschrijving, dan krijgt
dat koekje geen eigen pagina en zegt het script dat erbij.
"""
import io, json, os, re, sys, unicodedata
import urllib.request, urllib.error

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = "https://dekoekenbakkerzara.nl"
PROJECT = "de-koekenbakker-ed75f"
RUIMTE = "zara"
SLEUTEL = "AIzaSyBAmbmqhSYISdD_77wKZztRuMIDGkR8dsM"   # openbaar, staat ook in firebase-config.js

ADRES = "Admiraal de Ruyterstraat 76, Oud-Beijerland"
MAIL = "zaraprins08@gmail.com"
DEEL = "deel-koekenbakker-4.jpg"

# Zinnen die in de portal als voorbeeld blijven staan. Een koekje met zo'n
# tekst heeft nog geen echte omschrijving en krijgt dus geen pagina.
PLAATSHOUDERS = ["vertel hier wat erin zit", "nog invullen", "lorem ipsum"]

# Wat de hoofdpagina over allergenen zegt, per koekje. Staat een koekje hier
# niet bij, dan krijgt het de algemene regel: niets beweren wat er niet staat.
NOTENVRIJ = ["oreo", "lotus", "stroopwafel"]
BEVAT_NOTEN = ["pistache"]

MARKER_START = "<!-- KOEKJES-BEGIN (door scripts/koekpaginas.py) -->"
MARKER_EIND = "<!-- KOEKJES-EINDE -->"
PADEN_START = "/* PADEN-BEGIN (door scripts/koekpaginas.py) */"
PADEN_EIND = "/* PADEN-EINDE */"


# ----------------------------------------------------------------- ophalen

def doc(naam):
    """Eén document uit Firestore via de gewone REST-ingang."""
    url = ("https://firestore.googleapis.com/v1/projects/%s/databases/(default)"
           "/documents/koekenbakker/%s/winkel/%s?key=%s" % (PROJECT, RUIMTE, naam, SLEUTEL))
    try:
        with urllib.request.urlopen(url, timeout=25) as r:
            return plat(json.load(r).get("fields", {}))
    except (urllib.error.URLError, ValueError, OSError) as e:
        sys.exit("Kon %s niet ophalen: %s\nZonder verbinding kan dit script niets." % (naam, e))


def plat(f):
    """Firestore geeft alles verpakt terug; dit haalt de waarden eruit."""
    if not isinstance(f, dict):
        return f
    for sleutel, omzet in (("stringValue", str), ("booleanValue", bool),
                           ("integerValue", int), ("doubleValue", float)):
        if sleutel in f:
            return omzet(f[sleutel])
    if "nullValue" in f:
        return None
    if "timestampValue" in f:
        return f["timestampValue"]
    if "arrayValue" in f:
        return [plat(v) for v in f["arrayValue"].get("values", [])]
    if "mapValue" in f:
        return {k: plat(v) for k, v in f["mapValue"].get("fields", {}).items()}
    return {k: plat(v) for k, v in f.items()}


# ------------------------------------------------------------------ hulpjes

def pad(naam):
    """Een webadres uit de naam: 'Mini Lotus Biscoff' -> 'mini-lotus-biscoff'."""
    kaal = unicodedata.normalize("NFKD", naam).encode("ascii", "ignore").decode()
    kaal = re.sub(r"[^a-zA-Z0-9]+", "-", kaal).strip("-").lower()
    return kaal or "koekje"


def ont(t):
    """Tekens die in HTML iets anders betekenen onschadelijk maken."""
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def euro(n):
    n = float(n)
    heel = round(n * 100) % 100 == 0
    return "&euro;&nbsp;" + (str(int(round(n))) if heel else ("%.2f" % n).replace(".", ","))


def heeftTekst(k):
    t = (k.get("kort") or "").strip()
    return len(t) >= 25 and not any(p in t.lower() for p in PLAATSHOUDERS)


def allergenen(k):
    if k.get("id") in BEVAT_NOTEN:
        return ("dit koekje bevat tarwe (gluten), ei, melk, soja en <strong>noten</strong>. "
                "Zara bakt in een gewone keuken waar ook andere noten liggen, dus "
                "kruisbesmetting met andere noten is niet uit te sluiten.")
    staart = (" Er zit geen noot in, maar Zara bakt in een gewone keuken waar ook noten "
              "liggen, dus kruisbesmetting is niet uit te sluiten."
              if k.get("id") in NOTENVRIJ else
              " Zara bakt in een gewone keuken waar ook noten liggen, dus kruisbesmetting "
              "is niet uit te sluiten.")
    return "dit koekje bevat tarwe (gluten), ei, melk en soja." + staart


def maat(k):
    stuk = "%d g deeg" % int(k.get("gram") or 120)
    cm = k.get("cm")
    if cm:
        stuk += " &middot; &oslash; %s cm" % str(cm).rstrip("0").rstrip(".").replace(".", ",")
    return stuk


def bollen(n):
    try:
        n = max(0, min(5, int(n)))
    except (TypeError, ValueError):
        n = 0
    return "".join('<i class="bol aan"></i>' if i < n else '<i class="bol"></i>'
                   for i in range(5))


# -------------------------------------------------------------- de pagina's

SJABLOON = u'''<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<!-- DEZE PAGINA IS GEMAAKT DOOR scripts/koekpaginas.py. Pas hem niet met de
     hand aan: draai dat script opnieuw, anders is je wijziging de volgende
     keer weg. De naam, de tekst, de maat en de prijs komen uit de portal,
     zodat hier nooit iets anders staat dan in de winkel. -->

<title>%(titel)s</title>
<meta name="description" content="%(meta)s">
<link rel="canonical" href="%(web)s/koekjes/%(pad)s/">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">

<meta property="og:type" content="product">
<meta property="og:site_name" content="De Koekenbakker">
<meta property="og:locale" content="nl_NL">
<meta property="og:title" content="%(ogtitel)s">
<meta property="og:description" content="%(kort)s">
<meta property="og:url" content="%(web)s/koekjes/%(pad)s/">
<meta property="og:image" content="%(web)s/%(deel)s">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">

<link rel="icon" href="/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,300..800&amp;family=Figtree:wght@300..800&amp;display=swap">
<link rel="stylesheet" href="/koekjes/koekje.css">
</head>
<body>

<header class="balk">
  <div class="wrap">
    <a class="merk" href="/"><img src="/logo.png" alt=""><b>De Koekenbakker</b></a>
    <a class="terug" href="/#koekjes">&larr; Alle koekjes</a>
  </div>
</header>

<main class="wrap">

  <nav class="kruimels" aria-label="Kruimelpad">
    <a href="/">Home</a><span>&rsaquo;</span>
    <a href="/#koekjes">Koekjes</a><span>&rsaquo;</span>
    %(naam)s
  </nav>

  <div class="kop">
    <div class="plaat">%(plaat)s</div>
    <div>
      <h1>%(naam)s</h1>
      <p class="ondertitel">%(vlag)sVers gebakken in Oud-Beijerland, elke week een nieuwe
        batch.</p>

      <div class="prijsrij">
        <span class="prijs">%(prijs)s</span>
        <span class="bijprijs">%(bij)s</span>
      </div>
      <p class="maat">%(maat)s</p>

      <a class="knop" href="/#koekjes">Bestellen in de winkel</a>
%(meters)s
    </div>
  </div>

  <section class="blok">
    <h2>Wat erin zit</h2>
    <p>%(kort)s</p>
    <p>Ze gaan dezelfde dag de oven in als je ze ophaalt, dus je neemt ze vers mee:
      buitenkant krokant, vanbinnen nog een beetje zacht.</p>
  </section>

  <section class="blok">
    <h2>Zo bestel je</h2>
    <p>Bestellen gaat via de winkel op de voorpagina. Je kiest je koekjes, je vult je naam
      en mailadres in, en je krijgt een bevestiging zodra Zara de bestelling heeft gezien.
      Er wordt <strong>elke week vers gebakken</strong>; tot welk moment je nog mee kunt in
      de batch van deze week staat <a href="/#vragen">bij de vragen</a>, want dat hangt van
      de bakdag af.</p>
    <p><strong>Allergenen:</strong> %(allergenen)s Heb je een allergie, zet het dan bij je
      bestelling in het opmerkingenveld.</p>
    <p><a href="/#vragen">Alle vragen over bestellen en ophalen &rarr;</a></p>
  </section>
%(anderen)s
</main>

<footer class="voet">
  <div class="wrap">
    <address>
      <strong>De Koekenbakker</strong><br>
      %(adres)s<br>
      <a href="mailto:%(mail)s">%(mail)s</a>
    </address>
    <p class="los">Ophalen in Oud-Beijerland, de Hoeksche Waard en omstreken.</p>
  </div>
</footer>

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": %(jnaam)s,
  "description": %(jkort)s,
  "image": "%(web)s/%(foto)s",
  "url": "%(web)s/koekjes/%(pad)s/",
  "category": "Koekjes",
  "brand": { "@type": "Brand", "name": "De Koekenbakker" },
  "weight": { "@type": "QuantitativeValue", "value": %(gram)d, "unitCode": "GRM" },
  "offers": {
    "@type": "Offer",
    "price": "%(jprijs)s",
    "priceCurrency": "EUR",
    "availability": "https://schema.org/InStock",
    "url": "%(web)s/#koekjes",
    "seller": { "@id": "%(web)s/#zaak" }
  }
}
</script>

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "%(web)s/" },
    { "@type": "ListItem", "position": 2, "name": "Koekjes", "item": "%(web)s/#koekjes" },
    { "@type": "ListItem", "position": 3, "name": %(jnaam)s }
  ]
}
</script>

</body>
</html>
'''


def metersblok(k):
    smaak = k.get("smaak") or {}
    if not isinstance(smaak, dict) or not smaak:
        return ""
    rijen = []
    for naam in list(smaak.keys())[:4]:
        n = smaak[naam]
        rijen.append('        <div class="meter"><span class="naam">%s</span>\n'
                     '          <span class="bollen" role="img" aria-label="%s: %s van de 5">%s</span>\n'
                     '        </div>' % (ont(naam), ont(naam), n, bollen(n)))
    return '\n      <div class="meters">\n' + "\n".join(rijen) + "\n      </div>\n"


def anderenblok(deze, allemaal):
    rest = [k for k in allemaal if k["_pad"] != deze]
    if not rest:
        return ""
    rijen = []
    for k in rest:
        beeld = ('<img src="/%s" width="150" height="150" loading="lazy" alt="">'
                 % k["_foto"]) if k.get("_foto") else ""
        rijen.append('      <a href="/koekjes/%s/">%s%s</a>'
                     % (k["_pad"], beeld, ont(k["naam"])))
    return ('\n  <section class="blok">\n    <h2>De andere smaken</h2>\n'
            '    <div class="anderen">\n' + "\n".join(rijen) + "\n    </div>\n  </section>\n")


def schrijfPagina(k, allemaal, prijzen):
    naam = k["naam"]
    titel = "%s bestellen in Oud-Beijerland \u00b7 De Koekenbakker" % naam
    meta = "Handgebakken %s uit Oud-Beijerland. %s" % (naam.lower(), k["kort"])
    if len(meta) > 155:
        meta = meta[:152].rsplit(" ", 1)[0] + "\u2026"

    stuk = float(k.get("prijs") or prijzen.get("stukPrijs") or 0)
    aantal, samen = prijzen.get("bundelAantal"), prijzen.get("bundelPrijs")
    bij = ("of %s koekjes voor %s" % (aantal, euro(samen))) if aantal and samen else ""

    tekst = SJABLOON % dict(
        web=WEB, pad=k["_pad"], foto=k["_foto"] or "logo.png",
        plaat=('\n      <img src="/%s" width="300" height="300" decoding="async" alt="%s">\n    '
               % (ont(k["_foto"]), ont("%s van De Koekenbakker, vers gebakken in "
                                       "Oud-Beijerland" % naam))) if k.get("_foto") else "",
        naam=ont(naam), titel=ont(titel),
        ogtitel=ont("%s bestellen in Oud-Beijerland" % naam), meta=ont(meta),
        kort=ont(k["kort"]),
        alt=ont("%s van De Koekenbakker, vers gebakken in Oud-Beijerland" % naam),
        vlag=("<strong>%s.</strong> " % ont(k["vlag"])) if k.get("vlag") else "",
        prijs=euro(stuk), bij=bij, maat=maat(k), meters=metersblok(k),
        allergenen=allergenen(k), anderen=anderenblok(k["_pad"], allemaal),
        adres=ADRES, mail=MAIL, deel=DEEL,
        gram=int(k.get("gram") or 120), jprijs="%.2f" % stuk,
        jnaam=json.dumps(naam, ensure_ascii=False),
        jkort=json.dumps(k["kort"], ensure_ascii=False))

    map_ = os.path.join(HIER, "koekjes", k["_pad"])
    if not os.path.isdir(map_):
        os.makedirs(map_)
    io.open(os.path.join(map_, "index.html"), "w", encoding="utf-8").write(tekst)


# --------------------------------------------------- de kaarten op de voorpagina

def schrijfKaarten(koekjes, prijzen):
    """Vervangt het blok met koekjes in de kale HTML van index.html."""
    kaarten = []
    for k in koekjes:
        stuk = float(k.get("prijs") or prijzen.get("stukPrijs") or 0)
        tags = k.get("tags") or []
        meta = "".join("<i>%s</i>" % ont(t) for t in tags[:4])
        kop = ont(k["naam"])
        if k.get("_pad"):
            kop = '<a href="/koekjes/%s/">%s</a>' % (k["_pad"], kop)
        beeld = ""
        if k.get("_foto"):
            beeld = ('<img src="%s" alt="%s" width="300" height="300" loading="lazy" '
                     'decoding="async">'
                     % (ont(k["_foto"]),
                        ont("%s van De Koekenbakker, vers gebakken in Oud-Beijerland"
                            % k["naam"])))
        # Een voorbeeldtekst uit de portal hoort hier niet: die zou Google
        # als omschrijving van het koekje lezen. Dan liever geen zin.
        regel = ('          <p class="omschrijving">%s</p>\n' % ont(k["kort"])) \
            if heeftTekst(k) else ""
        kaarten.append(
            '      <article class="kaart toon">\n'
            '        <div class="koek-slot"><span class="koek-plek" data-koek="%(id)s">'
            '%(beeld)s</span></div>\n'
            '        <div class="kaart-tekst">\n'
            '          <h3>%(kop)s</h3>\n'
            '%(regel)s'
            '          %(meta)s\n'
            '        </div>\n'
            '        <div class="kaart-voet"><span class="prijs">%(prijs)s'
            '<small>%(maat)s</small></span></div>\n'
            '      </article>' % dict(
                id=ont(k.get("id") or ""), beeld=beeld, kop=kop, regel=regel,
                meta=('<div class="meta">%s</div>' % meta) if meta else "",
                prijs=euro(stuk), maat=maat(k)))

    blok = (MARKER_START + "\n"
            "<!-- De koekjes staan hier ook gewoon in de HTML, en niet alleen in het\n"
            "     JavaScript. Zo leest een zoekmachine die geen JavaScript draait de\n"
            "     smaken en de prijzen ook. Zodra het echte assortiment binnen is,\n"
            "     vervangt tekenKaarten() dit blok in zijn geheel.\n\n"
            "     Niet met de hand bijwerken: dit komt uit scripts/koekpaginas.py,\n"
            "     dat het echte assortiment ophaalt. Draai dat opnieuw als er iets\n"
            "     verandert, anders leest Google een oude lijst. -->\n"
            + "\n".join(kaarten) + "\n      " + MARKER_EIND)

    P = os.path.join(HIER, "index.html")
    s = io.open(P, encoding="utf-8").read()
    if MARKER_START in s and MARKER_EIND in s:
        a, b = s.index(MARKER_START), s.index(MARKER_EIND) + len(MARKER_EIND)
        s = s[:a] + blok + s[b:]
    else:
        kop = '<div class="koekjes" id="koekjes">'
        a = s.index(kop) + len(kop)
        b = s.index("\n      </div>\n    </div>", a)
        s = s[:a] + "\n" + blok + s[b:]
    io.open(P, "w", encoding="utf-8").write(s)
    return len(kaarten)


def schrijfPaden(koekjes):
    """Zet in index.html welke koekjes een eigen pagina hebben.

    De winkel tekent zijn kaarten met JavaScript en moet weten waar hij
    naartoe mag linken. Een koekje zonder pagina hoort geen link te krijgen,
    anders klikt iemand naar een lege pagina."""
    regels = ",\n".join('  %s: "%s"' % (json.dumps(k.get("id") or ""), k["_pad"])
                        for k in koekjes)
    blok = (PADEN_START + "\n"
            "// Welke koekjes een eigen pagina hebben. Niet met de hand bijwerken.\n"
            "const KOEKPADEN = {\n" + regels + "\n};\n" + PADEN_EIND)
    P = os.path.join(HIER, "index.html")
    s = io.open(P, encoding="utf-8").read()
    if PADEN_START not in s or PADEN_EIND not in s:
        sys.exit("De merktekens voor KOEKPADEN staan niet in index.html.")
    a, b = s.index(PADEN_START), s.index(PADEN_EIND) + len(PADEN_EIND)
    io.open(P, "w", encoding="utf-8").write(s[:a] + blok + s[b:])


def schrijfOmschrijving(koekjes):
    """De omschrijving in de <head> van de voorpagina bijwerken.

    Dat is de zin die in Google onder de titel staat en die in WhatsApp op
    de deelkaart verschijnt. Daar hoorden de koekjes in die nu te koop zijn,
    niet die van een half jaar geleden."""
    namen = [k["naam"] for k in koekjes]
    if not namen:
        return None
    if len(namen) == 1:
        lijst = namen[0]
    else:
        lijst = ", ".join(namen[:-1]) + " en " + namen[-1]
    zin = ("Handgebakken koekjes uit Oud-Beijerland: %s. Elke week vers uit de oven, "
           "ophalen in de Hoeksche Waard." % lijst)
    if len(zin) > 158:
        # Te lang knipt Google af; dan maar zonder de opsomming.
        zin = ("Handgebakken koekjes uit Oud-Beijerland, elke week vers uit de oven. "
               "Bestellen en ophalen in de Hoeksche Waard.")

    P = os.path.join(HIER, "index.html")
    s = io.open(P, encoding="utf-8").read()
    for naam, soort in (("description", "name"), ("og:description", "property"),
                        ("twitter:description", "name")):
        patroon = r'(<meta %s="%s" content=")[^"]*(")' % (soort, re.escape(naam))
        s, n = re.subn(patroon, lambda m: m.group(1) + ont(zin) + m.group(2), s, count=1)
        if not n:
            sys.exit("De regel voor %s staat niet in index.html." % naam)
    io.open(P, "w", encoding="utf-8").write(s)
    return zin


def schrijfSitemap(koekjes):
    rijen = ['  <url>\n    <loc>%s/</loc>\n    <changefreq>weekly</changefreq>\n'
             '    <priority>1.0</priority>\n  </url>' % WEB]
    for k in koekjes:
        rijen.append('  <url><loc>%s/koekjes/%s/</loc><changefreq>monthly</changefreq>'
                     '<priority>0.8</priority></url>' % (WEB, k["_pad"]))
    io.open(os.path.join(HIER, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!-- Gemaakt door scripts/koekpaginas.py. Niet met de hand bijwerken. -->\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(rijen) + "\n</urlset>\n")


def ruimOp(houden):
    """Pagina's weghalen van koekjes die niet meer in de winkel staan."""
    map_ = os.path.join(HIER, "koekjes")
    weg = []
    for naam in sorted(os.listdir(map_)):
        vol = os.path.join(map_, naam)
        if os.path.isdir(vol) and naam not in houden:
            for f in os.listdir(vol):
                os.remove(os.path.join(vol, f))
            os.rmdir(vol)
            weg.append(naam)
    return weg


# ----------------------------------------------------------------------- hoofd

def main():
    assortiment, prijzen = doc("assortiment"), doc("prijzen")
    rauw = assortiment.get("koekjes") or []
    if not rauw:
        sys.exit("Het assortiment is leeg; er valt niets te schrijven.")

    goed, zonder = [], []
    for k in rauw:
        if not isinstance(k, dict) or not k.get("naam"):
            continue
        k["_pad"] = pad(k["naam"])
        k["_foto"] = "koek-%s.webp" % (k.get("id") or "")
        if not os.path.exists(os.path.join(HIER, k["_foto"])):
            # Zara's eigen foto staat in Firestore, niet in deze map. Dan hier
            # maar geen plaatje: het logo neerzetten alsof het het koekje is,
            # is misleidend, en de winkel tekent er zelf toch een.
            k["_foto"] = None
        (goed if heeftTekst(k) else zonder).append(k)

    for k in goed:
        schrijfPagina(k, goed, prijzen)
        print("  pagina  /koekjes/%s/" % k["_pad"])
    for k in zonder:
        k["_pad"] = None          # geen pagina, dus ook geen link ernaartoe
        print("  GEEN pagina voor %r: daar staat nog geen omschrijving bij." % k["naam"])

    for naam in ruimOp(set(k["_pad"] for k in goed)):
        print("  weggehaald /koekjes/%s/ (staat niet meer in de winkel)" % naam)

    n = schrijfKaarten(rauw, prijzen)
    schrijfPaden(goed)
    schrijfSitemap(goed)
    zin = schrijfOmschrijving([k for k in rauw if k.get("naam")])
    if zin:
        print("  omschrijving (%d tekens): %s" % (len(zin), zin))
    print("\n%d koekjes in de winkel, %d met een eigen pagina." % (n, len(goed)))
    if zonder:
        print("Vul de omschrijving in de portal aan, dan krijgen die er ook een.")


if __name__ == "__main__":
    main()
