# 案例库：近期五期怎么做的、做得怎样（新选题先对照这里选做法）

每期成片的联系表（画面窗口每 7 秒左右一帧）在本分支 `cases/sheets/`，看一眼就知道这种做法长什么样。成片本身含新闻画面和用户克隆配音，不进公开仓库（这类会话也不能建 Release），在用户本地。
每期的代码、分镜表、来源表在各自分支的 `demos/<项目>/`：`collab/anthropic-ipo`、`collab/social-benchmarks`、`collab/ukraine-war-long`、`collab/buffett-legacy`、`collab/xianyu-tax`。

## 一、选题 → 做法 对照表（开工第 0 步先查）

| 题材类型 | 代表案例 | 推荐做法 | 画面主力 | 素材主要从哪来 | 原声 |
|---|---|---|---|---|---|
| **科技 / 商业公司热点**（上市、财报、人事） | ① Anthropic 上市破发 | 精细动画版：每句一张叙事插画 + 图生视频 + 网页组件 | 插画 ⅓、新闻 ⅓、组件 ⅓ | Grokbot（PR 协作）；没有 Grokbot 时用 API易 付费生图（先报价） | 新闻台主播、当事人采访，前三分钟每 20 秒一段 |
| **国际时政长线解读**（战争、谈判、地缘） | ③ 俄乌战争为什么停不下来 | 新闻片段 + 点阵示意地图 + 数据组件（无插画） | 新闻 ½、地图 / 组件 ½ | Dailymotion 上新闻机构官方账号（euronews、DW、France 24、AFP…） | 领导人本人讲话、当地民众、记者 |
| **人物（逝世、传记、人生启示）** | ④ 巴菲特走了 | 真实资料纪录路线：纪录片片段、老照片、原始文件荧光笔 | 资料画面 ½、原件 / 组件 ½ | archive.org（HBO 纪录片、C-SPAN 存档）、讣告新闻（Dailymotion）、本人写的原始文件（股东信 PDF） | 本人原声（采访、作证、纪录片），越“像他”越好 |
| **民生政策科普**（税、社保、平台规则） | ⑤ 闲鱼卖闲置要交税吗 | 新闻口播 + 官方原文高亮 + App 截图卡 + 票据算账 | 新闻 / 截图 ½、算账 / 流程组件 ½ | 央视网（搜索接口）、新闻报道截图、政府网 / 税务总局原文、报道配图里的 App 截图 | 央视主播、记者、街采群众 |
| **社会焦点事件**（案件、事故、事件进展） | ② 社会焦点试片 | 常驻 HUD（时间戳 + 小地图 + 进度条）+ 会长大的时间轴 | 一张长大的主画布 | 通报原文、新闻截图 | 视素材而定 |

判断口诀：**有大量新闻画面 → 新闻片段为主；有本人的老影像 → 资料纪录为主；讲规则 → 原文 + 算账为主；什么都没有 → 叙事插画**。

## 二、五期的数字

| # | 片子 | 时长 | 每分钟画面变化 | 中位间隔 | 第一分钟 | 原声 | 主要问题 |
|---|---|---|---|---|---|---|---|
| 参考 | Brain Opener《Anthropic》 | 11.8 分 | 31.8 | 0.8 s | 46 | — | — |
| ① | Anthropic 上市破发 v4 | 6:35 | 15.3 | 3.3 s | 25 | 12 | 切换偏少 |
| ② | 社会焦点试片 | 1:00 | — | — | — | 0 | 无配音试片 |
| ③ | 俄乌战争 v1 | 5:41 | 16.0 | 2.8 s | 19 | 9 | 长原声字幕出画、原片自带字幕叠字 |
| ④ | 巴菲特 v2 → v4 | 5:36 → 5:54 | 13.7 → 18.3 | 2.0 → 2.1 s | 20 → 27 | 6 → 8 | v2 像幻灯片（黑底文字卡占 62%） |
| ⑤ | 闲鱼个税 v1 | 5:34 | 18.5 | 2.1 s | 16 | 4 | 央视字幕条裁不干净 |

量法：`ffmpeg -i 成片.mp4 -vf "crop=1080:608:0:600,scale=720:405,select='gt(scene,0.18)',showinfo" -f null - 2>&1 | grep -c pts_time`，除以分钟数。目标每分钟 25 次以上，单画面不超过 4 秒不变。

## 三、每期的要点

