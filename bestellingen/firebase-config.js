/* =====================================================================
   BESTELLINGEN — instellingen voor de portal
   =====================================================================
   Vul hier hetzelfde Firebase-project in als in de webshop
   (../koekenbakker/firebase-config.js). Zonder deze gegevens laat de
   portal alleen een uitleg zien.

   Let op: `ruimte` moet in beide bestanden hetzelfde woord zijn, anders
   kijken de webshop en de portal in verschillende laatjes.
   ===================================================================== */

window.KOEKENBAKKER_PORTAL_CONFIG = {

  firebase: {
    apiKey: "AIzaSyBAmbmqhSYISdD_77wKZztRuMIDGkR8dsM",
    authDomain: "de-koekenbakker-ed75f.firebaseapp.com",
    projectId: "de-koekenbakker-ed75f",
    storageBucket: "de-koekenbakker-ed75f.firebasestorage.app",
    messagingSenderId: "856126578657",
    appId: "1:856126578657:web:4052ff2ca393d697ccbca0"
  },

  /* Voorbeeld:

  firebase: {
    apiKey: "AIza…",
    authDomain: "de-koekenbakker.firebaseapp.com",
    projectId: "de-koekenbakker",
    storageBucket: "de-koekenbakker.firebasestorage.app",
    messagingSenderId: "123456789012",
    appId: "1:123456789012:web:abcdef1234567890"
  },

  */

  ruimte: "zara",

  /* Het baklimiet dat een nieuwe week meekrijgt zolang je er zelf nog
     niets voor hebt ingesteld. */
  weekLimiet: 100,

  /* De bevestigingsmail naar de klant gaat sowieso weg: een taak bij GitHub
     kijkt overdag elke tien minuten of er bevestigde bestellingen zonder
     mailtje zijn. Wil je 'm meteen, zet hier dan het adres van het functietje
     bij Vercel neer (zie vercel/README.md), bijvoorbeeld:

       bevestigingsApi: "https://koekenbakker-mail.vercel.app/api/bevestiging",

     Laat je het leeg, dan blijft alles gewoon werken — alleen duurt het
     dan een paar minuten langer. */
  bevestigingsApi: "https://de-koekenbakker-vercel.vercel.app/api/bevestiging",
};
