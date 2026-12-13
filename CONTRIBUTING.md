# 补充项目和维护榜单

发现漏收的仓库、过时说明、同名替换或失效链接，可以[提交线索](https://github.com/EthanHuangEbor/awesome-buaa/issues/new?template=project.yml)。请给出公开仓库地址、与北航的联系、主要用途，以及能支持这段说明的项目页或 README。不要提交账号、学号、令牌、群邀请码或私人资料。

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

## 维护招募栏

[在线查看招募](https://ethanhuangebor.github.io/awesome-buaa/#recruit) · [在 GitHub 阅读清单](RECRUIT.md) · [参与、发布、更正或撤下招募](https://github.com/EthanHuangEbor/awesome-buaa/issues/new?template=recruitment.yml)

想直接贡献时，请先读原项目的最新说明，确认接收方式、材料许可和适用学期。想找同伴时，可先查看本站已有的 [Issues](https://github.com/EthanHuangEbor/awesome-buaa/issues)，再公开留言说明想做的部分、时间范围和进展。本站的参与意向不会自动发给原作者，也不授予仓库权限。

招募栏从已收录项目中选取需要反复核对或逐年积累的工作。无需额外增加榜单分类。编辑 [data/recruitment.tsv](data/recruitment.tsv) 时，每个仓库保留一行。

- `repo` 使用项目清单中的原始全名。`track` 取 `update`（持续更新现状）或 `archive`（持续归档历届资料）。
- `status` 填「招募」「贡献」「建议」或「历史」。原项目明确邀请加入维护时才填「招募」。只接受反馈或投稿的填「贡献」。编辑提出的任务填「建议」。年代较早、是否还接收参与者待确认的招募填「历史」。
- `title`、`period`、`task` 分别写中文标题、建议复查周期和一件可以独立完成的小事。不要替原作者承诺名额、答复时间或接收结果。
- `reviewed` 记录人工核对原文的北京时间日期。打开对应的 Markdown 源文件，复制固定版本的行链接，把 `/blob/` 后的部分写入 `source`，格式为 `40位提交哈希/README.md?plain=1#L5-L12`。当前支持仓库根目录下的 Markdown 文件。

建议每学期开学前复查一次。招募结束、来源变化或作者要求下架时，修改或移除对应行。每周刷新会跟随仓库改名，跳过已归档或不可访问的仓库，保留上次人工核对日期。

## 提交改动

对内容有修改时，编辑 [data/projects.tsv](data/projects.tsv)，每行依次填写 `owner/repo`、分类 ID、中文用途，中间用一个制表符分隔。分类 ID 见 [scripts/catalog.py](scripts/catalog.py)。说明尽量标明适用校区、年级、平台或原型状态，避免 Markdown 链接和表格分隔符。

使用 Python 3.9 以上版本和已登录的 GitHub CLI。没有额外的 Python 依赖。修改清单后运行以下命令，把清单和生成的变更一同提交。

```sh
python3 scripts/build.py --refresh
python3 -m unittest discover -s scripts
python3 scripts/build.py --check
```

只改招募栏或展示样式时，将第一条命令换成 `python3 scripts/build.py` 即可用现有快照离线重建。首页、总榜、分类索引、招募栏和[在线搜索页](https://ethanhuangebor.github.io/awesome-buaa/)都由脚本生成。网页模板在 [scripts/index.template.html](scripts/index.template.html)，生成的 [docs/index.html](docs/index.html) 也能下载后离线使用。

[更新工作流](.github/workflows/ranking.yml)计划每周一北京时间 07:17 刷新已有项目，也可以在 Actions 中手动运行。推送到 `main` 或刷新榜单成功后，工作流会将 `docs/` 发布到 GitHub Pages。拉取请求只运行离线检查。新增项目由维护者核对后加入清单。

[返回首页](README.md) · [Star 总榜](RANKING.md) · [分类索引](CATEGORIES.md)
