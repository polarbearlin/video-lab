# 《海啸》试片：哪些是事实，哪些是示意

## 有出处的事实
| 片中内容 | 出处 | 备注 |
|---|---|---|
| 1896 年明治三陆海啸；离岸约 20 英里（约 30 公里）的渔民没察觉，回港才发现村子没了；船下的浪约 15 英寸（约 40 厘米） | [USGS 旧页存档](https://webarchive.library.unt.edu/eot2008/20080916213805/http://earthquake.usgs.gov/regional/world/events/1896_06_15.php)、[维基百科](https://www.wikipedia.org/wiki/1896_Sanriku_earthquake) | 15 英寸和 20 英里是 USGS 页面转引《The Physics Behind the Wave》的说法，没有独立实测 |
| 最高爬高 38.2 米，地点绫里湾 | [日本气象厅仙台台专题页](https://www.data.jma.go.jp/sendai/knowledge/earthquake/meijisanrikujisin/meijisanriku.html)、[历史地震研究会](https://www.histeq.jp/kaishi/HE23/23_154.pdf) | 爬高 = 水沿坡冲到的海拔，不是浪高；有学者质疑其精度 |
| 深海时速约 700–800 公里，近岸 30–50 公里 | [NOAA 传播](https://noaa.gov/jetstream/tsunamis/tsunami-propagation)、[NOAA 科普](https://noaa.gov/explainers/science-behind-tsunamis) | 片中读数按 √(重力×水深) 计算 |
| V 形海湾会放大海啸 | [日本地震调查研究推进本部](https://www.hp1039.jishin.go.jp/eqchreng/4-2-1.htm) | 是否放大也看波的周期和海湾形状，不是所有海湾都放大 |
| 冲进海湾可能成“墙” | [绫里湾研究，2020](https://link.springer.com/doi/10.1186/s40623-019-1128-1) | 模拟显示浪头在湾内变陡成涌波；很多海啸到岸更像急涨的潮水，所以文案写“可能” |
| 津波 = 港口 + 浪 | [维基百科](https://www.wikipedia.org/wiki/1896_Sanriku_earthquake) | 这个词早于 1896 年 |

## 自己算出来的（`sim.py`，浅水方程）
- 两种海岸水深、来浪完全相同，只改海湾宽度：平直海岸爬高 2.0 米，收窄海湾 4.5 米，约 2.2 倍。
- 静水测试误差为 0。网格从 40 米加密到 10 米，倍数为 2.1 / 2.2 / 2.2；绝对高度仍随加密略涨（平直 1.8→1.9→2.0，海湾 3.6→4.2→4.5），所以倍数比具体米数更可信。
- 地形是假想的，不是绫里湾，不能拿 4.5 米去对 38.2 米。

- v2 样片里的水槽读的是同一份模拟：岸线处浪高 1.9 米和 3.8 米，正好一倍；加密网格后这个倍数稳定在 2.0 左右。

## 示意画面
船、村庄、浪墙、山坡、车流都是示意；竖直方向和起伏都放大过，片中已标注。
