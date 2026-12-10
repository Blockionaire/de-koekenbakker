/* =====================================================================
   De bevestigingsmail, meteen
   =====================================================================
   Zodra Zara in de portal op Bevestigen tikt, roept de portal dit aan en
   is de mail binnen een seconde weg. Lukt dat niet — geen bereik, Vercel
   even plat, wat dan ook — dan gebeurt er niets ergs: de taak bij GitHub
   (scripts/bevestigingsmail.py) kijkt elke tien minuten of er nog
   bevestigde bestellingen zonder mailtje zijn en stuurt 'm alsnog.

   Twee wegen dus, die allebei op zichzelf werken. Wel betekent het dat de
   tekst van de mail op twee plekken staat: hieronder, en in
   scripts/bevestigingsmail.py. Pas je de een aan, pas dan ook de ander
   aan, anders krijgt de ene klant een ander mailtje dan de andere.

   Hoe weet deze functie dat de aanvraag van Zara komt? Ze stuurt haar
   eigen inlogsleutel van Firebase mee, en daarmee leest deze functie de
   bestelling op. De beveiligingsregels van Firestore laten dat alleen toe
   voor de bakker, dus lukt het lezen, dan is het Zara (of Joost). Er hoeft
   hier dus geen serviceaccount te staan; alleen het mailwachtwoord.

   Wat er in Vercel bij Settings → Environment Variables moet:

     MAIL_AFZENDER      het Gmail-adres waarvandaan verstuurd wordt
     MAIL_WACHTWOORD    een app-wachtwoord van dat account

   Optioneel: FIREBASE_PROJECT, RUIMTE, SITE_URL, OPHAALADRES, HERKOMST.
   ===================================================================== */

const nodemailer = require("nodemailer");

const PROJECT = process.env.FIREBASE_PROJECT || "de-koekenbakker-ed75f";
const RUIMTE = process.env.RUIMTE || "zara";
const SITE = (process.env.SITE_URL || "https://dekoekenbakkerzara.nl").replace(/\/+$/, "");
const OPHAALADRES = process.env.OPHAALADRES || "Admiraal de Ruyterstraat 76, Oud-Beijerland";

// Vanaf welke websites deze functie aangeroepen mag worden.
const HERKOMST = (process.env.HERKOMST
  || "https://dekoekenbakkerzara.nl,https://www.dekoekenbakkerzara.nl,http://localhost:8092")
  .split(",").map(h => h.trim()).filter(Boolean);

const KLEUR = {papier: "#FAF4EA", inkt: "#2E2217", karamel: "#8E5A3B",
               zacht: "#7E6950", lijn: "#DCCDB4", zand: "#F1E8D8"};

/* ---------- Firestore ---------- */

const BASIS = "https://firestore.googleapis.com/v1/projects/" + PROJECT
  + "/databases/(default)/documents/koekenbakker/" + RUIMTE + "/bestellingen/";

// Eén veld uit het Firestore-antwoord omzetten naar gewoon JavaScript.
function waarde(v){
  if (!v || typeof v !== "object") return null;
  if ("stringValue" in v) return v.stringValue;
  if ("integerValue" in v) return parseInt(v.integerValue, 10);
  if ("doubleValue" in v) return v.doubleValue;
  if ("booleanValue" in v) return v.booleanValue;
  if ("timestampValue" in v) return v.timestampValue;
  if ("nullValue" in v) return null;
  if ("arrayValue" in v) return (v.arrayValue.values || []).map(waarde);
  if ("mapValue" in v){
    const uit = {};
    Object.keys(v.mapValue.fields || {}).forEach(k => { uit[k] = waarde(v.mapValue.fields[k]); });
    return uit;
  }
  return null;
}

async function haalBestelling(id, sleutel){
  const antwoord = await fetch(BASIS + encodeURIComponent(id), {
    headers: {Authorization: "Bearer " + sleutel}
  });
  if (antwoord.status === 401 || antwoord.status === 403) return {toegang: false};
  if (antwoord.status === 404) return {toegang: true, gevonden: false};
  if (!antwoord.ok) throw new Error("Firestore gaf " + antwoord.status);
  const doc = await antwoord.json();
  const b = {};
  Object.keys(doc.fields || {}).forEach(k => { b[k] = waarde(doc.fields[k]); });
  return {toegang: true, gevonden: true, bestelling: b};
}

