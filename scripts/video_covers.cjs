// Обложки главного видео: site/assets/video/cover-{hy,ru,en}.webp. Запуск: node scripts/video_covers.cjs (нужны playwright и ImageMagick)
const { execSync } = require('child_process'), path = require('path'), fs = require('fs'), os = require('os');
const { chromium } = require(execSync('npm root -g').toString().trim() + '/playwright');
const site = path.resolve(__dirname, '../site'), url = p => 'file://' + path.join(site, 'assets', p);
const T = {
  hy: ['Ձեր բիզնեսը', 'առցանց', 'hy'],
  ru: ['Ваш бизнес', 'онлайн', 'ru'],
  en: ['Your business', 'online', 'ru'],
};
const logo = fs.readFileSync(path.join(site, 'assets/img/logo.svg'), 'utf8');
const html = ([a, b, ph], lang) => `<!doctype html><html lang="${lang}"><link rel="stylesheet" href="${url('fonts/fonts.css')}"><style>
*{margin:0;box-sizing:border-box}body{width:720px;height:1280px;position:relative;overflow:hidden;background:#c8323a;color:#fff;font-family:"Head","Noto Sans Armenian Var",sans-serif;font-weight:800}
body:before{content:"";position:absolute;left:-20%;right:-20%;top:560px;bottom:-200px;background:#141316;transform:skewY(-9deg)}
.l{position:absolute;left:56px;top:56px;display:flex;align-items:center;gap:16px;font-size:40px}.l i{width:76px;height:76px;border-radius:22px;background:#fff;display:grid;place-items:center}.l svg{width:58px;height:58px}
h1{position:absolute;left:56px;right:40px;top:184px;font-size:${lang === 'hy' ? 78 : lang === 'en' ? 82 : 92}px;line-height:1.1;letter-spacing:-.02em}h1 span{display:block}
.p{position:absolute;width:290px;border:10px solid #0d0c0e;border-radius:48px;overflow:hidden;background:#0d0c0e;box-shadow:0 40px 60px -20px rgba(0,0,0,.7)}.p img{display:block;width:100%;border-radius:38px}
.p1{left:26px;top:560px;transform:rotate(-8deg)}.p2{right:26px;top:560px;transform:rotate(8deg)}.p3{left:200px;top:480px;width:320px}
</style><body><div class="l"><i>${logo}</i>EvnWeb</div><h1><span>${a}</span><span>${b}</span></h1>
<div class="p p1"><img src="${url(`img/phones/klinika-${ph}.webp`)}"></div><div class="p p2"><img src="${url(`img/phones/avtoservis-${ph}.webp`)}"></div><div class="p p3"><img src="${url(`img/phones/salon-${ph}.webp`)}"></div></body></html>`;
(async () => {
  const b = await chromium.launch(), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cover-'));
  for (const lang in T) {
    const page = await b.newPage({ viewport: { width: 720, height: 1280 } }), f = path.join(tmp, lang);
    fs.writeFileSync(f + '.html', html(T[lang], lang));
    await page.goto('file://' + f + '.html'); await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(300);
    await page.screenshot({ path: f + '.png' });
    execSync(`convert "${f}.png" -quality 84 "${path.join(site, `assets/video/cover-${lang}.webp`)}"`);
  }
  await b.close(); fs.rmSync(tmp, { recursive: true });
})();
