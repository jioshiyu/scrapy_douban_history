# -*- coding: utf-8 -*-
import scrapy

class HistorySpider(scrapy.Spider):
    name = 'history'
    allowed_domains = ['movie.douban.com']

    # Scrapy 2.13+ 推荐写法：async def start();
    # 旧写法 start_requests() 仍能用，但会触发 inspect 检查导致 OSError
    async def start(self):
        # 只抓一页 JSON（20 条），最快验证流程。
        # 豆瓣榜单接口是 GET 请求，返回纯 JSON列表；
        # 不需要解析 HTML，所以也不用 XPath/CSS 选择器。
        url = 'https://movie.douban.com/j/chart/top_list?type=4&interval_id=100%3A90&action=&limit=20&start=0'
        headers = {'Referer': 'https://movie.douban.com/chart'}  # 豆瓣对 AJAX 请求会检查 Referer，不加返回 418
        yield scrapy.Request(url, headers=headers, callback=self.parse)

    def parse(self, response):
        # response.json() 直接把 bytes → dict/list，等价于 json.loads(response.text)
        # 返回结构：List[Dict]，每条 Dict 就是一部电影
        data = response.json()
        for item in data:  # data 就是列表
            yield {
                'rank': item['rank'],
                'title': item['title'],
                'score': item['score'],
                'link': f"https://movie.douban.com/subject/{item['id']}/",  # 去空格
            }