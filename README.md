# 彭聪 · 学术主页维护指南

在 GitHub 打开下表中的文件，点铅笔编辑，保存提交即可。也可以在本地编辑后预览，再推送到 GitHub。

| 要改什么 | 编辑哪里 |
| --- | --- |
| 姓名、职称、单位、邮箱、学术链接、头像文件名 | [_config.yml](_config.yml)，照片放在 [images](images/) |
| 简介、招生、研究方向、地址 | [about.md](_pages/about.md)，上方填双语字段，第二个 `---` 后写英文简介 |
| 首页动态 | [news.yml](_data/news.yml) |
| 未收录论文、奖项、通讯作者 | [手动论文](_publications/) · [单篇设置](_data/overrides.yml) |
| 期刊会议、评级、学生 | [venues.yml](_data/venues.yml) · [students.yml](_data/students.yml) |
| 课程、学术活动、荣誉 | [teaching.md](_pages/teaching.md) · [activities.md](_pages/activities.md) · [awards.md](_pages/awards.md) |
| 简历、资源、菜单顺序 | [cv.md](_pages/cv.md) · [resources.md](_pages/resources.md) · [navigation.yml](_data/navigation.yml) |

**通用规则**　复制相邻条目再改。除论文外按文件顺序展示，最新内容放在对应分组最前面。用空格缩进，不用 Tab。包含冒号、星号或井号的文字用单引号包住，文字中的单引号写两次。中文字段通常以 `_zh` 结尾。

## 添加动态

在 `_data/news.yml` 顶部任选一种写法。日期可只写年份，首页默认展开前 5 条。

```yaml
- date: '2026-12'
  text: 'Our team received a best paper award.'
  text_zh: '团队获得最佳论文奖。'

- date: '2026-11'
  venue: '会议或期刊简称'
  title: '论文完整标题'
```

第二种自动生成双语录用消息。收到录用邮件后直接填写 `date`、`venue`、`title`。动态与论文列表独立维护，无需先在 `publications.yml` 添加论文。

## 维护论文

