# De bevestigingsmail, meteen

Dit mapje is een los projectje bij [Vercel](https://vercel.com) met één functie erin:
`api/bevestiging.js`. Zodra Zara in de portal op **Bevestigen** tikt, roept de portal dit
aan en is het mailtje binnen een seconde weg.

Het is een extraatje, geen voorwaarde. Doe je hier niets, dan werkt alles gewoon: de taak
bij GitHub (`scripts/bevestigingsmail.py`) kijkt overdag elke tien minuten of er bevestigde
bestellingen zonder mailtje zijn en stuurt het alsnog. Deze functie maakt het alleen
*meteen*. Gaat er hier iets mis — geen bereik, Vercel even plat — dan vangt die taak het
op, zonder dat de klant er iets van merkt.

## Hoe het veilig blijft

Er staat geen sleutel van Firebase in dit projectje. De portal stuurt de inlogsleutel mee
waarmee Zara zelf is ingelogd, en daarmee leest de functie de bestelling op. De
beveiligingsregels van Firestore laten dat alleen toe voor de bakker, dus lukt dat lezen,
dan is het echt Zara (of Joost) die op de knop drukte. Iemand anders die dit adres vindt
komt niet verder dan "geen toegang".

Het enige geheim dat hier staat is het app-wachtwoord van de mailbox — hetzelfde dat al in
GitHub staat voor het weekbericht.

## Opzetten, één keer

1. Ga naar [vercel.com](https://vercel.com) en log in met je GitHub-account.
2. **Add New → Project**, kies de repository `de-koekenbakker`, en klik **Import**.
3. Belangrijk: zet bij **Root Directory** dit mapje — `vercel`. Anders probeert Vercel de
   hele website te bouwen.
4. Klap **Environment Variables** open en zet er twee neer:

   | Naam              | Waarde                                               |
   |-------------------|------------------------------------------------------|
   | `MAIL_AFZENDER`   | hetzelfde Gmail-adres als in GitHub                    |
   | `MAIL_WACHTWOORD` | hetzelfde app-wachtwoord als in GitHub                 |

   Plak het wachtwoord gerust met de spaties erin; de functie haalt ze er zelf uit.

5. **Deploy**. Na een halve minuut krijg je een adres, zoiets als
   `https://de-koekenbakker.vercel.app`.
6. Zet dat adres in `bestellingen/firebase-config.js`, met `/api/bevestiging` erachter:

   ```js
   bevestigingsApi: "https://de-koekenbakker.vercel.app/api/bevestiging",
   ```

   Commit en push dat, en klaar. Vanaf dan gaat de mail meteen.

## Nakijken of het werkt

Bevestig een bestelling in de portal. Je krijgt onderin te zien: *"Bevestigd. De mail is
verstuurd naar …"*. In de bestelling zelf staat daarna **Bevestigingsmail · Verstuurd**.

Blijft dat er niet staan, dan is er niets kapot — het mailtje komt dan gewoon via GitHub.
Wil je weten waarom, kijk dan in de console van de browser (daar staat wat er misging) en
bij Vercel onder **Logs**.

## Instellingen die je kunt aanpassen

Alleen nodig als er iets verandert. Allemaal optioneel:

| Naam               | Waarvoor                                                        |
|--------------------|-----------------------------------------------------------------|
| `HERKOMST`         | welke websites deze functie mogen aanroepen, met komma's ertussen |
| `SITE_URL`         | het adres van de webshop, voor de volglink in de mail            |
| `OPHAALADRES`      | het adres dat in de mail komt te staan                           |
| `FIREBASE_PROJECT` | het Firebase-project, als dat ooit verandert                     |
| `RUIMTE`           | het laatje in Firestore (nu `zara`)                              |

## Let op bij het aanpassen van de tekst

De mail wordt op twee plekken opgebouwd: hier in `api/bevestiging.js` en in
`scripts/bevestigingsmail.py`. Dat is met opzet — zo werkt elk van de twee op zichzelf,
ook als de ander het even niet doet. Maar het betekent wel dat je een wijziging op allebei
de plekken moet doen, anders krijgt de ene klant een ander mailtje dan de andere.
