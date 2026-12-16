// Rendu du film image par image avec Playwright, envoyé directement à ffmpeg.
// Usage :
//   node render.js <dossier_build> <916|11> stills <t1,t2,...> <dossier_png>
//   node render.js <dossier_build> <916|11> video <sortie.mp4> [fps]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

(async () => {
  const [dir, fmt, mode, arg, arg2] = process.argv.slice(2);
  const W = 1080, H = fmt === '916' ? 1920 : 1080;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await page.goto('file://' + path.resolve(dir, 'index.html') + '?fmt=' + fmt);
  await page.waitForFunction('window.READY === true', null, { timeout: 30000 });
  if (mode === 'stills') {
    for (const t of arg.split(',').map(Number)) {
      await page.evaluate(tt => window.renderAt(tt), t);
      await page.screenshot({ path: path.join(arg2, `${fmt}_${String(t).padStart(5, '0')}.png`) });
    }
  } else {
    const fps = Number(arg2 || 30);
    const total = await page.evaluate(() => window.TOTAL);
    const n = Math.ceil(total * fps);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', arg], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let f = 0; f < n; f++) {
      await page.evaluate(tt => window.renderAt(tt), f / fps);
      const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 300 === 0) console.log(`${fmt}: ${f}/${n} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
