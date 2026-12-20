# 豆瓣历史片榜单爬虫（Scrapy + urllib 双实现）

《Python 程序设计》课程项目：爬取豆瓣历史片榜单 Top 20，对比两种实现路径，并对结果做数据可视化。

> 本仓库是从本地实验目录导出的**公开脱敏副本**：姓名、学号等个人信息已移除，本地路径已做通用化处理。原实验目录混有大量无关的第三方游戏模型资源与虚拟环境，本导出仅保留课程项目的核心代码。

## 两种实现

| 目录 | 方式 | 说明 |
|---|---|---|
| `douban_history/` + `scrapy.cfg` | **Scrapy 框架** | 主实现。异步 `start()`、JSON 接口解析，输出 rank/title/score/link 四个字段 |
| `urllib_version/douban_history.py` | **urllib + BeautifulSoup** | 对照实现。走同一 JSON 接口拿链接，再逐条抓子页面解析标题/评分/年份，写文本文件 |
| `draw.py` | 数据可视化 | 读取爬取结果，用 pandas / seaborn / matplotlib 出图，含跨操作系统中文字体兼容处理 |

## 技术要点

- 榜单接口是 AJAX JSON：直接请求 `/j/chart/top_list` 返回纯 JSON 列表，比抓 HTML 页面再用 CSS 选择器更稳（HTML 页为懒加载，源码里没有目标节点）。
- 豆瓣对榜单接口和子页面都校验 `Referer`，缺失返回 418；同时需要常规 `User-Agent`，否则 403。
- `settings.py` 设置 `ROBOTSTXT_OBEY = False`、`DOWNLOAD_DELAY = 1`（限速，礼貌爬取）。
- Scrapy 2.13+ 用 `async def start()` 替代旧的 `start_requests()`，避免 inspect 检查触发 OSError。

## 运行方式

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. Scrapy 版：在工程根目录执行
scrapy crawl history -O history.csv

# 3. urllib 版：直接运行脚本，生成 history_top20_<时间戳>.txt
python urllib_version/douban_history.py

# 4. 可视化（默认读取同目录 history.csv；也可传路径：python draw.py path/to/history.csv）
python draw.py
```

## 说明

本项目仅用于课程学习，演示公开数据的爬取与可视化；请遵守目标网站的 robots 协议与服务条款，控制请求频率。

## 许可

All rights reserved（仅学术使用，引用请注明）（见 `LICENSE`）。