async function schrijf(id, sleutel, velden){
  const masker = Object.keys(velden).map(k => "updateMask.fieldPaths=" + k).join("&");
  const body = {fields: {}};
  Object.keys(velden).forEach(k => { body.fields[k] = {stringValue: velden[k]}; });
  const antwoord = await fetch(BASIS + encodeURIComponent(id) + "?" + masker, {
    method: "PATCH",
    headers: {Authorization: "Bearer " + sleutel, "Content-Type": "application/json"},
    body: JSON.stringify(body)
  });
  if (!antwoord.ok) throw new Error("Bijwerken gaf " + antwoord.status);
}

/* ---------- het bericht ---------- */

const euro = n => ("€ " + (Number(n) || 0).toFixed(2)).replace(".", ",");

const veilig = t => String(t == null ? "" : t)
  .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

const mailtEruit = a => /^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/.test(String(a || "").trim());

// Een bestelling van voor het aparte e-mailveld heeft alles in één
// contactregel staan. Het stukje met een apenstaartje erin is dan het adres.
function adresUitContact(contact){
  const delen = String(contact || "").split(/[,;·|/\s]+/);
  return delen.filter(mailtEruit)[0] || "";
}

function bouwBericht(b){
  const code = b.code || "";
  const voornaam = String(b.naam || "").trim().split(/\s+/)[0] || "";
  const hoi = voornaam ? "Hoi " + veilig(voornaam) + "!" : "Hoi!";
  const link = SITE + "/?code=" + encodeURIComponent(code);

  let totaal = 0;
  const regels = (b.regels || []).map(function(r){
    const aantal = r.aantal || 1;
    const bedrag = aantal * (r.stuk || 0);
    totaal += bedrag;
    const naam = veilig(r.naam || r.id);
    let wat, prijs;
    /* Eerst de korting. De webshop schrijft de combideal weg met gratis:true,
       dus die vlag mag hier niet voorgaan — anders stond er "1× 4 voor € 12
       — gratis" en klopte het totaal eronder niet met de regels erboven. */
    if (bedrag < 0 || r.id === "bundel"){
      wat = "Korting · " + naam; prijs = "− " + euro(Math.abs(bedrag));
    } else if (r.gratis){
      wat = aantal + "× " + naam; prijs = "gratis";
    } else {
      wat = aantal + "× " + naam; prijs = euro(bedrag);
    }
    return "<tr><td style='padding:7px 0;border-bottom:1px solid " + KLEUR.lijn + "'>" + wat + "</td>"
      + "<td style='padding:7px 0;border-bottom:1px solid " + KLEUR.lijn
      + ";text-align:right;white-space:nowrap'>" + prijs + "</td></tr>";
  }).join("");

  const bedrag = (typeof b.bedrag === "number") ? b.bedrag : totaal;

  let waar;
  if (b.levering === "Bezorgen"){
    waar = "Ik breng ze bij je langs" + (b.adres ? ": " + veilig(b.adres) : "") + ".";
  } else {
    const moment = b.moment || "";
    const wanneer = (moment && moment !== "In overleg")
      ? "<b>" + veilig(moment) + "</b>" : "een moment dat we samen afspreken";
    waar = "Ophalen doe je " + wanneer + " bij mij thuis:<br>" + veilig(OPHAALADRES);
  }

  const onderwerp = "Je bestelling is bevestigd · " + code;

  const html = `<div style="font-family:Helvetica,Arial,sans-serif;max-width:560px;margin:0 auto;
  background:${KLEUR.papier};color:${KLEUR.inkt};padding:26px;border-radius:16px">
  <h1 style="font-size:23px;margin:0 0 6px">Bedankt voor je bestelling!</h1>
  <p style="margin:0 0 18px;font-size:15px;line-height:1.55">${hoi} Ik heb je bestelling
    gezien en goedgekeurd. Op de bakdag draai ik je koekjes met de hand en bak ik ze dezelfde
    dag nog, zodat ze vers zijn als je ze ophaalt.</p>

  <div style="background:${KLEUR.zand};border-radius:12px;padding:14px 16px;margin-bottom:20px">
    <div style="font-size:13px;color:${KLEUR.zacht};text-transform:uppercase;letter-spacing:.08em">Je bestelnummer</div>
    <div style="font-size:26px;font-weight:700;letter-spacing:.04em">${veilig(code)}</div>
  </div>

  <h2 style="font-size:16px;margin:0 0 8px">Je bestelling</h2>
  <table style="width:100%;border-collapse:collapse;font-size:15px;margin-bottom:18px">
    ${regels}
    <tr><td style="padding-top:10px;font-weight:700">Totaal</td>
        <td style="padding-top:10px;text-align:right;font-weight:700">${euro(bedrag)}</td></tr>
  </table>

  <p style="margin:0 0 20px;font-size:15px;line-height:1.55">${waar}<br>
    <span style="color:${KLEUR.zacht}">Betalen doe je bij het ophalen, contant of met een tikkie.</span></p>

  <p style="margin:0 0 22px">
    <a href="${link}" style="display:inline-block;background:${KLEUR.karamel};color:${KLEUR.papier};
       text-decoration:none;font-weight:700;padding:13px 22px;border-radius:999px">Volg je bestelling &rarr;</a></p>

  <p style="color:${KLEUR.zacht};font-size:13px;line-height:1.6;margin:0">
    Met die link zie je altijd waar je koekjes zijn: van bevestigd tot in de oven,
    ingepakt en klaar om op te halen. Kwijtgeraakt? Vul je bestelnummer ${veilig(code)} in bij
    <a href="${SITE}/#volgen" style="color:${KLEUR.karamel}">Volg je bestelling</a> op de website.</p>

  <p style="color:${KLEUR.zacht};font-size:13px;margin-top:18px">
    Klopt er iets niet? Antwoord gewoon op dit mailtje, dan kijk ik ernaar.</p>
</div>`;

  const plat = [voornaam ? "Hoi " + voornaam + "!" : "Hoi!", "",
    "Ik heb je bestelling gezien en goedgekeurd. Bedankt!", "",
    "Bestelnummer: " + code, "", "JE BESTELLING"];
  (b.regels || []).forEach(function(r){
    const aantal = r.aantal || 1;
    const som = aantal * (r.stuk || 0);
    const naam = r.naam || r.id;
    if (som < 0 || r.id === "bundel") plat.push("  Korting · " + naam + " — -" + euro(Math.abs(som)));
    else if (r.gratis) plat.push("  " + aantal + "× " + naam + " — gratis");
    else plat.push("  " + aantal + "× " + naam + " — " + euro(som));
  });
  plat.push("  Totaal: " + euro(bedrag), "");
  if (b.levering === "Bezorgen"){
    plat.push("Ik breng ze bij je langs" + (b.adres ? ": " + b.adres : "") + ".");
  } else {
    plat.push("Ophalen: " + (b.moment || "een moment dat we samen afspreken"));
    plat.push("Adres: " + OPHAALADRES);
  }
  plat.push("Betalen doe je bij het ophalen.", "", "Volg je bestelling: " + link, "",
            "Klopt er iets niet? Antwoord gewoon op dit mailtje.");

  return {onderwerp, html, plat: plat.join("\n")};
}

