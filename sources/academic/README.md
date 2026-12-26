# 阿澄的学术主页

[简介](https://ghost-yu.github.io/academic/) · [论文](https://ghost-yu.github.io/academic/publications/) · [CV](https://ghost-yu.github.io/academic/cv/) · [一页简历](https://ghost-yu.github.io/academic/assets/pdf/acheng-cv.pdf)

人物、院校和研究成果均为虚构示例。右图是 [Tom Grünbauer 的站台摄影](https://unsplash.com/photos/8_9Rix4OvrM)，与生活分区使用同一张照片。

## 内容

| 位置 | 编辑方式 |
| --- | --- |
| [简介](./_pages/about.md) | 姓名来自 [站点配置](./_config.yml) 的 `first_name`。简介保留 About 模板的右图、动态、最新文章和精选论文。 |
| [动态](./_news/) | 按日期倒序排列。原版 `inline: true` 在表格里展示带链接的短文。 |
| [听记](./_posts/) | 仅存标题、摘要、日期和原文链接。Jekyll 将 `/../share/` 按学术分区的路径解析为 `/share/`，文章仍由分享分区管理。 |
| [论文](./_bibliography/papers.bib) | `selected` 控制首页展示。Abs 展开摘要，Bib 展开引用。论文页的链接片段是原版搜索框的关键词。 |
| [网页简历](./_data/cv.yml) | 采用 al_folio_cv 的 RenderCV 数据格式。原生分节使用 Education、Publications 和 Skills。 |
| [下载版简历](./_rendercv/RENDER.md) | 采用 RenderCV Classic。同步更新 PDF 专用数据和 [PDF 文件](./assets/pdf/acheng-cv.pdf)。 |
| [站内菜单](./_pages/dropdown.md) | 链接到本站首页、生活、工作和分享。 |

## 主题与版本

[上游源码](https://github.com/alshedivat/al-folio/tree/97634414bc9aa7bbbc540c3c8309fad5e7e867b4)的 Gemfile 和锁文件固定 Jekyll 4.4.1、al_folio_core 1.0.15、al_folio_cv 1.0.2 与 al_search 1.0.3。保留作者的页面布局、明暗模式、搜索和目录。原版移动端隐藏 CV 侧栏。默认没有启用统计、评论、订阅、第三方文章抓取或示例社交账号。

网页所用的 5 份本地 CSS 和 46 份本地 JavaScript 均可在[作者的固定发布版本](https://github.com/alshedivat/al-folio/tree/987540f5a0fba5207f01f59e85dff02a856a3743/assets)找到。CSS 采用作者已经运行 PurgeCSS 的发布文件。[_official-files.json](./_official-files.json) 记录这些文件的 SHA-256。原版模板自带的页内样式和脚本由 Jekyll 生成。许可与来源收录在 [licenses](./licenses/)。

## 重新构建

从仓库根目录运行以下 PowerShell 命令，需有可运行 Linux 容器的 Docker。它使用[上游指定的镜像](https://github.com/alshedivat/al-folio/blob/97634414bc9aa7bbbc540c3c8309fad5e7e867b4/docker-compose.yml)，把页面和响应式图片输出到独立的临时目录。

```powershell
$ErrorActionPreference = 'Stop'
$src = (Resolve-Path -LiteralPath 'sources/academic').Path
$out = (New-Item -ItemType Directory -Path (Join-Path '.scratch' ('al-folio-' + [guid]::NewGuid().ToString('N'))) -Force).FullName
$image = 'amirpourmand/al-folio@sha256:5c4851775ffdc210902082d45d7f3b5b65a8464bd86dec5f42b4f9d6c47524e0'
docker run --rm --network none --mount "type=bind,source=$src,target=/input,readonly" --mount "type=bind,source=$out,target=/release" -e JEKYLL_ENV=production -e BUNDLE_FROZEN=true -e EXECJS_RUNTIME=Node $image sh -ec 'cp -a /input/. /srv/jekyll/; bundle check; bundle exec jekyll build --trace; cp -r _site/. /release/'
if ($LASTEXITCODE -ne 0) { throw 'Jekyll build failed' }
```

仅更新内容时，沿用仓库中已核验的原版 CSS 和 JavaScript。以下命令先检查这些文件，再把 HTML、配图、PDF、站点地图和许可复制到学术分区。它不会移除旧文件。若删改了文章路径，请检查旧路径，避免继续发布已经撤下的内容。

```powershell
$dest = (Resolve-Path -LiteralPath 'docs/academic').Path
$manifest = Get-Content -LiteralPath "$src/_official-files.json" -Raw | ConvertFrom-Json
foreach ($entry in $manifest.PSObject.Properties) {
    $file = Join-Path $dest $entry.Name
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $entry.Value) {
        throw "Asset differs from the official release: $file"
    }
}
foreach ($file in Get-ChildItem -LiteralPath $out -Recurse -File) {
    $rel = $file.FullName.Substring($out.Length + 1).Replace('\','/')
    if ($rel -match '(^licenses/|^assets/(img|pdf)/|\.html$|^sitemap\.xml$|^robots\.txt$)') {
        $target = Join-Path $dest $rel
        New-Item -ItemType Directory -Path (Split-Path $target -Parent) -Force | Out-Null
        Copy-Item -LiteralPath $file.FullName -Destination $target -Force
    }
}
git status --short -- docs/academic sources/academic
```

如需恢复原版静态文件，从[固定发布包](https://codeload.github.com/alshedivat/al-folio/zip/987540f5a0fba5207f01f59e85dff02a856a3743)中按清单的相对路径复制，核对摘要后再发布。更换主题版本或启用新插件时，需重新核对资源与许可。
