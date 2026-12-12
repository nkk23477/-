// node render.js input.svg output.png [scale]
const { chromium } = require('playwright');
(async () => {
  const [svg, png, scale] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: +(scale || 2) });
  await p.goto('file://' + svg);
  await p.waitForTimeout(600);
  await p.screenshot({ path: png });
  await b.close();
})();
