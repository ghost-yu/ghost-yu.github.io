# Call me Sam 首页

使用 Victoria Drake 的[示例站](https://victoria.dev/hugo-theme-sam/)和[固定版本](https://github.com/victoriadrake/hugo-theme-sam/tree/a4704294d686cd2da39778abdaa7ea8fee3056d6)。[本地配置](config.toml)以[原版配置](https://github.com/victoriadrake/hugo-theme-sam/blob/a4704294d686cd2da39778abdaa7ea8fee3056d6/exampleSite/config.toml)为基础，调整了网址、语言、标题和预览信息、静态资源路径、输出种类与四个菜单项。首页没有自定义模板、样式或脚本。右下角播放按钮沿用原版英文。浏览器启用减少动态效果时，初始显示海浪封面。

## 复现

从项目根目录开始。使用 [Hugo Extended 0.165.0](https://github.com/gohugoio/hugo/releases/tag/v0.165.0)、[Dart Sass 1.108.2](https://github.com/sass/dart-sass/releases/tag/1.108.2) 和 Node.js 24。Windows 示例将 Hugo 放在 `.scratch/engine-0.165.0/hugo.exe`，将 Windows x64 版 Dart Sass 解压到 `.scratch/sam-sass/`，保留其 `dart-sass` 目录。

首次准备上游依赖时执行以下 PowerShell 命令。

```powershell
git -c core.autocrlf=false clone --no-checkout https://github.com/victoriadrake/hugo-theme-sam.git .scratch/orig-sam
git -C .scratch/orig-sam -c core.autocrlf=false checkout --detach a4704294d686cd2da39778abdaa7ea8fee3056d6
npm.cmd ci --prefix .scratch/orig-sam --ignore-scripts --no-audit --no-fund
```

先在独立目录生成，再仅复制入口使用的文件。完整主题还提供一张旧的英文介绍图和一份旧的样式文件，当前页面没有引用它们。

```powershell
$stage = (Resolve-Path .scratch).Path
$env:GOMAXPROCS = '2'
$env:Path = "$stage/sam-sass/dart-sass;$stage/orig-sam/node_modules/.bin;$env:Path"
$preview = Join-Path $stage 'sam-chinese'
& "$stage/engine-0.165.0/hugo.exe" --source sources/home --themesDir $stage --theme orig-sam --destination $preview --noBuildLock --minify --panicOnWarning
if ($LASTEXITCODE) { throw '首页构建失败' }
foreach ($folder in 'css','js','licenses') {
    New-Item -ItemType Directory -Force -Path "docs/$folder" | Out-Null
}
foreach ($file in 'index.html','sample_video.mp4','background.png','sam.ico','.nojekyll') {
    Copy-Item -LiteralPath "$preview/$file" -Destination "docs/$file" -Force
}
Copy-Item -Path "$preview/css/main.min.*.css" -Destination docs/css/ -Force
Copy-Item -Path "$preview/js/video.min.*.js" -Destination docs/js/ -Force
Copy-Item -Path "$preview/licenses/*.txt" -Destination docs/licenses/ -Force
```

## 资源核对

首次发布前，以下资源与作者演示网站取得的文件逐一比对。表中使用 SHA-256。

| 文件 | 校验值 |
| --- | --- |
| 样式表 | `ee01a55f8891033363918cde7c78bb0a2b7798114ec57c573587271b258b4d9e` |
| 视频播放脚本 | `7d7e0467a4b1509811314960750620214e4b9543b82ff7932a62dcc451ef8326` |
| 海浪封面 | `a66baf8fa4b9d3dbc928a9bc07eb69613ae8d121fc7f5d6a5bf3b14368493569` |
| 海浪视频 | `fd1e0251a909ed208a2e4dc1fbe6ae292a77c4f946a68a048cd4db11ae8bc490` |

原版 4K 无声视频长约 15 秒，文件大小 48,292,630 字节。素材及许可见[主说明](../../README.md)。
