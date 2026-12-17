#!/usr/bin/env python3
"""Все посты Instagram @evnweb целиком (а не только из published.json).

  python social/ig_all.py backup   список всех постов + скачать картинки/видео и подписи в ig-backup/
  python social/ig_all.py wipe     удалить ВСЕ посты ленты Instagram (Facebook и Telegram не трогаются)

wipe перед удалением тоже делает копию. Между удалениями пауза, чтобы Instagram не заблокировал за всплеск.
Azat 2026-12-17: «удали все посты которые были сделаны» — лента обновляется заново.
"""
import datetime, json, pathlib, sys, time, urllib.request

import publish

OUT = pathlib.Path('ig-backup')
FIELDS = 'id,caption,media_type,media_product_type,media_url,thumbnail_url,permalink,timestamp,children{id,media_type,media_url,thumbnail_url}'


def all_media(ig):
    items, after = [], None
    while True:
        params = {'fields': FIELDS, 'limit': 50}
        if after:
            params['after'] = after
        r = publish.call('GET', f'{ig}/media', **params)
        items += r.get('data', [])
        after = (r.get('paging') or {}).get('cursors', {}).get('after')
        if not (r.get('paging') or {}).get('next'):
            return items


def fetch(url, dest):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (evnweb-backup)'})
        with urllib.request.urlopen(req, timeout=120) as r:
            dest.write_bytes(r.read())
    except Exception as e:
        print(f'  не скачалось {dest.name}: {e}')


def backup(ig):
    items = all_media(ig)
    OUT.mkdir(exist_ok=True)
    for n, m in enumerate(reversed(items), 1):  # 001 = самый старый
        d = OUT / f"{n:03d}-{m['timestamp'][:10]}-{m['id']}"
        d.mkdir(exist_ok=True)
        (d / 'caption.txt').write_text(m.get('caption') or '', encoding='utf-8')
        parts = (m.get('children') or {}).get('data') or [m]
        for i, p in enumerate(parts, 1):
            ext = '.mp4' if p.get('media_type') == 'VIDEO' else '.jpg'
            if p.get('media_url'):
                fetch(p['media_url'], d / f'{i}{ext}')
            if p.get('thumbnail_url'):
                fetch(p['thumbnail_url'], d / f'{i}-oblozhka.jpg')
        print(f"{n:03d} {m['timestamp'][:16]} {m.get('media_product_type')}/{m.get('media_type')} {m['id']} {m.get('permalink')} | {(m.get('caption') or '')[:60]!r}")
    (OUT / 'spisok.json').write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'Всего постов в ленте: {len(items)}. Копия в {OUT}/ (артефакт запуска ig-backup)')
    return items


KEEP = ('lenta-2026-12/',)  # новая лента (Azat 2026-12-17): её посты wipe не трогает


def wipe(ig):
    log = json.loads(publish.LOG.read_text(encoding='utf-8'))
    keep = {rec.get('instagram') for k, rec in log.items() if k.startswith(KEEP)}
    items = [m for m in backup(ig) if m['id'] not in keep]
    print(f'К удалению: {len(items)} (новая лента не трогается: {len(keep - {None})})')
    by_id = {rec.get('instagram'): rec for rec in log.values() if rec.get('instagram')}
    failed = 0
    for m in items:
        try:
            publish.call('DELETE', m['id'])
            now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
            if m['id'] in by_id:
                by_id[m['id']]['instagram_deleted_at'] = now
            print(f"УДАЛЕНО {m['id']} {m.get('permalink')}")
        except publish.MetaError as e:
            failed += 1
            print(f"::error::{m['id']}: {e}")
            if 'code 4/' in str(e) or 'code 9/' in str(e) or 'limit' in str(e).lower():
                print('Лимит Instagram: остановка, остальное удалить позже'); break
        time.sleep(20)
    publish.LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'Удалено: {len(items) - failed} из {len(items)}')
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    page, name, ig, user = publish.accounts()
    print('Instagram:', user, ig)
    {'backup': backup, 'wipe': wipe}[sys.argv[1]](ig)