### ① Anthropic 上市四天破发（科技商业，精细动画版）
- 做法见 `animated-film.md`。31 段叙事插画图生视频（Grokbot 免费出），冷开场两句原声 6 秒讲完反差。
- 学到：黄金 5 秒（第一句就点题）、前三分钟多塞当事人原声、数据图要动。

### ② 社会焦点试片（HUD + 时间轴）
- 对标拆解见 `research/social-benchmarks/拆解报告_v1.md`（华邮 HUD、回形针 / 衣戈“一张图一直长”）。
- 地图不画国界线：用点阵示意。HUD 日期翻页要写成 t 的纯函数（并行截图时不能依赖上一帧）。

### ③ 俄乌战争为什么停不下来（国际时政，无插画）
- 没有 Grokbot、YouTube 封云端 IP → 改用 Dailymotion：`dms.py` 搜新闻机构官方账号，`-S res:1080` 下载（别用 `b[height<=720]`，会挑到竖版小图）。
- 新组件：点阵示意地图（geoBoundaries 省界生成，标“示意图 · 战线为公开报道的大致走向”）、天数对比、空袭点阵、双方条件、谈判时间轴、天平。
- 修过的引擎 bug：第一个镜头初始 `on: true` 导致永远不显示（改 `on: null`）。新增 `vframe`（竖版素材装竖卡 + 模糊铺底）。
- 未修：长原声字幕出画（后来在 ④ 里改成分行）、euronews 片子自带英文字幕。

### ④ 巴菲特走了（人物，真实资料纪录路线）
- v2 失败的教训：没有插画就用黑底文字卡顶，**62% 时长是纯文字卡**，用户一眼看出“差点意思”。对照参考片后改成资料路线（用户选的“C”）。
- 素材：archive.org 搜 HBO《成为沃伦·巴菲特》整片（88 分钟）和 C-SPAN 1991 听证；先转写整片、按关键词定位（McDonald's、Carnegie、cigar、Berkshire、Munger），每个故事都找到对应老画面和本人原声。股东信 PDF 用 `pdftotext -bbox-layout` 找到原句坐标，`doc` 组件荧光笔划出。
- 新组件 / 能力：`multi`（一句多画面）、`dim`（资料画面上叠字自动压暗）、`empire` 大画布横移、财富曲线、报价单、菜单板、赌约对比条。
- 独立审片（子代理）抓到的：画面和旁白不对题 6 处（奥巴马颁奖、冰雪皇后瓶盖当可乐、1929 股灾报纸当老房子）、HBO 时间码、菜单价位和他本人原话矛盾、原声字幕叠旁白字幕。**每期出片前都要跑一次独立审片。**
- 4:3 老画面放在 16:9 里的，时间码在 4:3 画面内部：先裁出 4:3 区域再放大，单纯放大 12% 不够。

### ⑤ 闲鱼卖闲置要交税吗（民生政策科普）
- 用户的定稿 2060 字（8 分钟）→ 压到 1369 字（5 分钟），只删不改；两处查不到出处的说法（“联合早报”“闲鱼客服原话”）换成有出处的说法并告诉用户。
- 素材：央视网搜索接口 `search.cctv.com/ifsearch.php`（type=video，跳过整档节目只要单条），yt-dlp 下载只有 480×270（720p 流是加密的，不破解）。**央视字幕条从画面约 69% 高度开始**：裁 `crop=320:180:80:2` 再放大，一次裁干净。
- 新闻报道截图：`doc_shot.mjs` 在浏览器里按短语找到坐标，直接给 `doc` 组件当荧光笔框；报道里的 App 截图（腾讯财经配图）用 `appshot` 组件装进手机框，“取消勾选”做成手指点下去、勾变空的动画（标示意）。
- 新组件：`appshot`、`flow`（报送流程 + 盖章）、`mockstat`（据报道数字画的 App 示意）、`receipt`（票据拼贴算账）、`threelines`（对号入座）、`balance`、`tip`。

## 四、这个云环境里找素材，哪些路通

### 找素材的优先顺序（用户定的）
1. **先走免费的路自己下**：央视网、Dailymotion、archive.org、新闻网页 / 政府网截图、PDF 原件、Wikimedia。图片基本都在这一步解决。
2. **免费下不到才用 TikHub**（付费 API，用户给 TikHub 主要是怕下不了）：YouTube、抖音、快手、TikTok、Instagram、小红书（按笔记链接）。先确定要用哪几条，**只对真正用上的片段调用**，不批量乱下。每次请求不到半美分，失败的请求不扣费，一期控制在几毛钱以内。
3. **都下不到**：B 站、微博只当线索，换平台找同一条新闻；非要用就在用户 Mac 上下。真没有真实画面，才考虑 API易 生图（花钱先问）。