async function verstuur(naar, bericht){
  const afzender = String(process.env.MAIL_AFZENDER || "").trim();
  // Google toont een app-wachtwoord in vier groepjes; een meegekopieerde
  // spatie laat Gmail de verbinding verbreken.
  const wachtwoord = String(process.env.MAIL_WACHTWOORD || "").replace(/\s+/g, "");
  if (!afzender || !wachtwoord) throw new Error("MAIL_AFZENDER of MAIL_WACHTWOORD ontbreekt");

  const post = nodemailer.createTransport({
    host: "smtp.gmail.com", port: 465, secure: true,
    auth: {user: afzender, pass: wachtwoord}
  });
  await post.sendMail({
    from: '"De Koekenbakker" <' + afzender + ">",
    to: naar,
    replyTo: afzender,
    subject: bericht.onderwerp,
    text: bericht.plat,
    html: bericht.html
  });
}

/* ---------- de functie zelf ---------- */

module.exports = async function (verzoek, antwoord){
  const herkomst = verzoek.headers.origin || "";
  if (HERKOMST.indexOf(herkomst) > -1){
    antwoord.setHeader("Access-Control-Allow-Origin", herkomst);
    antwoord.setHeader("Vary", "Origin");
  }
  antwoord.setHeader("Access-Control-Allow-Headers", "Authorization, Content-Type");
  antwoord.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  antwoord.setHeader("Access-Control-Max-Age", "86400");

  if (verzoek.method === "OPTIONS") return antwoord.status(204).end();
  if (verzoek.method !== "POST") return antwoord.status(405).json({fout: "Alleen POST"});
  if (herkomst && HERKOMST.indexOf(herkomst) === -1){
    return antwoord.status(403).json({fout: "Deze website mag dit niet aanroepen"});
  }

  const sleutel = String(verzoek.headers.authorization || "").replace(/^Bearer\s+/i, "").trim();
  if (!sleutel) return antwoord.status(401).json({fout: "Geen inlogsleutel meegestuurd"});

  let body = verzoek.body;
  if (typeof body === "string"){
    try { body = JSON.parse(body); } catch (e) { body = {}; }
  }
  const id = String((body && body.id) || "").trim();
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(id)){
    return antwoord.status(400).json({fout: "Geen geldig bestelnummer meegestuurd"});
  }

  let uit;
  try {
    uit = await haalBestelling(id, sleutel);
  } catch (fout){
    return antwoord.status(502).json({fout: "De bestelling ophalen lukte niet: " + fout.message});
  }
  // Alleen de bakker mag een bestelling lezen. Lukt dat niet, dan is dit
  // niet Zara en hoeft er dus ook niets verstuurd te worden.
  if (!uit.toegang) return antwoord.status(403).json({fout: "Geen toegang tot deze bestelling"});
  if (!uit.gevonden) return antwoord.status(404).json({fout: "Die bestelling bestaat niet"});

  const b = uit.bestelling;
  if (b.status !== "bevestigd"){
    return antwoord.status(409).json({fout: "Deze bestelling staat niet op bevestigd"});
  }
  if (b.mailVerstuurd){
    return antwoord.status(200).json({ok: true, overgeslagen: "was al verstuurd"});
  }

  const adres = String(b.email || "").trim() || adresUitContact(b.contact);
  if (!adres) return antwoord.status(200).json({ok: true, overgeslagen: "geen e-mailadres"});
  if (!mailtEruit(adres)){
    return antwoord.status(200).json({ok: true, overgeslagen: "e-mailadres klopt niet"});
  }

  try {
    await verstuur(adres, bouwBericht(b));
  } catch (fout){
    try { await schrijf(id, sleutel, {mailFout: String(fout.message || fout).slice(0, 300)}); }
    catch (e) { /* dan staat het alleen in het logboek */ }
    return antwoord.status(502).json({fout: "Versturen lukte niet: " + fout.message});
  }

  try {
    await schrijf(id, sleutel, {mailVerstuurd: new Date().toISOString(),
                                mailNaar: adres, mailFout: ""});
  } catch (fout){
    // Het mailtje is al weg. Zonder merkteken stuurt de taak bij GitHub er
    // straks nog een; vervelend, maar niet erg genoeg om hier te klagen.
    return antwoord.status(200).json({ok: true, naar: adres, let_op: "merkteken zetten lukte niet"});
  }

  return antwoord.status(200).json({ok: true, naar: adres});
};

// Alleen om te kunnen nakijken of dit mailtje hetzelfde is als dat van
// scripts/bevestigingsmail.py. Vercel kijkt hier niet naar.
module.exports.bouwBericht = bouwBericht;
