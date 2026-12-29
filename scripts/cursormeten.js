/* Controleert dat de koekjescursor zichtbaar blijft als het gesloten-bordje
   erover ligt. De echte cursor is dan verborgen (cursor:none), dus als het
   getekende cursortje eronder valt zie je helemaal niets meer. */
const { chromium } = require("playwright");
let goed = 0, fout = 0;
const t = (n, w, extra) => { w ? goed++ : (fout++, console.log("  FOUT: " + n +
  (extra !== undefined ? "  → " + extra : ""))); };

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
  await ctx.route("**", r => r.request().url().startsWith("http://localhost:8099")
    ? r.continue() : r.abort());
  const p = await ctx.newPage();

  async function open(dicht) {
    await p.goto("http://localhost:8099/index.html", { waitUntil: "domcontentloaded" });
    await p.waitForTimeout(2200);
    // Zonder verbinding met Firestore weet de pagina niet dat de winkel dicht
    // is; die stand zetten we hier zelf, net als in dichtmeten.js.
    if (dicht) {
      await p.evaluate(() => window.__dicht.zet({ aan: true, tot: "2027-01-04",
        kop: "De oven staat een weekje uit.",
        tekst: "Momenteel is de webshop gesloten en bak ik even geen koekjes." }));
      await p.waitForTimeout(500);
    }
    await p.mouse.move(640, 400);
    await p.waitForTimeout(350);
  }

  for (const [naam, dicht] of [["winkel open", false], ["bordje ervoor", true]]) {
    await open(dicht);

    const d = await p.evaluate(() => {
      const c = document.getElementById("cursor");
      const bord = document.querySelector(".gesloten");
      const laag = el => el ? Number(getComputedStyle(el).zIndex) || 0 : null;
      // Wat ligt er bovenop, midden in beeld?
      const boven = document.elementFromPoint(640, 400);
      return {
        cursorAan: document.documentElement.classList.contains("cursor-aan"),
        echteCursorVerborgen: getComputedStyle(document.body).cursor === "none"
          || getComputedStyle(document.documentElement).cursor === "none",
        cursorZichtbaar: c && getComputedStyle(c).display !== "none",
        cursorLaag: laag(c),
        bordLaag: laag(bord),
        // Het bordje staat soms verborgen in de pagina; alleen als het
        // echt in beeld is ligt het ergens overheen.
        bordErIs: !!bord && getComputedStyle(bord).display !== "none"
          && getComputedStyle(bord).visibility !== "hidden",
        cursorVangtKliks: c ? getComputedStyle(c).pointerEvents !== "none" : false,
        // Wat er bovenop ligt moet bij het bordje horen, niet de pagina
        // eronder zijn en ook niet de getekende cursor.
        bovenaanInBordje: !!(boven && bord && bord.contains(boven)),
        bovenaan: boven ? boven.className || boven.tagName : null
      };
    });

    console.log("\n--- " + naam);
    t("koekjescursor staat aan", d.cursorAan);
    t("echte cursor is verborgen", d.echteCursorVerborgen);
    t("getekende cursor is zichtbaar", d.cursorZichtbaar);
    t("cursor vangt geen kliks af", !d.cursorVangtKliks);
    if (d.bordErIs) {
      t("bordje ligt er echt overheen", d.bordLaag > 0, d.bordLaag);
      t("cursor ligt bóven het bordje", d.cursorLaag > d.bordLaag,
        "cursor " + d.cursorLaag + " vs bordje " + d.bordLaag);
      t("het bordje is nog gewoon aanklikbaar", d.bovenaanInBordje, d.bovenaan);
    }
  }

  // En de knop op het bordje moet nog werken met die cursor erboven.
  await open(true);
  const knop = await p.$(".bord .knop");
  t("knop op het bordje bestaat", !!knop);
  if (knop) {
    await knop.click();
    await p.waitForTimeout(600);
    const weg = await p.evaluate(() => !document.querySelector(".gesloten")
      || getComputedStyle(document.querySelector(".gesloten")).display === "none");
    t("rondkijken werkt nog", weg);
  }

  console.log("\n" + goed + " goed, " + fout + " fout");
  await b.close();
  process.exit(fout ? 1 : 0);
})();