[DBLP 主页](https://dblp.org/pid/35/408-5.html)已收录的论文会自动加入列表。无需下载 BibTeX 或编辑 `_data/publications.yml`，这个文件每次构建都会重新生成。

### 论文页筛选

可按类别和年份组合筛选论文，也可搜索标题、作者和会议期刊。中英文期刊的等级与分区默认隐藏，勾选「显示期刊等级」可查看，重置后恢复隐藏。会议评级始终显示。

### IACR ePrint 预印本

每日同步也会查询 [IACR ePrint 作者目录](https://eprint.iacr.org/search?authors=Cong+Peng)。首次导入要求完整署名 Cong Peng 且至少有一位 DBLP 已知合作者。独著或合作者全新的记录会在日志中提示，确认后可在 `_data/overrides.yml` 添加 `eprint/2026/3429: {hidden: false}`，换成实际编号。设为 `true` 可忽略该来源的记录，已收录的 DBLP 论文仍按 DBLP 编号管理。

未发表的记录进入 Preprints，正式版本匹配后只保留一篇并附 ePrint 链接。若正式版改了标题，可在正式论文的 MD 或 DBLP 单篇设置中填写 `eprint: '2026/3429'` 来关联。无需重复添加预印本，也无需编辑 [自动生成的缓存](scripts/eprints.yml)。

### 刚录用、DBLP 还没收录

在 [\_publications](_publications/) 新建一个文件，例如 `2026-example.md`，复制下面的内容。文件名自定，每篇一个文件。

```yaml
---
title: 'Paper title'
authors: 'First Author, Cong Peng, Last Author'
venue: TDSC
year: 2026
corresponding: [Cong Peng]
---
```

前四项必填。作者用英文逗号分隔。`venue` 优先填 [venues.yml](_data/venues.yml) 中的简称。新期刊可直接写全名，新会议还要加 `category: Conference Papers`。年份未知时填 `year: early access`。可选填 `details: '23(2): 100-120'`、`doi: '10.…'`、`award: Best Paper`。

正式收录后，标题忽略大小写和标点后相同、且有共同合作者或作者列表相同的唯一记录会自动合并。保留 MD 即可，正式信息以 DBLP 为准，通讯作者、奖项等标记会保留。若改过标题或有多个匹配，在 MD 中加一行 `dblp: conf/pkc/DaiHKPY26`，换成实际编号。相似标题只在构建日志中提示。

### 已收录的论文

从论文页点 DBLP，复制网址中 `/rec/` 后的路径，去掉末尾的 `.html`。在 [overrides.yml](_data/overrides.yml) 找到或新增该编号，例如下面这条已有记录。

```yaml
conf/pkc/DaiHKPY26:
  iacr: 36564
```

- 首页不展示论文列表，已保留的 `selected` 标记不影响展示。同一字段优先采用 overrides 的值。可按篇修正 `title`、`year` 或添加 `corresponding`、`award`。
- 在 [students.yml](_data/students.yml) 每行写一个 `- 姓名`，所有同名作者自动加下划线。本人姓名自动加粗。
- 在 [venues.yml](_data/venues.yml) 复制同类条目。`series` 填 DBLP 编号去掉最后一段后的路径，如 `conf/pkc`。分类可选 `Conference Papers`、`Journal Articles`、`中文论文`、`Preprints`。
- CCF 与中科院 2025 年大类分区在 `badges` 下维护，如 `- {label: CCF B, level: b}`。颜色 a/b/c/d 对应 A/B/C 或 1/2/3/4 区。单篇有例外时可在 overrides 或 MD 中单独写 `badges`。

### 论文展示年份

只展示 2019 年及以后的论文。DBLP 和手动论文均适用，单篇 `hidden: false` 不能绕过年份限制。`early access` 暂不受年份限制，仍遵循期刊和单篇隐藏设置。调整起始年份可修改 [同步脚本](scripts/sync_dblp.py) 中的 `MIN_PUBLICATION_YEAR`。原始数据保留。

### 隐藏期刊或单篇论文

- **整个期刊**　在 [venues.yml](_data/venues.yml) 对应条目下加 `hidden: true`，与 `name` 同级。已为 `INFORMATION` 启用，现有和今后同步的论文都会隐藏。手动论文写 `venue: INFORMATION` 即可沿用此设置。
- **单篇论文**　在 [overrides.yml](_data/overrides.yml) 对应编号下加 `hidden: true`。尚未收录的论文可直接在 MD 头部添加，正式收录后保留该设置。
- **单篇例外**　填 `hidden: false` 可覆盖期刊设置。删除单篇的 `hidden` 后重新沿用期刊设置。默认展示，隐藏后不出现在论文列表。原始数据和独立维护的动态不受影响。

例如，要单独恢复 Information 的这篇论文，可在 overrides 中添加以下内容。

```yaml
journals/information/LanCLZLP26:
  hidden: false
```

### 自动更新与发布

首次启用时，在仓库 Settings → Pages → Build and deployment → Source 选择 **GitHub Actions**，允许工作流向 master 写入生成文件。

- 每天北京时间 06:17 定时请求 DBLP 和 IACR ePrint。需要立刻同步时打开 Actions → Publications and Pages → Run workflow，选择 master。
- 推送到 master 时，使用仓库内的缓存重新生成并发布，手动添加论文无需等到第二天。
- 接口失败、数据不完整或旧编号消失时，继续使用 [上次的快照](scripts/dblp.xml)。在 Actions 日志查看警告。若 DBLP 永久更改编号，需核对新旧记录并更新快照与对应的 overrides。

## 更新学术活动

在 [activities.md](_pages/activities.md) 的 `board` 下找到对应分组。新会议或期刊可复制一张卡片，`label` 填简称，`name` 填全名。同一会议再次任职时，在原卡片的 `years` 中增加一项即可，年份自动倒序排列。年份链接可省略。期刊没有年份时用卡片的 `url` 链接官网。

```yaml
  - label: TrustCom
    name: IEEE International Conference on Trust, Security and Privacy in Computing and Communications
    years:
    - year: 2023
      url: https://hpcn.exeter.ac.uk/trustcom2023/index.php
```

## 更新教学课程

在 [teaching.md](_pages/teaching.md) 的本科或研究生分组下复制课程。再次开课时只需在原课程的 `terms` 中添加学期。季节用 `Spring`、`Summer`、`Fall` 或 `Winter`，页面自动翻译并倒序排列。学期可加 `url`，课程可加 `description` 和 `description_zh`。

```yaml
  - name: Cryptography
    name_zh: 密码学
    terms:
    - {year: 2022, season: Fall}
    - {year: 2021, season: Spring}
```

## 添加获奖、履历或资源

在对应页面的 `sections` 中找到分组，在 `rows:` 下复制一项，保留原缩进。左栏填时间或简称，右栏填名称。可选 `note`、`note_zh` 和 `url`。

## 本地预览

安装 Ruby、Bundler 和 Python 3 后，首次运行 `python3 -m pip install PyYAML beautifulsoup4`。在仓库目录运行 `./bin/preview`，打开 [本地首页](http://localhost:4002/)。端口占用时可用 `PORT=4003 ./bin/preview`。

预览启动时自动离线生成论文。修改论文源文件后，在另一终端运行 `python3 scripts/sync_dblp.py` 再刷新。加 `--refresh` 可联网更新 DBLP 和 IACR ePrint。两个来源分别缓存，单个来源请求失败时继续使用它上次成功的结果。修改 `_config.yml` 后按 Ctrl+C 重启预览。
