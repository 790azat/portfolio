// Сайт на Cloudflare: файлы из site/ отдаются с ближайшего узла (есть в Ереване), без медленного Apache на SmartApe.
// Скрипт вызывается только для адресов, которым не нашёлся файл один в один: /, /ru/, /ru, несуществующие.
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.hostname === 'www.evnweb.am') { url.hostname = 'evnweb.am'; return Response.redirect(url.href, 301); }
    const get = (path) => env.ASSETS.fetch(new Request(new URL(path, url), req));
    if (url.pathname.endsWith('/')) {
      const r = await get(url.pathname + 'index.html');
      if (r.status !== 404) return r;
    } else if (!/\.[a-z0-9]+$/i.test(url.pathname)) {
      const r = await get(url.pathname + '/index.html');
      if (r.status !== 404) { url.pathname += '/'; return Response.redirect(url.href, 301); }
    }
    const nf = await env.ASSETS.fetch(new Request(new URL('/404.html', url)));
    return new Response(nf.body, { status: 404, headers: { 'Content-Type': 'text/html; charset=utf-8', 'X-Robots-Tag': 'noindex' } });
  },
};
