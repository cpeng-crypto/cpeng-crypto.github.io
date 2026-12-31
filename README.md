# 彭聪 · 学术主页维护指南

在 GitHub 打开下表中的文件，点铅笔编辑，保存提交即可。也可以在本地编辑后预览，再推送到 GitHub。

| 要改什么 | 编辑哪里 |
| --- | --- |
| 姓名、职称、单位、邮箱、学术链接、头像文件名 | [_config.yml](_config.yml)，照片放在 [images](images/) |
| 简介、招生、研究方向、地址 | [about.md](_pages/about.md)，上方填双语字段，第二个 `---` 后写英文简介 |
| 首页动态 | [news.yml](_data/news.yml) |
| 全部论文和首页代表论文 | [publications.yml](_data/publications.yml) |
| 课程、学术活动、荣誉 | [teaching.md](_pages/teaching.md) · [activities.md](_pages/activities.md) · [awards.md](_pages/awards.md) |
| 简历、资源、菜单顺序 | [cv.md](_pages/cv.md) · [resources.md](_pages/resources.md) · [navigation.yml](_data/navigation.yml) |

**通用规则**　复制相邻条目再改。按文件顺序展示，最新内容放在对应分组最前面。用空格缩进，不用 Tab。包含冒号、星号或井号的文字用单引号包住，文字中的单引号写两次。中文字段通常以 `_zh` 结尾。

## 添加动态

在 `_data/news.yml` 顶部任选一种写法。日期可只写年份，首页默认展开前 5 条。

```yaml
- date: '2026-12'
  text: 'Our team received a best paper award.'
  text_zh: '团队获得最佳论文奖。'

- date: '2026-11'
  venue: '会议或期刊简称'
  title: '论文完整标题'
  url: 'https://example.org/paper'
```

第二种自动生成双语录用消息，链接可省略。若论文已填 `iacr`，可用同一编号（如 `iacr: 37675`）代替 `title` 和 `url`。

## 添加论文

在 `_data/publications.yml` 对应类别下复制一条。前四项必填，后面的字段按需保留。

```yaml
- title: 'Paper title'
  category: 'Conference Papers'
  authors: '<u>Student Name</u>, **Cong Peng\***'
  citation: '_Conference Name, **PKC 2026**_'
  selected: true
  dblp: 'conf/pkc/记录编号'
  badges:
    - { label: 'CCF B', level: b }
```

- `selected: true` 同时展示在首页，取消时删掉这一行。加粗用 `**姓名**`，通讯作者用 `\*`，学生用 `<u>姓名</u>`。
- 类别可选 `Conference Papers`、`Journal Articles`、`中文论文`、`Preprints`。会议简称和年份放在双星号中，期刊按 `'_Journal Name_, 2026, 12(3): 1-10.'` 填写。
- `dblp` 填 DBLP 链接中 `/rec/` 后的记录路径，去掉扩展名。可选 `iacr`、`eprint`、`arxiv`、`award`。不确定的字段直接省略。
- 评级每行一条。颜色 `a/b/c/d` 对应 A/B/C 或 1/2/3/4 区。分区沿用中科院 2025 年大类口径，可在同一行增加 `source` 和 `basis` 注明来源和依据。

## 添加课程、活动、获奖、履历或资源

在对应页面的 `sections` 中找到分组，在 `rows:` 下复制一项，保留原缩进。左栏填时间或简称，右栏填名称。可选 `note`、`note_zh` 和 `url`。

```yaml
  - label: 'Fall 2026'
    label_zh: '2026 年秋季'
    name: 'Cryptography'
    name_zh: '密码学'
```

## 本地预览

安装 Ruby 与 Bundler 后，在仓库目录运行 `./bin/preview`。打开 [本地首页](http://localhost:4002/)，保存后刷新。修改 `_config.yml` 后按 Ctrl+C 停止并重新启动。端口占用时可用 `PORT=4003 ./bin/preview`。

日常更新无需改动 `_layouts/`、`_includes/` 和 `assets/css/home.css`。生成目录 `_site/` 和本地备份目录 `local/` 不发布。
