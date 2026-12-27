# 阿澄的个人主页

[海浪首页](https://ghost-yu.github.io/) · [学术简历](https://ghost-yu.github.io/academic/) · [生活桌面](https://ghost-yu.github.io/life/) · [散步日记](https://ghost-yu.github.io/life/journal/) · [工作](https://ghost-yu.github.io/work/) · [分享](https://ghost-yu.github.io/share/)

阿澄、院校、项目、论文和故事都是虚构示例。站内影像来自第三方作者。天气使用本地示例数据，时钟显示访客设备上的时间。

## 在浏览器里更新

登录 [Pages CMS](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main)，在 `main` 分支编辑。保存会向这个**公开仓库**提交修改。[GitHub Actions](https://github.com/ghost-yu/ghost-yu.github.io/actions/workflows/pages.yml) 生成全站，通过站内链接和资源检查后发布到 GitHub Pages。构建出错时，线上保留上一次成功发布的站点。

| 想做的事 | 从哪里开始 |
| --- | --- |
| 写日记 | [散步日记](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/collection/journal) → 新建。填标题、时间和网址短名，例如 `rainy-day`。首张照片自动插在第一段之后，正文可继续插图。发表后保留短名。 |
| 选三张便笺 | [生活 · 桌面便笺](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/file/life) 可以选日记，也可以换日记本站名。「最近一篇」按时间更新。 |
| 写长文章 | 在 [分享 · 文章](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/collection/share-posts) 新建。两个或更多二级标题自动组成目录。按发布时间排序，同时更新上一篇、下一篇、搜索和 [Atom 订阅](https://ghost-yu.github.io/share/feed.xml)。 |
| 换分享页横幅或自我介绍 | [分享 · 关于和署名](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/file/share-settings)。横幅留空时沿用 Puma 原图。 |
| 改首页 | [首页与快捷入口](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/file/home) 可更换头像、英文签名、介绍、短句与第六个入口。手机点底部菜单打开六个入口。 |
| 改公开昵称、学术介绍或头像 | [学术简历](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/file/academic)。全站共用公开昵称，首页和分享的介绍中可用 `{{name}}` 引用。 |
| 发布或修改项目 | 在[工作 · 项目列表](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/collection/work-projects)新建、搜索或编辑项目。填好年月、封面和正文，保存后磁带和海边手记一起更新。 |
| 修改工作介绍 | 在[工作 · 房间和海边](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/file/work)更换工作页标题、介绍和工作方法。 |

第一次进入[工作](https://ghost-yu.github.io/work/)会看到[磁带房间](https://ghost-yu.github.io/work/?view=room)。拨墙上的开关可以去[海边手记](https://ghost-yu.github.io/work/sea/)，顶部的「磁带房间」能切回来。手机导航简写为「海边」和「磁带」。浏览器会记住选择。播放磁带后点电视的「全文」就能读完整手记，在手记里切回房间会打开同一盒磁带。

工作区至少保留一件作品。发表后保留网址短名，例如 `night-bus`。「进行中」和「已完成」都会公开。磁带贴纸最多写六个字，最新十二件放在地毯上，其余收进磁带盒。手记正文支持 Markdown 表格，图片请从媒体库选取。

媒体库文件存放于 [uploads](uploads/)。上传图片时即可产生公开提交。请用可以公开的内容，留意图片定位等元数据。删除文件后，之前的版本仍可能保存在 Git 历史中。

日记本至少保留一篇。正文支持普通 Markdown 段落、标题、列表、强调、图片和链接。代码块、内嵌 HTML 和模板语法不适用于日记本。给站内页面加链接时从 `/` 写起，例如 `/work/projects/night-bus/`。把长文加入首页时，先发布文章，再从文章页复制站内路径填入第六个入口。

## 模板与源码

| 页面 | 原作与本站调整 |
| --- | --- |
| 首页 | [imsyy Home 4.1.4](https://github.com/imsyy/home/tree/869cf47e9a41eac0839828f39cbc0a535d5c3a5b) 的组件与玻璃效果，保留 [Call me Sam](https://github.com/victoriadrake/hugo-theme-sam/tree/a4704294d686cd2da39778abdaa7ea8fee3056d6) 示例的海浪视频和封面。[Vue 源码](sources/gateway/) |
| 学术 | [al-folio](https://github.com/alshedivat/al-folio/tree/97634414bc9aa7bbbc540c3c8309fad5e7e867b4) 的 About、CV、论文、动态和博客。[学术源文件](sources/academic/) |
| 生活 | [Simone’s Computer](https://github.com/syxanash/syxanash.github.io/tree/9b9b0e2dfd292804276aa7e48a3d287c77feaf5a) 的桌面和可拖动窗口。[React 源码](sources/desktop/) |
| 日记 | [Digital Garden 1.87.0](https://github.com/oleeskild/digitalgarden/tree/1ba90fbc4c0d94a971b8308b73115c9e8345e36c) 与 [iB Writer 1.0.9](https://github.com/whereiswhere/iB-Writer/tree/8bfb43765e067e02b949dd70976dd467ca45e5f8)。根据 [Feifun 的阅读版式](https://www.feifun.cn/2017/s1-e03-the-great-ocean-road-in-a-rv/) 另写[复古样式](docs/life/journal/theme.css)和[窗口交互](docs/life/journal/reading.js)。[生成器](sources/journal/)保留上游 Windows 路径修复，调整了中文搜索输入和文字高亮。 |
| 工作 · 磁带房间 | [Erol Çelik 的 bmo-portfolio](https://github.com/erol-celik/bmo-portfolio/tree/87db1b52891fcc26197c226331d53af14a875e2d) 的房间、磁带、电视、抽屉和公告板。墙上开关用来切换视图，适配了中文标签和手机触控。[Astro 源码](sources/work-room/) |
| 工作 · 海边手记 | [Umut Bayraktar 的 Personal-Website](https://github.com/umutxyp/Personal-Website/tree/5f8f26a781f9ec063d21fbad501a530f64da1472) 的作品布局、风景和明暗模式。两套主题都沿用上游 CSS，共用[项目内容](content/work/)。[Next.js 源码](sources/work-sea/) |
| 分享 | [狡猫三窝](https://slykiten.com/about/) 使用的 [Puma 6.1.0](https://github.com/bigfa/Puma/tree/23383f0708a9306919396d1144a1771ceea78fbd)。通过 WordPress 渲染主题，再导出静态模板。保留原版 CSS 和主题脚本，静态搜索取代服务端查询，未开放留言和投票。窄屏跟随系统明暗偏好。[原主题压缩包](sources/puma/Puma-6.1.0.zip) · [适配代码](tools/render_share.py) |

## 构建与维护

内容在 [content](content/)，后台配置在 [.pages.yml](.pages.yml)。[docs](docs/) 是已审阅的静态主题和页面底稿。每次发布都使用 [tools/build_site.py](tools/build_site.py) 在独立目录重建内容。[工作流](.github/workflows/pages.yml) 仅上传生成结果。发布不依赖本地电脑、数据库或长期令牌。

本地使用 Python 3.12 和 Node.js 24.15 或更新的 24.x 版本，在仓库根目录运行。输出目录需为新目录。

```sh
python -m pip install -r tools/requirements.txt
npm ci --prefix sources/journal --ignore-scripts --no-audit --no-fund
npm ci --prefix sources/work-room --ignore-scripts --no-audit --no-fund
npm ci --prefix sources/work-sea --ignore-scripts --no-audit --no-fund
python tools/test_work.py
python tools/build_site.py --output _site
python -m http.server 8765 --bind 127.0.0.1 --directory _site
```

后台可编辑现有的学术资料。学术历史动态、作者署名、[论文库](sources/academic/_bibliography/papers.bib)及[下载版简历](sources/academic/_rendercv/RENDER.md)独立维护。修改这些内容时还需按[学术区说明](sources/academic/README.md)重新生成相应模板。保留的 `sources/home`、`sources/life`、`sources/share` 和 `sources/work` 是早期版本。构建时跳过旧的 `docs/work`，由[工作区生成器](tools/render_work.py)生成两个视图。

## 来源与许可

- 主页视频由 Ruvim M 拍摄，见 [Pexels 原片](https://www.pexels.com/video/bird-s-eye-view-of-ocean-waves-1918465/) 和 [许可](https://www.pexels.com/license/)。圆钟使用 Android DeskClock 图标，数字采用 7-Segment。影像与字体见[素材清单](docs/licenses/media.txt)。
- 生活桌面代码采用 MIT。Simone Marzulli 的图标按 CC BY-NC-SA 4.0 用于非商业个人主页。详见[生活署名](docs/life/licenses/credits.txt)、[日记主题许可](docs/life/journal/licenses/)及[依赖许可](docs/life/journal/vendor/licenses/)。
- [学术署名](docs/academic/licenses/) · [磁带房间许可](sources/work-room/public/licenses/) · [海边手记许可与剪影来源](sources/work-sea/public/credits/) · [Puma 及静态适配声明](docs/share/licenses/NOTICE.txt)。学术页保留原主题的部分在线字体与 jsDelivr 资源。