### TikHub 用法（2026-12 实测）
密钥存在环境的 Network secrets 里（主机 `api.tikhub.io`，代理自动加 `Authorization: Bearer`），直接 `curl https://api.tikhub.io/api/v1/...` 就行，命令里不写密钥。接口文档：`https://api.tikhub.io/openapi.json`（每个接口描述末尾有“示例”参数；报 400 时先用示例参数试，分清是参数问题还是接口问题）。余额：`/api/v1/tikhub/user/get_user_info`。

| 平台 | 搜索 / 取详情 | 下载 | 备注 |
|---|---|---|---|
| YouTube | `youtube/web/search_video`；`youtube/web_v2/get_video_streams_v2?video_id=` | ✓ | 链接会 302 跳转，`curl -L`；`adaptive_formats` 里 itag 137 = 1080p 视频流（另配音频流）；v1 的 `get_video_streams` 不带链接 |
| 抖音 | `douyin/search/fetch_video_search_v2`（POST JSON：keyword、cursor、sort_type） | ✓ | `video.play_addr.url_list[0]` |
| 快手 | `kuaishou/app/search_comprehensive?keyword=` | ✓ 1080×1920 | |
| TikTok | `tiktok/app/v3/fetch_video_search_result`（keyword、offset、count、sort_type、publish_time、region） | ✓ | 用 `play_addr.url_list`，别用正则捞 .mp4（会捞到背景音乐）；偶发 400，重试 |
| Instagram | `instagram/v2/search_reels?keyword=` | ✓ 720p | 用 `video_versions[0].url` |
| 小红书 | 搜索接口目前报 400；`xiaohongshu/app_v2/get_video_note_detail?note_id=` | ✓ 720×1280 | 让用户发笔记链接 |
| B 站 | `bilibili/web/fetch_general_search`、`fetch_one_video`、`fetch_video_playurl` | ✗ | 视频 CDN 拒绝云端 IP（Akamai 403 / EdgeOne 567）。换镜像主机重试会被安全检查判成绕过限制，**不要试** |
| 微博 | `weibo/web_v2/fetch_realtime_search` | ✗ 403 | 同上，不要加请求头硬试 |
| X / 西瓜 | 搜索报错 / 结果里没有视频 ID | 未验证 | |

### 各来源现状

| 来源 | 状态 | 用法 |
|---|---|---|
| YouTube | 直连 ✗（云端 IP 要求登录验证）；TikHub ✓ | 见上表 |
| 抖音 / 快手 / TikTok / Instagram / 小红书 | TikHub ✓ | 见上表 |
| Dailymotion | ✓ | `scripts/dms.py` 搜索；yt-dlp `-S res:1080` |
| archive.org | ✓（大文件慢，20 分钟一个 1.5 GB） | `scripts/ia_get.py`；先看 metadata 选最小的 mp4 |
| 央视网 | ✓ 只有 480p | `scripts/cctv_search.py`；裁字幕条 |
| B 站 / 微博 | 搜索 ✓，视频下载被拒（含 TikHub 给的链接） | 只当线索；要用就在用户 Mac 上下 |
| Wikimedia Commons | 时好时坏（429） | 带 UA、每次请求间隔 4 秒 |
| 新闻网页、政府网 | ✓（澎湃 403） | `scripts/shot_pages.mjs` 全页截图 + 图片列表；`scripts/doc_shot.mjs` 按短语截文档 |
| PDF 原始文件 | ✓ | `pdftoppm` 出图、`pdftotext -bbox-layout` 找坐标 |
| API易（生图 / 图生视频） | ✓ 付费 | 花钱前先问用户 |

## 五、每期都要做的自查（顺序）
1. 定稿先数字数（263 字 ≈ 1 分钟），超长第一时间说。
2. 找不到出处的说法，录音前就提出来。
3. 配音回来：识别一致度、补录、语速低于 250 才变速。
4. 组件截图联系表（`shoot.mjs still`）看排版。
5. 渲染后：量画面变化频率、响度，抽帧看字幕和原片字条。
6. 开一个子代理独立审片，按 P1 / P2 / P3 修，再交付。
