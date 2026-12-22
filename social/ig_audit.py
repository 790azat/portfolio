#!/usr/bin/env python3
"""Проверка Instagram @evnweb на упоминания цен: описание профиля, подписи постов, активные сторис.
Azat 2026-12-22: из Instagram убрать все цены. Только читает, ничего не меняет."""
import re
import publish

PRICE = re.compile(r'֏|драм|դրամ|AMD|\d[\d  ]*000|\bцен|\bգին|\bprice|стоит|արժե', re.I)


def main():
    page, name, ig, user = publish.accounts()
    me = publish.call('GET', ig, fields='username,name,biography,website,media_count')
    print('Профиль:', me.get('username'), '| имя:', me.get('name'), '| сайт:', me.get('website'), '| постов:', me.get('media_count'))
    bio = me.get('biography') or ''
    print('Описание:', bio.replace('\n', ' / '))
    print('  ЦЕНА В ОПИСАНИИ' if PRICE.search(bio) else '  в описании цен нет')
    media = publish.call('GET', f'{ig}/media', fields='id,caption,permalink,timestamp', limit=100).get('data', [])
    for m in media:
        hits = sorted({h.group(0) for h in PRICE.finditer(m.get('caption') or '')})
        print(f"Пост {m['timestamp'][:10]} {m['permalink']}: {'ЦЕНА: ' + ', '.join(hits) if hits else 'цен нет'}")
    st = publish.call('GET', f'{ig}/stories', fields='id,media_type,permalink,timestamp').get('data', [])
    print('Активных сторис (24 ч):', len(st))
    for s in st:
        print('  сторис', s.get('timestamp'), s.get('permalink'))


if __name__ == '__main__':
    main()
