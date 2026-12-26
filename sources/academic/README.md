# 学术简历

简历正文在 [content/cv.md](content/cv.md)，站点配置在 [hugo.yaml](hugo.yaml)。人物、院校与研究成果均为虚构示例。两篇论文分别介绍公交进站声与街巷雨声，文中链接指向本站的项目和方法笔记。

本分区使用 [hugo-website 的固定版本](https://github.com/pmichaillat/hugo-website/tree/70f68c112dd50ef95f7fe46bc92b87a691188afb) 和该版本内附的 PaperMod。上游首页隐藏导航栏，因此这里关闭 Hugo 的默认首页，将简历的 `url` 设为 `/`，用原版单页模板直接生成 `/academic/`。顶栏的“学术简历”链接回到本页，其余四个入口分别通往首页、生活、工作和分享。默认浅色，可在顶栏切换。

## 首次准备

从项目根目录运行下列 PowerShell 命令。将 [Hugo 0.173.1](https://github.com/gohugoio/hugo/releases/tag/v0.173.1) 放在 `.scratch/engine/hugo.exe`。如果已有 `.scratch/theme-academic` 的固定版本源码，可跳过下载。新环境只需从该版本取出 `assets`、`layouts`、`themes/PaperMod` 和 `LICENSE.md`。

```powershell
$upstream = '.scratch/theme-academic'
$stage = '.scratch/academic-native'
$main = "$stage/themes/hugo-website"
$paper = "$stage/themes/PaperMod"
New-Item -ItemType Directory -Force -Path "$main/static/licenses", $paper | Out-Null
Copy-Item -LiteralPath "$upstream/assets", "$upstream/layouts", "$upstream/LICENSE.md" -Destination $main -Recurse -Force
foreach ($entry in 'assets','layouts','i18n','go.mod','theme.toml','LICENSE') {
    Copy-Item -LiteralPath "$upstream/themes/PaperMod/$entry" -Destination $paper -Recurse -Force
}
Copy-Item -LiteralPath "$upstream/LICENSE.md" -Destination "$main/static/licenses/hugo-website.txt" -Force
Copy-Item -LiteralPath "$upstream/themes/PaperMod/LICENSE" -Destination "$main/static/licenses/PaperMod.txt" -Force
```

原版布局和资源保留在临时目录。两个模板的 MIT 许可随站点一并输出到 `docs/academic/licenses/`。本站 [static](static/) 中的四个图标是同一上游版本附带的蓝灰色方块，使用独立的 `/academic/` 路径。

## 重新构建

```powershell
$env:GOMAXPROCS = '2'
$cache = Join-Path (Resolve-Path .scratch/academic-native) 'cache'
& .\.scratch\engine\hugo.exe --source sources/academic --cacheDir $cache --noBuildLock --printPathWarnings --minify --panicOnWarning
```

正式产物写入 `docs/academic/`。顶栏和图标使用 `baseURL` 生成绝对地址。以下命令另存一份本地预览，预览整站时将 `$preview` 设为本地服务根目录下的 `academic` 目录，并按实际端口调整地址。

```powershell
$preview = Join-Path (Resolve-Path .scratch/academic-native) 'preview/academic'
& .\.scratch\engine\hugo.exe --source sources/academic --cacheDir $cache --noBuildLock --printPathWarnings --minify --panicOnWarning --baseURL http://127.0.0.1:8080/academic/ --destination $preview
```
