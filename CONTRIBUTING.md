# 补充项目和维护榜单

发现漏收的仓库、过时说明、同名替换或失效链接，可以[提交线索](https://github.com/EthanHuangEbor/awesome-buaa/issues/new?template=project.yml)。请给出公开仓库地址、与北航的联系、主要用途，以及能支持这段说明的项目页或 README。不要提交账号、学号、令牌、群邀请码或私人资料。

## 三个入口

| 入口 | 你可以做什么 |
| --- | --- |
| [仓库榜单](https://ethanhuangebor.github.io/awesome-buaa/) | 搜索、筛选、看 Star 排名和老项目的去向 |
| [子项目维护](https://ethanhuangebor.github.io/awesome-buaa/#recruit) | 直接给已收录的项目贡献代码、校对指南、按学期整理资料，或发布维护招募 |
| [项目维护](https://ethanhuangebor.github.io/awesome-buaa/#maintain) | 和我们一起维护 Awesome BUAA 目录，发现新仓库、改进分类、评估老项目 |

## 项目维护

[维护清单](COMMUNITY.md) · [补充新仓库](https://github.com/EthanHuangEbor/awesome-buaa/issues/new?template=project.yml) · [分类校对或老项目分流](https://github.com/EthanHuangEbor/awesome-buaa/issues/new?template=community.yml) · [公开提议](https://github.com/EthanHuangEbor/awesome-buaa/issues)

### 持续收新

每周一北京时间 07:47，[检索工作流](https://github.com/EthanHuangEbor/awesome-buaa/actions/workflows/discover.yml)通过 GitHub 搜索近 8 天新建、近 30 天有推送的公开仓库。按名称和 GitHub 仓库 ID 查重，排除已知项目、空仓库、已归档项目及普通 Fork。每次查询最多取 100 条，按校园生活相关的线索筛出最多 12 项，写入当次运行摘要。搜索有遗漏，也欢迎人工推荐。

1. 看运行摘要、公开提议和原仓库，核对北航关联、用途、作者与是否重复。将值得继续核实的项目整理到 [data/candidates.tsv](data/candidates.tsv)，填入原仓库名、拟归类 ID、用途、待核问题、固定来源、初筛日期。
2. 结合公开原文和贡献者的补充，记录收录理由、分类与待核点。候选只在项目维护页展示，不参与 Star 排名。
3. 负责人确认后，将候选从候选表移到项目清单，补充标签并刷新快照。未确认的项目留在待审区。只读检索不会修改清单或自动发 Issue。

### 分类校对和老项目分流

先看[细分筛选](https://ethanhuangebor.github.io/awesome-buaa/#filters)和[校对案例](https://ethanhuangebor.github.io/awesome-buaa/#classify)，对照原文修订主分类、校区、平台、人群与主题，区分课程原型、计划功能和当前支持的功能。

对于榜单中的老项目，保留原有分类与总榜名次，再按使用价值标记去向。两个去向互斥，证据不足时先不标记。仅凭低 Star、长时间没推送、GitHub 归档或一次运行失败，不能判断项目已经失去实用价值。

| 去向 | 判断依据 | 怎样跟进 |
| --- | --- | --- |
| [兄弟救一下](https://ethanhuangebor.github.io/awesome-buaa/#repair) | 需求还在，迁移数据、更新依赖或替换平台后有机会继续使用 | 提出一个能验证的迁移方案。可复用的版本经确认后撤掉复活标记，并补充新入口 |
| [兄弟走好 · 赛博纪念堂](https://ethanhuangebor.github.io/awesome-buaa/#museum) | 原用途已经结束，存在停服、系统换代或旧版完全被替代的依据，值得留存历史 | 按退场原因分组，保留作者、贡献和出处。发现仍有实际价值时重新评估，可撤下或转入复活清单 |

**举个例子**　「北航漫游」原来只标学院路，[原文](https://github.com/GGGengXXX/BUAA-Atlas/blob/75a7752ad960a539258802322774ff5e30cae19b/README.md?plain=1#L1-L10)还列出了沙河。把校区改成「学院路、沙河」，就能让两个校区的同学都找到它。一次这样的更正就算一份贡献。

### 从提议到收录

1. 在 Issues 中留下线索或认领范围。请注明日期和公开依据，回忆可以只写大致年份。有现成改动也可以发 PR 并关联讨论。
2. 维护者和贡献者核对原始资料，整理改前、改后和待确认事项。有争议时保留不同来源和日期，暂不下定论。
3. 仓库负责人复核决定是否合入。自动检查只验证格式和页面一致性。Issue、未经审核的 PR 和 AI 建议都不会自动进入榜单。
4. 合入后可在原讨论记录结果和对应提交。项目情况有变、原作者希望更正或撤下时，可以沿用同一表单。

本站只整理索引、故事和修复线索。给原项目提交代码请遵循其许可与贡献要求。已归档的项目也能作为历史案例讨论，先确认许可再另行发布修改版。请用模拟数据复现问题，勿提交真实成绩、私人对话、未脱敏截图或他人的作品原件。

## 收录范围

- 收录与北京航空航天大学学生生活、校园服务、学习和发展直接相关的公开 GitHub 仓库。校区地图、社团网站、校内比赛、院系资料、课程讲义、论文模板和校园应用都可以提交。校园应用原型可以收录，请在说明中标明项目性质。
- 没有最低 Star 限制。一个仓库只在一个主要分类出现。同一项目的独立客户端、服务端或有北航适配的分支可以分别收录。普通镜像和未作实质修改的 Fork 优先保留上游。
- 一般不收仅在作者单位提到北航的研究代码、通用软件、个人主页、重复备份、单次作业提交和只有空目录的项目。没有校园用途的引流内容、窃取凭据或专门伪造记录的脚本不收录。
- 已归档项目保留标记。历史指南和原型可能已经过时或停服。项目链接用于查找资料，收录不代表校方认可，也不代表经过代码审计。使用前应确认校规、账号权限、个人信息处理方式与原项目许可。

## 怎么找到这些仓库

首轮检索于 2026-12-13 完成，以北京时间为准。先从 GitHub 仓库搜索、主题标签和组织公开项目汇总候选，再沿已有目录、团队说明和项目 README 补充。检索缓存按仓库 ID 去重后有 5,093 个候选，包含同名、误匹配和一次性课设。经分类筛选、补查及公开状态核验，首版收录 700 个仓库。

| 检索方向 | 可复查的入口 |
| --- | --- |
| 校名和常用写法 | [BUAA](https://github.com/search?q=buaa&type=repositories)、[北航](https://github.com/search?q=北航&type=repositories)、[Beihang](https://github.com/search?q=beihang&type=repositories)、[北京航空航天大学](https://github.com/search?q=北京航空航天大学&type=repositories) |
| 跨年份搜索 | 按创建日期分段翻页，例如 [2023 年创建的 BUAA 项目](https://github.com/search?q=buaa+created%3A2023-01-01..2023-12-31&type=repositories)。结果过多时继续缩短区间，低星项目也在检索范围内 |
| README 和主题 | [北航与校园](https://github.com/search?q=北航+校园+in%3Areadme&type=repositories)、[北航与宿舍](https://github.com/search?q=北航+宿舍+in%3Areadme&type=repositories)、[BUAA 与课表](https://github.com/search?q=buaa+课表+in%3Areadme&type=repositories)、[BUAA 主题](https://github.com/topics/buaa)。另查校车、食堂、沙河、学院路、选课、网盘、图书馆、校园网等 |
| 社区和院系 | [buaahub/awesome-buaa](https://github.com/buaahub/awesome-buaa)、[BUAASubnet](https://github.com/BUAASubnet)、[BHOSC](https://github.com/BHOSC)、[北航 ACM](https://github.com/buaaacm)、[Awesome BUAA CS](https://github.com/awesome-buaa-cs)、[软件学院学生会资料站](https://github.com/Soft-Where-21)、[软件学院编译原理](https://github.com/BUAA-SE-Compiling) |

GitHub 索引、仓库可见性和名称随时可能变化。没有在公开元数据或 README 中写明北航的项目尤其容易漏掉。欢迎通过 Issue 补充。

## 如何计算名次

[原始清单](data/projects.tsv)保存仓库名、分类和中文说明。[快照](data/stars.json)记录每个项目在 [GitHub GraphQL API](https://docs.github.com/en/graphql) 中的仓库 ID、当前全名、Star 数、最近推送日期、归档和 Fork 状态。

1. 读取公开仓库的 `stargazerCount`，按数值降序排列。同星按 `owner/repo` 忽略大小写排序并连续编号。分类页保留总榜名次。最近推送取自 `pushedAt`，可能来自任意分支。
2. 仓库重命名时展示 GitHub 返回的新全名。若原路径被其他仓库占用或两条记录指向同一 ID，更新停止，需先人工核实。
3. 无法公开访问或 Git 历史为空的仓库暂时退出榜单。正常的零 Star 项目保留。GitHub 接口报错或超过一成项目同时缺失时，整批更新停止，保留上次成功快照。

## 子项目维护

[在线查看招募](https://ethanhuangebor.github.io/awesome-buaa/#recruit) · [在 GitHub 阅读清单](RECRUIT.md) · [参与、发布、更正或撤下招募](https://github.com/EthanHuangEbor/awesome-buaa/issues/new?template=recruitment.yml)

想直接贡献时，请先读原项目的最新说明，确认接收方式、材料许可和适用学期。想找同伴时，可先查看本站已有的 [Issues](https://github.com/EthanHuangEbor/awesome-buaa/issues)，再公开留言说明想做的部分、时间范围和进展。本站的参与意向不会自动发给原作者，也不授予仓库权限。

招募栏从已收录项目中选取需要反复核对或逐年积累的工作。无需额外增加榜单分类。编辑 [data/recruitment.tsv](data/recruitment.tsv) 时，每个仓库保留一行。

- `repo` 使用项目清单中的原始全名。`track` 取 `update`（持续更新现状）或 `archive`（持续归档历届资料）。
- `status` 填「招募」「贡献」「建议」或「历史」。原项目明确邀请加入维护时才填「招募」。只接受反馈或投稿的填「贡献」。编辑提出的任务填「建议」。年代较早、是否还接收参与者待确认的招募填「历史」。
- `title`、`period`、`task` 分别写中文标题、建议复查周期和一件可以独立完成的小事。不要替原作者承诺名额、答复时间或接收结果。
- `reviewed` 记录人工核对原文的北京时间日期。打开对应的 Markdown 源文件，复制固定版本的行链接，把 `/blob/` 后的部分写入 `source`，格式为 `40位提交哈希/README.md?plain=1#L5-L12`。当前支持仓库根目录下的 Markdown 文件。

建议每学期开学前复查一次。招募结束、来源变化或作者要求下架时，修改或移除对应行。每周刷新会跟随仓库改名，跳过已归档或不可访问的仓库，保留上次人工核对日期。

## 编辑榜单维护数据

- [data/community.tsv](data/community.tsv) 每个仓库每个分区一行，同一老项目只能有一个去向。依次填写原仓库名、分区、状态、标题、事实说明、参与任务、依据、人工核对日期。分区使用 `museum`、`repair` 或 `classify`。状态取值见 [scripts/community.py](scripts/community.py) 中的 `STATES`。
- 依据使用原仓库固定版本链接中 `/blob/` 后的部分（含文件名与行范围），或填写 `issues/335`、`pull/123` 一类相对路径。日期写为 `YYYY-MM-DD`。确认复活后，在原讨论留下修复记录和验证环境，移除对应的待复活条目。无法公开访问的项目在下次成功刷新后暂时隐藏。
- [data/tags.tsv](data/tags.tsv) 在主分类之外提供交叉筛选。每行依次为仓库名、校区、平台、人群、主题。每个维度可以留空或用顿号分隔多项，优先沿用已有名称。新增标签随构建进入筛选菜单。暂时没有标签的仓库仍保留在总榜。
- 首轮标签主要依据已有中文简介整理，部分项目回查了 README。每周的 Star 刷新不会改变人工标签和核对日期。请勿仅按 Star、最近推送或年限判断项目是否还可用。

## 提交改动

对内容有修改时，编辑 [data/projects.tsv](data/projects.tsv)，每行依次填写 `owner/repo`、分类 ID、中文用途，中间用一个制表符分隔。分类 ID 见 [scripts/catalog.py](scripts/catalog.py)。说明尽量标明适用校区、年级、平台或原型状态，避免 Markdown 链接和表格分隔符。

使用 Python 3.9 以上版本和已登录的 GitHub CLI。没有额外的 Python 依赖。修改清单后运行以下命令，把清单和生成的变更一同提交。

```sh
python3 scripts/build.py --refresh
python3 -m unittest discover -s scripts
python3 scripts/build.py --check
```

只改候选、老项目去向、标签、子项目招募、已有项目的简介或展示样式时，将第一条命令换成 `python3 scripts/build.py` 即可用现有快照离线重建，无需登录。首页、总榜、分类索引、项目维护清单、子项目维护清单和[在线搜索页](https://ethanhuangebor.github.io/awesome-buaa/)都由脚本生成。网页模板在 [scripts/index.template.html](scripts/index.template.html)，生成的 [docs/index.html](docs/index.html) 也能下载后离线使用。

[更新工作流](.github/workflows/ranking.yml)计划每周一北京时间 07:17 刷新已有项目，也可以在 Actions 中手动运行。推送到 `main` 或刷新榜单成功后，工作流会将 `docs/` 发布到 GitHub Pages。拉取请求只运行离线检查。新增项目由维护者核对后加入清单。

[返回首页](README.md) · [Star 总榜](RANKING.md) · [分类索引](CATEGORIES.md)
