# 🍪 De Koekenbakker

De webshop van **Zara** — verse koekjes, één bakdag per week.
Speels van vorm, rustig van kleur: de hele site staat in vier beigetinten — papier, room,
zand en een tint dieper voor de banden — met walnoot als enige accent.

De twee andere ontwerprichtingen die we hebben uitgewerkt staan nog in de oude repo:
[koekenbakker-studio](https://github.com/Blockionaire/First-series-of-apps-JP/tree/claude/de-koekenbakker-website-g9yhz8/koekenbakker-studio)
(strak en editorial) en
[koekenbakker-pocket](https://github.com/Blockionaire/First-series-of-apps-JP/tree/claude/de-koekenbakker-website-g9yhz8/koekenbakker-pocket)
(donker en mobiel). De andere twee richtingen staan in
[`koekenbakker-studio/`](../koekenbakker-studio/) (strak en editorial) en
[`koekenbakker-pocket/`](../koekenbakker-pocket/) (donker en mobiel).

**🔗 De site staat live op:**
👉 https://dekoekenbakkerzara.nl

Eén bestand, geen build, geen server: `index.html` bevat de hele site (opmaak, tekeningen en
logica). Open 'm lokaal met dubbelklikken of zet 'm op GitHub Pages.

---

## Wat er op de site staat

- **Laadscherm** — een koekje dat in de oven ligt terwijl de pagina inlaadt.
- **Koekjescursor** — op laptop en desktop volgt een koekje je muis en laat kruimels achter.
  Uit te zetten onderaan de pagina; de keuze wordt onthouden.
- **Hero** — een groot koekje dat langzaam rondjes draait, met vijf kleintjes die er in
  twee banen omheen cirkelen. Op de telefoon schaalt het hele tafereel mee en staat het
  boven de kop.
- **Assortiment** — vijf koekjes met prijs, gewicht, allergenen en een smaakmeter, plus een
  zesde kaart voor het koekje dat eraan komt: de foto staat er vervaagd op met een slotje,
  zodat je wel ziet dát er iets aankomt maar niet wat. Die kaart staat in `BINNENKORT`,
  vlak onder de lijst met koekjes; op `null` zetten laat hem verdwijnen, en zodra het koekje
  echt te koop is zet je 'm gewoon in `KOEKJES` met een prijs erbij. Zodra
  een koekje in je mandje ligt wordt de knop *In mandje* een telletje met een min en een
  plus, zodat je op de kaart zelf ziet hoeveel je ervan neemt.
  Tik op een koekje en er gaat een hap uit. Na de tweede hap is het koekje op: je ziet
  'm nog even zo liggen, en dan komt er een knipoog en ligt er weer een heel koekje.
- **Combideal: 4 voor € 12** — vier gleuven die meelopen met je mandje. Los kost een koekje
  € 3,25; bij elke vier die erin liggen gaat er € 1 van het totaal af, zichtbaar als een
  eigen regel in het mandje. De smaken mogen vrij door elkaar.
- **Verrassingsbox** — naast *Stel je box samen* staat *Kies verrassingsbox*: daar klapt een
  paneeltje open met drie maten, elk met een eigen ronde prijs: 4 koekjes voor € 12,
  5 voor € 15 en 6 voor € 18. De knop in de hero brengt je naar datzelfde paneeltje. Wat
  erin zit blijft een verrassing: in het mandje staat alleen *1× Verrassingsbox* met het
  aantal koekjes eronder. Die prijs staat er al in, dus de combideal rekent alleen over de
  koekjes die je zelf uitkiest — anders zou de korting er dubbel afgaan.
- **Bakdag** — een aftelklok naar de eerstvolgende bakdag (standaard vrijdag 16:00).
- **Volg je bestelling** — een klant vult zijn bestelnummer in en ziet waar zijn koekjes
  zijn: binnengekomen, bevestigd, gebakken, ingepakt of opgehaald, met een tekening en een
  animatie per stap. Die stand volgt rechtstreeks de status die jij in de portal zet. Je kunt
  ook een directe link sturen: `dekoekenbakkerzara.nl/?code=K7P2` opent die bestelling meteen.
  De klant wordt bij naam gegroet en ziet wanneer hij kan ophalen. Na de zaterdag van zijn
  eigen week verdwijnt een bestelling uit de volgfunctie, en het weekbericht ruimt de oude
  standen dan ook echt op.

  Een bestelnummer raak je zo niet kwijt: op het apparaat waarmee besteld is staat het de
  volgende keer vanzelf ingevuld, in het bedankje zit een knop die de volglink kopieert, en
  het berichtje dat Zara vanuit de portal stuurt heeft het nummer en die link erin.
- **Over Zara** — de tekst staat nog op een plaatshouder, en in de polaroid staat een Z met
  een koekje. Zet een foto in de map met de naam **`foto-zara.jpg`** en die komt er vanzelf
  in te staan; is er geen foto, dan blijft de Z staan. De tekst zelf staat gewoon in
  `index.html`, met een commentaarregel erboven die aanwijst waar.
- **Reviews** (met een link terug naar het assortiment) — de kaartjes zijn nog leeg. In
  `index.html` staat een voorbeeldkaartje in commentaar klaar; haal dat uit het commentaar
  en de plaatshoudertekst weg zodra de eerste reacties binnen zijn.
- **Vragenlijst** met de veelgestelde vragen.
- **Mandje** — schuift open vanaf de rechterkant, onthoudt zichzelf tussen bezoeken
  (localStorage) en zet de bestelling klaar als berichtje. Naam en e-mailadres zijn
  verplicht, een telefoonnummer mag erbij; ontbreekt er iets, dan springt het veld in het
  rood en gaat de bestelling niet weg. Het adres wordt kort nagekeken op de typfouten die
  mensen echt maken. Je gegevens blijven op je eigen apparaat staan, zodat je ze de
  volgende keer niet opnieuw hoeft in te tikken.
- **Afhaalmoment** — bestellen gaat altijd op afhalen; je kiest een tijdslot op
  zaterdagochtend (met de datum erbij), of "maakt me niet uit". Bezorgen zit er voorlopig
  niet in. Wil je er een dag bij, zet die er dan bij in `afhaalmomenten`: `dagNr` 5 is
  vrijdag, 6 is zaterdag.
- **Bestelbalk onderaan** op de telefoon, zodat bestellen altijd één tik weg is.

Alle vijf de koekjes staan er met een echte foto op: `koek-oreo.webp`,
`koek-stroopwafel.webp`, `koek-lotus.webp`, `koek-kinder.webp` en `koek-chocchip.webp`.
Die foto's zijn vrijgesneden (geen achtergrond) en vierkant, zodat ze op elke ondergrond
werken. Welke foto bij welk koekje hoort staat in `KOEKJES` achter `foto:`.

Haal je die regel weg, dan valt dat koekje terug op de tekening in code (SVG) die er nog
altijd onder zit: elk koekje heeft een eigen `seed`, waardoor de brokken chocolade er per
smaak anders uitzien maar altijd hetzelfde blijven. Foto of tekening maakt verder niets
uit — de happen werken op allebei, want de foto gaat door hetzelfde masker heen.

---

## Aanpassen

Bovenaan het `<script>`-blok in `index.html` staat één instellingenblok:

```js
const CONFIG = {
  whatsapp: "",                  // bijv. "31612345678" — landcode, geen + of spaties
  email: "hoi@dekoekenbakker.nl",
  stad: "de Hoeksche Waard",     // hier haal je de koekjes op
  stukPrijs: 3.25,               // wat één los koekje kost
  bundelAantal: 4,               // bij zoveel koekjes geldt de deal
  bundelPrijs: 12.00,            // en dan betaal je dit voor die vier
  bakdag: 5,                     // 0 = zondag, 5 = vrijdag
  bakuur: 9,
  sluitdag: 4,                   // bestellen kan tot donderdag…
  sluituur: 22,                  // …22:00; daarna schuift alles een week op
  toonRestVanaf: 10,             // pas zoveel koekjes over noem je het aantal
  boxen: [                       // de verrassingsbox: maat en prijs
    {koekjes: 4, prijs: 12.00},
    {koekjes: 5, prijs: 15.00},
    {koekjes: 6, prijs: 18.00}
  ],
  maxPerBestelling: 20,          // daarboven eerst even overleggen
  weekLimiet: 100,               // zoveel koekjes kun je in één week bakken
  alBesteld: 0,                  // hoeveel er deze week al besteld zijn — zelf bijhouden
  afhaalKeuze: true,             // op false: geen vaste tijdsloten, je spreekt het zelf af
  afhaalmomenten: [
    {dagNr: 6, tijden: ["10:00 – 11:00", "11:00 – 12:00"]}
  ]
};
```

Bakdag, baktijd en sluitmoment zijn ook **per week in de portal** in te stellen; wat daar
staat gaat voor op de waarden hierboven, die alleen nog het vangnet zijn. De afhaalmomenten
rekenen zichzelf uit vanaf de eerstvolgende bakdag: `dagNr` 5 is
vrijdag, 6 is zaterdag. Wil je geen tijdsloten aanbieden, zet dan `afhaalKeuze` op
`false` — het hele blok verdwijnt dan uit het bestelformulier en je spreekt het
moment af in je bevestiging. Verandert de combideal, dan pas je `stukPrijs`,
`bundelAantal` en `bundelPrijs` aan — alle teksten en bedragen op de site rekenen daarmee
mee. In `boxen` zet je welke verrassingsboxen je aanbiedt, elk met zijn eigen prijs;
een maat eruit halen of er eentje bij zetten mag.

**Nog invullen voordat de site echt live gaat:**

1. `whatsapp` — zolang dit leeg is, gaat een bestelling via e-mail in plaats van WhatsApp.
2. `email` en `stad`.
3. De Instagram- en TikTok-links in de footer (staan nu op `#`).
4. `weekLimiet` — hoeveel koekjes je in één week aankunt (nu 100).
4. De teksten over Zara en de drie reviews — die zijn nu als voorbeeld ingevuld.

Een koekje toevoegen of veranderen doe je in de lijst `KOEKJES`: naam, prijs, gewicht,
omschrijving, labels, smaakmeter (1 t/m 5), en de kleuren van het deeg, de korst en de
chocoladebrokken. Zet je er een zesde bij, dan schuift het raster vanzelf mee.

---

## Hoe druk is het op de site

De site houdt zelf bij hoe druk het is: per dag één rijtje turven in de database. Hoe vaak
de site geopend is, hoeveel verschillende bezoeken dat waren, hoe vaak er een mandje
openging, hoe vaak er besteld is, hoe vaak iemand zijn bestelling volgde, waar bezoekers
vandaan kwamen (Instagram, een appje, Google, TikTok of rechtstreeks) en of het een telefoon
was. Zara ziet dat terug in de portal onder **Data**.

Daar zit niets persoonlijks in: geen namen, geen IP-adressen, geen nummer waarmee je iemand
over andere websites heen kunt volgen, en er gaat niets naar een ander bedrijf. Om een
bezoek niet dubbel te tellen zet de site één vlaggetje in `sessionStorage`, dat bij het
sluiten van het tabblad verdwijnt. Daarom is er ook geen cookiemelding nodig.

Lezen mag alleen Zara; een bezoeker mag alleen turven, en elk getal kan per keer maar één
omhoog. Zo kan niemand de cijfers opblazen of wissen.

---

## Een actie draaien

Bovenin het `<script>`-blok van `index.html` staat een blokje `ACTIE`. Daarmee zet je een
tijdelijke actie aan zonder ergens anders iets aan te raken:

```js
const ACTIE = {
  aan: true,
  tot: "2026-10-24",            // laatste dag; leeg laten = tot je 'm zelf uitzet
  naam: "Herfstactie",
  banner: "Herfstactie · deze week alle koeken € 2,95 per stuk",
  stukPrijs: 2.95,              // wat een koekje tijdens de actie kost
  kop: "Alle koekjes € 2,95.",
  lead: "…",                    // de tekst in het actievak
  mandje: "…",                  // de regel boven je mandje
  sticker: "…",                 // het stickertje bij het assortiment
  faq: "…"                      // het bericht boven de vraag over de combideal
};
```

Staat `aan` op `true`, dan verschijnt de balk bovenaan, krijgt elk koekje zijn oude prijs
doorgestreept met de actieprijs ernaast, geldt de actieprijs ook voor de koekjes in een
verrassingsbox, en vervalt de combideal — in het mandje komt er dan één regel met de
actienaam en het bedrag dat eraf gaat. **Uitzetten doe je met die ene regel `aan: false`**,
of je laat `tot` het werk doen: na die dag stopt de actie vanzelf.

Zet dezelfde `ACTIE` ook in `bestellingen/index.html` (bovenin, bij de prijzen), anders
rekent de portal met de gewone prijzen voor bestellingen die je daar zelf invoert.

---

## Grenzen aan een bestelling

Twee rem­men, zodat je nooit meer toezegt dan je kunt bakken:

1. **Meer dan 20 koekjes in één bestelling** (`maxPerBestelling`) — de verstuurknop gaat
   op slot en er verschijnt: *"Meer dan 20 koekjes? Neem even contact met me op, dan plan
   ik het samen met je in."* Daaronder staat een knop die een kort berichtje voor je
   klaarzet met wat de klant in gedachten heeft, zodat je het met elkaar kunt afspreken.
2. **Het weeklimiet** (`weekLimiet`, standaard 100) — past de bestelling niet meer in de
   batch van deze week, dan gaat de knop op slot. Hoeveel er nog vrij zijn staat nergens
   op de site: dat getal krijgt een bezoeker pas te zien als het écht krap is, namelijk als
   er nog **10 of minder** over zijn (`toonRestVanaf`) én zijn mandje groter is dan dat.
   Daarboven blijft het bij *"Deze week zit bijna vol — stuur me even een berichtje."*

**Hoe het weeklimiet weet hoe vol de week zit**, hangt ervan af of je de database hebt
aangezet (zie hieronder):

- **Zonder database** telt de site niets; `alBesteld` is een getal dat je zelf bijhoudt.
  Zet het na elke bevestigde bestelling hoger en elke maandag weer op `0`.
- **Met database** telt elke bestelling automatisch mee, over alle klanten heen, en zet de
  webshop zichzelf op slot zodra de week vol is. `weekLimiet` en `alBesteld` zijn dan
  alleen nog het vangnet voor als de verbinding wegvalt; het echte limiet zet je in de
  portal.

---

## De database en de bestellingenportal

Vul je [`firebase-config.js`](firebase-config.js) in, dan gebeurt er drie dingen:

1. elke bestelling wordt opgeslagen, dus je raakt er nooit meer een kwijt in je berichten;
2. het weeklimiet telt vanzelf mee over alle klanten heen;
3. de bestellingen komen live binnen in de portal:
   [`bestellingen/`](bestellingen/).

Daar staat ook hoe je het project aanmaakt, in zes stappen, plus de beveiligingsregels die
je één keer moet plakken. Let op: sinds "Volg je bestelling" erbij zit staat er een stukje
bij in die regels, dus die moeten opnieuw gepubliceerd worden. Zonder die invulling werkt de webshop precies zoals hiervoor:
bestellingen komen als berichtje binnen via WhatsApp of e-mail.

---

## Bestellen — hoe het werkt

De site verwerkt geen betalingen. Zodra de verbinding met Firebase staat, gaat een
bestelling **rechtstreeks naar de bestellijst** in de portal: de klant krijgt een
bevestiging met een bestelnummer op het scherm, en jij ziet 'm live binnenkomen onder
*Bestellingen → Nieuw*. Er gaat dus geen appje of mailtje meer heen en weer.

Twee uitzonderingen, allebei met opzet:

- **Zonder verbinding** (zolang `firebase-config.js` leeg is, of als het opslaan hapert)
  valt de site terug op het oude gedrag: de bestelling wordt als berichtje klaargezet in
  WhatsApp of de mail. Zo gaat een bestelling nooit verloren.
- **Bij meer dan 20 koekjes of een volle week** gaat de knop op slot en kan de klant een
  berichtje sturen om te overleggen. Dat is geen bestelling maar een vraag.

> Zara krijgt een melding zodra er een bestelling binnenkomt — die zet ze zelf aan in de
> portal — en elke donderdag om 20:00 een mail met het bakbriefje en alle bestellingen van
> die week.

### De bevestigingsmail naar de klant

Zet je een bestelling in de portal op **Bevestigd**, dan krijgt de klant vanzelf een mailtje:
bedankt, Zara heeft 'm goedgekeurd, met het besteloverzicht, het bestelnummer, het
ophaalmoment met adres en een knop naar de besteltracker.

Dat doet `scripts/bevestigingsmail.py`, dat overdag elke tien minuten draait bij GitHub
Actions (`.github/workflows/bevestigingsmail.yml`). GitHub kan niet reageren op een
wijziging in Firestore, dus kijkt die taak er zelf op; er zit dus een paar minuten tussen
het bevestigen en het mailtje. 's Nachts draait hij niet — wat je laat bevestigt gaat de
volgende ochtend weg.

Hij gebruikt dezelfde secrets als het weekbericht (`FIREBASE_SA`, `MAIL_AFZENDER`,
`MAIL_WACHTWOORD`), dus er hoeft niets nieuws te worden ingesteld. Dubbel kan niet: na het
versturen komt er `mailVerstuurd` bij de bestelling te staan. In de portal zie je bij elke
bestelling of de mail eruit is, naar welk adres, of waarom het niet lukte.

Bestellingen die je met de hand invoert krijgen alleen een mailtje als je er een
e-mailadres bij zet. Bestellingen ouder dan drie weken slaat hij over, en bestellingen van
voor 10 december 2026 — de dag dat de bevestigingsmail er kwam — helemaal. Anders zouden
klanten van daarvoor ineens een bevestiging krijgen voor koekjes die ze allang hebben
opgehaald. Die datum staat als `MAIL_VANAF` in het script.

**Meteen in plaats van binnen tien minuten.** In `vercel/` staat een klein functietje dat
de portal rechtstreeks kan aanroepen; dan is de mail binnen een seconde weg. Het is een
extraatje: zet je het niet op, dan werkt alles gewoon via de taak hierboven. Hoe je het
opzet staat in `vercel/README.md`; daarna zet je het adres in
`bestellingen/firebase-config.js` bij `bevestigingsApi`. Gaat die weg om wat voor reden
dan ook niet, dan vangt de taak bij GitHub het alsnog op.

Wil je later echt online afrekenen, dan is een betaallink (Mollie, Tikkie) de kleinste stap:
die kan als extra knop naast "Bestelling versturen".

## Gevonden worden

De site vertelt zoekmachines nu wie ze is. Wat erin zit en waar je het aanpast:

- **De titel, de omschrijving en het deelvoorbeeld** staan vast in de `<head>` van
  `index.html`. Het plaatje dat verschijnt als iemand de link deelt is
  `deel-koekenbakker-4.jpg` (1200×630).
- **Wil je een ander deelplaatje?** Geef het nieuwe bestand een nieuw nummer
  (`deel-koekenbakker-5.jpg`) en pas de drie regels in `index.html` aan die naar het oude
  wijzen. Dat nieuwe nummer is geen smaak maar noodzaak: WhatsApp en Facebook onthouden
  een plaatje bij een adres, soms wekenlang, dus onder dezelfde naam blijven ze het oude
  tonen. De poster zelf is te openen en aan te passen in `ontwerp/deelposter.html`; hij is
  opgebouwd uit `logo-rond.png`, `foto-zara.jpg` en de gewone foto's van de koekjes, dus
  tekst veranderen kost niets. Bovenin dat bestand staat ook hoe je de uitsnede van de
  foto verschuift.
- **De gegevens voor Google** (wat voor zaak, waar, welke plaatsen, wat er te koop is)
  worden opgebouwd door `zaakgegevens()`, uit `CONFIG` en het echte assortiment. Zo kan het
  nooit uit de pas lopen met wat er op de pagina staat. In `CONFIG` staan daarvoor
  `postcode`, `regio`, `telefoon`, `instagram` en `werkgebied`.
- **Houd het gelijk aan het Google-bedrijfsprofiel.** Naam, adres en plaats moeten daar
  precies hetzelfde staan, anders weet Google niet zeker of het om dezelfde zaak gaat.
- **`telefoon` staat bewust leeg.** Het nummer bij `whatsapp` is een privénummer; in de
  gegevens voor Google zou het machineleesbaar voor iedereen klaarstaan. Komt er een
  zakelijk nummer, zet het dan bij `telefoon`.
- **Een pagina per koekje**, onder `/koekjes/`. De voorpagina kan maar op één
  zoekopdracht mikken; met een eigen adres per koekje heeft elke smaak zijn eigen titel en
  eigen plek in Google. "Lotus Biscoff koekje bestellen" tikken mensen in, "De
  Koekenbakker" nog niet.
- **Die pagina's en de koekjes in de kale HTML worden gemaakt door
  `scripts/koekpaginas.py`.** Dat script haalt het echte assortiment en de echte prijzen
  uit Firestore en schrijft in één keer: de pagina's onder `/koekjes/`, het blok tussen
  `KOEKJES-BEGIN` en `KOEKJES-EINDE` in `index.html`, de lijst `KOEKPADEN` waarmee de
  winkel weet waarheen hij mag linken, en `sitemap.xml`.

  **Draai het telkens als het assortiment of een prijs verandert**, en zet het resultaat in
  git:

      python3 scripts/koekpaginas.py
      python3 -m http.server 8099 &      # vanuit een kopie van de site
      SITE=$(pwd) node scripts/koekmeten.js

  Doe je dat niet, dan verandert er niets aan de winkel zelf — die leest live uit
  Firestore. Maar wat Google zonder JavaScript ziet, loopt dan achter: oude koekjes,
  oude prijzen. Precies daarom houdt niemand die lijst met de hand bij.

  Een koekje waar in de portal nog geen omschrijving bij staat krijgt géén eigen pagina
  en geen tekst in de kale HTML. Het script zegt erbij welke dat zijn. Verzin die tekst
  niet hier; vul hem in de portal in, dan klopt hij overal tegelijk.
- **`robots.txt` en `sitemap.xml`** staan in de map. De portal staat op `Disallow`: een
  inlogscherm hoort niet in de zoekresultaten.

Wat niet in de code zit en wel moet gebeuren: het domein aanmelden bij Google Search
Console (en de sitemap daar indienen), en een Google-bedrijfsprofiel aanmaken. Dat laatste
doet meer voor de vindbaarheid dan alles hierboven bij elkaar.
