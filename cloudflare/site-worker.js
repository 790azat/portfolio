// Сайт на Cloudflare: файлы из site/ отдаются с ближайшего узла (есть в Ереване), без медленного Apache на SmartApe.
// Скрипт вызывается для адресов, которым не нашёлся файл один в один (/, /ru/, /ru, несуществующие), и для папок с видео.
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    // один адрес: https://evnweb.am
    if (url.hostname.endsWith('evnweb.am') && (url.hostname !== 'evnweb.am' || url.protocol === 'http:')) {
      url.hostname = 'evnweb.am'; url.protocol = 'https:'; return Response.redirect(url.href, 301);
    }
    const get = (path) => env.ASSETS.fetch(new Request(new URL(path, url), req));
    if (/\.mp4$/i.test(url.pathname)) return video(req, env);
    // картинки и другие файлы рядом с видео: для /assets/video/ и /m/ скрипт вызывается раньше файлов (run_worker_first)
    if (/\.[a-z0-9]+$/i.test(url.pathname)) {
      const r = await env.ASSETS.fetch(req);
      if (r.status !== 404) return r;
    }
    if (url.pathname.endsWith('/')) {
      const r = await get(url.pathname + 'index.html');
      if (r.status !== 404) return r;
    } else if (!/\.[a-z0-9]+$/i.test(url.pathname)) {
      const r = await get(url.pathname + '/index.html');
      if (r.status !== 404) { url.pathname += '/'; return Response.redirect(url.href, 301); }
    }
    const nf = await env.ASSETS.fetch(new Request(new URL('/404.html', url)));
    const headers = new Headers(nf.headers);
    headers.set('X-Robots-Tag', 'noindex'); headers.delete('ETag'); headers.set('Cache-Control', 'no-store');
    return new Response(nf.body, { status: 404, headers });
  },
};

// Safari на iPhone запрашивает видео кусками (Range) и без ответа 206 его не играет, а файлы Cloudflare отдаёт только целиком
async function video(req, env) {
  const range = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get('Range') || '');
  const r = await env.ASSETS.fetch(new Request(req.url, { method: req.method === 'HEAD' ? 'HEAD' : 'GET' }));
  const h = new Headers(r.headers);
  h.set('Accept-Ranges', 'bytes');
  if (!r.ok || req.method === 'HEAD' || !range || (!range[1] && !range[2])) return new Response(r.body, { status: r.status, headers: h });
  const buf = await r.arrayBuffer(), size = buf.byteLength;
  const start = range[1] ? Number(range[1]) : Math.max(0, size - Number(range[2]));
  const end = range[1] && range[2] ? Math.min(Number(range[2]), size - 1) : size - 1;
  if (start > end) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${size}` } });
  h.set('Content-Range', `bytes ${start}-${end}/${size}`);
  h.set('Content-Length', String(end - start + 1));
  return new Response(buf.slice(start, end + 1), { status: 206, headers: h });
}
