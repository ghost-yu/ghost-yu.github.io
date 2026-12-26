# 阿澄的个人主页

[进入主页](https://ghost-yu.github.io/) · [学术简历](https://ghost-yu.github.io/academic/) · [生活](https://ghost-yu.github.io/life/) · [工作](https://ghost-yu.github.io/work/) · [分享](https://ghost-yu.github.io/share/)

这是一个虚构的个人站示例。阿澄研究人们如何靠声音认出一座城市，晚上喜欢坐末班车。学校、履历、研究成果、日记和项目均为示例。摄影和视频来自第三方作者，图片只作配图。

## 页面与来源

| 分区 | 开源主题 | 如何维护 |
| --- | --- | --- |
| [首页](https://ghost-yu.github.io/) | [Call me Sam 4.1.0](https://github.com/victoriadrake/hugo-theme-sam/tree/a4704294d686cd2da39778abdaa7ea8fee3056d6) | [作者演示](https://victoria.dev/hugo-theme-sam/)自带海浪视频和四行文字。链接与标题在 [config.toml](sources/home/config.toml)。 |
| [学术简历](https://ghost-yu.github.io/academic/) | [Hugo Website](https://github.com/pmichaillat/hugo-website/tree/70f68c112dd50ef95f7fe46bc92b87a691188afb) | 沿用 Pascal Michaillat 的单页模板和随附的 PaperMod。简历全文在 [cv.md](sources/academic/content/cv.md)。 |
| [生活](https://ghost-yu.github.io/life/) | [Stack 4.0.4](https://github.com/CaiJimmy/hugo-theme-stack/tree/v4.0.4) | [三篇散步日记](sources/life/content/post/)各自有一张封面，缩略图由 Hugo 构建。 |
| [工作](https://ghost-yu.github.io/work/) | [Toha](https://github.com/hugo-themes/toha/tree/b09b4a1b63eaa42a44c0c82e64930506029779ca) | 用 [数据文件](sources/work/data/zh-cn/sections/projects.yaml)维护项目筛选和摘要，[项目正文](sources/work/content/projects/)分别存放。 |
| [分享](https://ghost-yu.github.io/share/) | [Stellar 2.0.0](https://github.com/xaoxuu/hexo-theme-stellar/tree/2.0.0) | 使用 Hexo 与主题的 minimal 预设，[三篇笔记](sources/share/source/_posts/)按日期排列。 |

## 构建与发布

GitHub Pages 从 `main` 分支的 [docs](docs/) 发布。`docs/.nojekyll` 使站点按静态文件提供服务。首页与各分区分别构建，各自保留上游布局、样式表和脚本。修改内容后仅重建对应目录，首页构建不要清空整站。

[首页构建](sources/home/README.md) · [简历构建](sources/academic/README.md) · [生活构建](sources/life/README.md) · [工作构建](sources/work/README.md) · [分享构建](sources/share/README.md)

首页和生活分区的原版模板会请求 Google Fonts。其余分区在此版本中使用本地页面资源。没有启用访问统计、评论或表单。

## 影像与许可

- 首页采用 Ruvim M 的 [Bird's Eye View of Ocean Waves](https://www.pexels.com/video/bird-s-eye-view-of-ocean-waves-1918465/)，依 [Pexels License](https://www.pexels.com/license/) 使用。视频和静态封面取自[原主题示例](https://github.com/victoriadrake/hugo-theme-sam/tree/a4704294d686cd2da39778abdaa7ea8fee3056d6/exampleSite/static)，[作者于 2020 年加入视频的记录](https://github.com/victoriadrake/hugo-theme-sam/commit/7f0b72d40d4642a8026e721f0f7e26cdccb166c3)注明了原片来源。
- 生活配图由 [Tom Grünbauer](https://unsplash.com/photos/8_9Rix4OvrM)、[Pedro Forester Da Silva](https://unsplash.com/photos/wbqGYlFqZvo)、[MChe Lee](https://unsplash.com/photos/LrCfWqUssYU) 拍摄。工作页头图由 [Marcan Edwards](https://unsplash.com/photos/Kncw0pLGKzY) 拍摄。四张实拍均遵循 [Unsplash License](https://unsplash.com/license)。
- 首页保留 Victoria Drake 的 [Apache 2.0 许可](docs/licenses/call-me-sam.txt)。学术分区的 [Hugo Website 和 PaperMod 许可](docs/academic/licenses/)随页面提供。生活分区使用 [Stack 的 GPL 3.0 许可](docs/licenses/stack.txt) 和 [Tabler 图标许可](docs/licenses/tabler-icons.txt)。这里可获取[对应的完整 Stack 源码](https://codeload.github.com/CaiJimmy/hugo-theme-stack/zip/refs/tags/v4.0.4)、[本站配置和内容](sources/life/)。工作区的[依赖许可](docs/work/licenses/)及分享区的[第三方声明](docs/share/credits.md)各自存放。
