#!/usr/bin/env node
/*
 * Assemble un flyer GMC : cadre verrouillé (en-tête + pied de page, extraits
 * pixel pour pixel du flyer original) + zone centrale libre (fragment HTML).
 *
 * Usage :
 *   node render.js --milieu milieu.html --sortie flyer.png [--photo photo.jpg] [--cadre epure|original] [--jpg]
 *
 * --cadre epure    (défaut) cadre redessiné en vectoriel, 1080×1350
 * --cadre original en-tête et pied de page extraits pixel pour pixel du flyer de référence, 1121×1403
 *
 * Dans le fragment, {{PHOTO}} est remplacé par l'URL de la photo fournie.
 * Les classes de assets/gmc.css (charte GMC) sont disponibles.
 *
 * Code de sortie : 0 = OK ; 2 = image produite mais avertissements (texte
 * caché sous l'en-tête/le pied de page, image manquante...) ; 1 = erreur.
 */
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

let chromium;
try { ({ chromium } = require('playwright')); }
catch (e) { console.error("Playwright est introuvable : installez-le avec `npm i playwright` puis `npx playwright install chromium`."); process.exit(1); }

const args = process.argv.slice(2);
const opt = (name) => { const i = args.indexOf('--' + name); return i >= 0 ? args[i + 1] : undefined; };
const milieuPath = opt('milieu');
const sortie = opt('sortie') || 'flyer-gmc.png';
const photo = opt('photo');
const enJpg = args.includes('--jpg');
const cadre = opt('cadre') || 'epure';
if (!['epure', 'original'].includes(cadre)) { console.error('--cadre doit valoir « epure » ou « original ».'); process.exit(1); }
if (!milieuPath) { console.error('Usage : node render.js --milieu milieu.html --sortie flyer.png [--photo photo.jpg] [--jpg]'); process.exit(1); }

const ASSETS = path.resolve(__dirname, '..', 'assets');
// Dimensions et zone sûre (où le texte de la partie centrale doit rester) pour chaque cadre
const CADRES = {
  epure:    { W: 1080, H: 1350, ZONE: { haut: 190, bas: 1150 } },
  original: { W: 1121, H: 1403, ZONE: { haut: 185, bas: 1205 } },
};
const { W, H, ZONE } = CADRES[cadre];
const cadreHtml = cadre === 'epure'
  ? fs.readFileSync(path.join(ASSETS, 'cadre-epure', 'cadre.html'), 'utf8')
  : `<img class="cadre" id="banniere" src="header-banner.png">
  <img class="cadre" id="logo" src="header-logo.png">
  <img class="cadre" id="pied" src="footer.png">`;

let milieu = fs.readFileSync(milieuPath, 'utf8');
if (milieu.includes('{{PHOTO}}')) {
  if (!photo) { console.error('Le fragment utilise {{PHOTO}} mais --photo est absent.'); process.exit(1); }
  milieu = milieu.split('{{PHOTO}}').join(pathToFileURL(path.resolve(photo)).href);
}

const html = `<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<base href="${pathToFileURL(ASSETS).href}/">
<link rel="stylesheet" href="gmc.css">
<style>
  html,body{margin:0;padding:0;}
  #page{position:relative;width:${W}px;height:${H}px;overflow:hidden;background:#fff;}
  /* Cadre verrouillé : toujours au-dessus de la zone centrale */
  .cadre{position:absolute;z-index:100;pointer-events:none;}
  #banniere{left:0;top:0;width:${W}px;}
  #logo{left:-4px;top:2px;width:285px;}
  #pied{left:0;bottom:0;width:${W}px;}
</style></head><body>
<div id="page">
  <div class="milieu">${milieu}</div>
  ${cadreHtml}
</div></body></html>`;

(async () => {
  const tmp = path.join(path.dirname(path.resolve(sortie)), '.flyer-gmc-tmp.html');
  fs.writeFileSync(tmp, html);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(tmp).href, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);

  const alertes = await page.evaluate(({ ZONE, W }) => {
    const out = [];
    for (const img of document.images) {
      if (!img.complete || img.naturalWidth === 0) out.push(`Image introuvable : ${img.getAttribute('src')}`);
    }
    const logoEl = document.getElementById('logo');
    const logo = logoEl ? logoEl.getBoundingClientRect() : { left: 0, right: 0, top: 0, bottom: 0 };
    const walker = document.createTreeWalker(document.querySelector('.milieu'), NodeFilter.SHOW_TEXT);
    let n;
    while ((n = walker.nextNode())) {
      if (!n.textContent.trim()) continue;
      const st = getComputedStyle(n.parentElement);
      if (st.visibility === 'hidden' || st.display === 'none' || st.opacity === '0') continue;
      const r = document.createRange(); r.selectNodeContents(n);
      for (const b of r.getClientRects()) {
        const txt = n.textContent.trim().slice(0, 40);
        if (b.top < ZONE.haut) out.push(`Texte trop haut (sous l'en-tête) à y=${Math.round(b.top)} : « ${txt} »`);
        else if (b.bottom > ZONE.bas) out.push(`Texte trop bas (sous le pied de page) à y=${Math.round(b.bottom)} : « ${txt} »`);
        if (b.left < 0 || b.right > W) out.push(`Texte qui dépasse sur le côté : « ${txt} »`);
        if (b.right > logo.left && b.left < logo.right && b.bottom > logo.top && b.top < logo.bottom)
          out.push(`Texte sous le logo : « ${txt} »`);
        break;
      }
    }
    // Débordements de conteneurs à hauteur fixe
    for (const el of document.querySelectorAll('.milieu *')) {
      const st = getComputedStyle(el);
      if (st.overflow === 'hidden' && el.scrollHeight > el.clientHeight + 2 && el.textContent.trim())
        out.push(`Texte coupé dans un bloc trop petit : « ${el.textContent.trim().slice(0, 40)} »`);
    }
    return [...new Set(out)];
  }, { ZONE, W });

  await page.locator('#page').screenshot({ path: sortie, type: enJpg ? 'jpeg' : 'png', quality: enJpg ? 92 : undefined });
  await browser.close();
  fs.unlinkSync(tmp);

  console.log(`Flyer généré (cadre ${cadre}) : ${path.resolve(sortie)} (${W}x${H})`);
  if (alertes.length) {
    console.log('\nAVERTISSEMENTS à corriger :');
    for (const a of alertes) console.log(' - ' + a);
    process.exit(2);
  }
  console.log('Contrôles OK : aucun texte sous l\'en-tête ou le pied de page.');
})().catch((e) => { console.error(e); process.exit(1); });
