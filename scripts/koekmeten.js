/* Controleert de pagina's per koekje en de kale HTML van de voorpagina.
 *
 * Draaien:
 *     cd <een kopie van de site>  &&  python3 -m http.server 8099 &
 *     SITE=<pad naar de site> node scripts/koekmeten.js
 *
 * Draai dit na scripts/koekpaginas.py, zodat je zeker weet dat er geen
 * voorbeeldtekst, verkeerde prijs of dode link in de site is beland.
 */
const { chromium } = require("playwright");

const BASIS = "http://localhost:8099";
// Welke pagina's er zijn staat in de sitemap; die maakt hetzelfde script.
const fs = require("fs");
const SLUGS = (fs.readFileSync(process.env.SITE + "/sitemap.xml", "utf8")
  .match(/\/koekjes\/([a-z0-9-]+)\//g) || []).map(x => x.split("/")[2]);

let goed = 0, fout = 0;
function is(wat, voorwaarde, extra) {
  if (voorwaarde) { goed++; }
  else { fout++; console.log("  FOUT: " + wat + (extra ? "  (" + extra + ")" : "")); }
}

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1100, height: 900 } });
  const p = await ctx.newPage();
  const stuk = [];
  p.on("pageerror", e => stuk.push(e.message));

  for (const slug of SLUGS) {
    console.log("\n--- /koekjes/" + slug + "/");
    const antwoord = await p.goto(BASIS + "/koekjes/" + slug + "/",
      { waitUntil: "networkidle" });
    is("pagina bestaat", antwoord.status() === 200, "status " + antwoord.status());
    await p.waitForTimeout(2200);

    const d = await p.evaluate(() => {
      const ld = [...document.querySelectorAll('script[type="application/ld+json"]')]
        .map(s => { try { return JSON.parse(s.textContent); } catch (e) { return { kapot: true }; } });
      return {
        titel: document.title,
        omschrijving: (document.querySelector("meta[name=description]") || {}).content || "",
        canonical: (document.querySelector("link[rel=canonical]") || {}).href || "",
        ogBeeld: (document.querySelector('meta[property="og:image"]') || {}).content || "",
        h1: [...document.querySelectorAll("h1")].map(h => h.textContent.trim()),
        woorden: document.body.innerText.trim().split(/\s+/).length,
        prijs: (document.querySelector(".prijs") || {}).textContent || "",
        bij: (document.querySelector(".bijprijs") || {}).textContent || "",
        ld: ld,
        voorbeeldtekst: /Vertel hier wat erin zit/.test(document.body.innerText),
        zonderAlt: [...document.images].filter(i => !i.hasAttribute("alt")).length,
        links: [...document.querySelectorAll("a[href^='/koekjes/']")].map(a => a.getAttribute("href"))
      };
    });

    is("één h1", d.h1.length === 1, d.h1.join(" | "));
    is("titel 30-70 tekens", d.titel.length >= 30 && d.titel.length <= 70,
       d.titel.length + ": " + d.titel);
    is("plaatsnaam in de titel", /Oud-Beijerland/.test(d.titel));
    is("omschrijving 70-158 tekens", d.omschrijving.length >= 70 && d.omschrijving.length <= 158,
       d.omschrijving.length + " tekens");
    is("canonical wijst naar zichzelf", d.canonical.endsWith("/koekjes/" + slug + "/"), d.canonical);
    is("deelplaatje ingesteld", /deel-koekenbakker-\d+\.jpg$/.test(d.ogBeeld), d.ogBeeld);
    is("minstens 200 woorden", d.woorden >= 200, d.woorden + " woorden");
    is("geen afbeelding zonder alt", d.zonderAlt === 0, d.zonderAlt + " stuks");

    const prod = d.ld.find(x => x["@type"] === "Product");
    const pad = d.ld.find(x => x["@type"] === "BreadcrumbList");
    is("geen voorbeeldtekst uit de portal", !d.voorbeeldtekst);
    is("Product-gegevens aanwezig", !!prod);
    is("Kruimelpad-gegevens aanwezig", !!pad);
    if (prod) {
      is("naam, foto en omschrijving ingevuld",
         !!prod.name && !!prod.image && (prod.description || "").length > 30);
      is("aanbod met prijs en munt",
         prod.offers && Number(prod.offers.price) > 0 && prod.offers.priceCurrency === "EUR",
         JSON.stringify(prod.offers && prod.offers.price));
      is("voorraad opgegeven", /schema.org\/(InStock|LimitedAvailability)/.test(
         (prod.offers || {}).availability || ""));
      is("prijs op scherm en in gegevens gelijk",
         Math.abs(Number(d.prijs.replace(/[^\d,]/g, "").replace(",", "."))
                  - Number(prod.offers.price)) < 0.005,
         "scherm " + d.prijs.trim() + " vs gegevens " + prod.offers.price);
    }
    is("prijs staat er", /\u20ac/.test(d.prijs), "scherm: " + d.prijs.trim());
    is("verwijst naar de andere koekpagina's",
       new Set(d.links.filter(h => !h.includes(slug))).size === SLUGS.length - 1,
       d.links.join(" "));
  }

  // De winkel zelf moet nog werken en naar de koekpagina's wijzen.
  console.log("\n--- de winkel zelf");
  await p.goto(BASIS + "/index.html", { waitUntil: "domcontentloaded" });
  await p.waitForTimeout(3500);
  const w = await p.evaluate(() => ({
    // Een koekje dat nog moet komen heeft geen pagina, dus ook geen link.
    kaarten: document.querySelectorAll("#koekjes .kaart").length,
    linksInKaarten: [...document.querySelectorAll("#koekjes h3 a")].map(a => a.getAttribute("href")),
    knoppen: document.querySelectorAll("#koekjes [data-add]").length
  }));
  is("kaarten staan er", w.kaarten >= 1, w.kaarten + " kaarten");
  // Alleen koekjes met een eigen pagina krijgen een link. Een koekje zonder
  // omschrijving heeft die niet, en hoort dus ook niet te linken.
  is("evenveel links als pagina's", w.linksInKaarten.length === SLUGS.length,
     w.linksInKaarten.length + " links bij " + SLUGS.length + " pagina's");
  is("die links wijzen naar /koekjes/",
     w.linksInKaarten.every(h => /^\/koekjes\/[a-z-]+\/$/.test(h)), w.linksInKaarten.join(" "));
  is("bestelknoppen werken nog", w.knoppen >= 1, w.knoppen + " knoppen");
  const kaal = await (await fetch(BASIS + "/index.html")).text();
  is("geen voorbeeldtekst in de kale HTML", !/Vertel hier wat erin zit/.test(kaal));
  is("geen logo als productfoto", !/koek-slot[^]{0,200}src="logo\.png"/.test(kaal));
  for (const slug of SLUGS)
    is("kale HTML verwijst naar " + slug, kaal.includes("/koekjes/" + slug + "/"));

  // Elke link uit de winkel moet ook echt bestaan.
  for (const href of new Set(w.linksInKaarten)) {
    const a = await p.goto(BASIS + href, { waitUntil: "domcontentloaded" });
    is("link " + href + " bestaat", a.status() === 200, "status " + a.status());
  }

  // En robots en sitemap moeten de nieuwe pagina's kennen.
  const kaartje = await (await p.goto(BASIS + "/sitemap.xml")).text();
  for (const slug of SLUGS)
    is("sitemap kent " + slug, kaartje.includes("/koekjes/" + slug + "/"));

  is("geen scriptfouten", stuk.length === 0, stuk.join(" | "));
  console.log("\n" + goed + " goed, " + fout + " fout");
  await b.close();
  process.exit(fout ? 1 : 0);
})();
