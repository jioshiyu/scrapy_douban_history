# -*- coding: utf-8 -*-
import urllib.request as req, json, datetime, os
from bs4 import BeautifulSoup as BS

api = 'https://movie.douban.com/j/chart/top_list?type=4&interval_id=100:90&limit=20&start=0'

"""
User-Agent & Referer
不带 UA → 403
不带 Referer → HTTP 418 (“I’m a teapot”)
豆瓣对 榜单接口 和 子页面 都检查 Referer，必须给足“浏览器”特征。
"""
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36 Edg/126.0.0.0',
    'Referer': 'https://movie.douban.com/chart'
}

"""
JSON 而非 HTML
一开始走 typerank?type=4 HTML 页面，以为能用 bs4 直接抠 20 条链接，
结果页面懒加载，urllib 抓到的源码里 根本没有 <div class="movie-item"> → 链接列表为空 → 文件空白。
改走 JSON 接口 (/j/chart/top_list)，一次返回 20 条 list，字段干净，无需 bs4
"""
data = json.loads(req.urlopen(req.Request(api, headers=headers)).read().decode('utf-8'))
links = [f"https://movie.douban.com/subject/{item['id']}/" for item in data]

txt_name = f"history_top20_{datetime.datetime.now():%Y%m%d_%H%M%S}.txt"
with open(txt_name, 'w', encoding='utf-8') as f:
    for i, url in enumerate(links, 1):
        # 子页面也带完整 UA+Referer，避开 418
        h = req.urlopen(req.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36 Edg/126.0.0.0',
            'Referer': 'https://movie.douban.com/chart'
        })).read().decode('utf-8')
        s = BS(h, 'html.parser')
        title = s.select_one('h1 span[property="v:itemreviewed"]').get_text(strip=True)
        score = s.select_one('strong.rating_num').get_text(strip=True)
        year = s.select_one('span.year').get_text(strip=True).strip('()')
        line = f"{i:02}. 《{title}》  {score}分  {year}"
        print(line)
        f.write(line + '\n')

print('\nDone →', os.path.abspath(txt_name))