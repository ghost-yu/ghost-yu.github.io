# 阿澄的散步日记

生活分区部署在 [`/life/`](https://ghost-yu.github.io/life/)。人物、故事及日记日期均为虚构示例。三篇日记各自存放在 `content/post/` 的独立目录中，每个目录有一份 Markdown 和一张实拍照片。编辑时保留照片署名与许可链接，重新构建即可更新 `docs/life/`。

## 构建

本次使用 [Hugo 0.173.1](https://github.com/gohugoio/hugo/releases/tag/v0.173.1)、[Dart Sass 2.3.0](https://github.com/sass/dart-sass/releases/tag/2.3.0) 和 [Hugo Theme Stack 4.0.4](https://github.com/CaiJimmy/hugo-theme-stack/releases/tag/v4.0.4)。使用上游原版主题，保留 Jimmy Cai 的页脚署名和链接。主题以 [GPL-3.0-only](https://github.com/CaiJimmy/hugo-theme-stack/blob/v4.0.4/LICENSE) 发布。

从项目根目录运行以下 PowerShell 命令。首次构建前将 Hugo 可执行文件放在 `.scratch/engine/hugo.exe`。把 [主题源码压缩包](https://codeload.github.com/CaiJimmy/hugo-theme-stack/zip/refs/tags/v4.0.4) 解压到 `.scratch/life-native/themes/`，保留 `hugo-theme-stack-4.0.4` 目录名。把 [Dart Sass Windows x64 压缩包](https://github.com/sass/dart-sass/releases/download/2.3.0/dart-sass-2.3.0-windows-x64.zip) 解压到 `.scratch/life-native/`，保留 `dart-sass` 目录名。构建工具、主题源码及缓存都留在 `.scratch/`。

```powershell
$env:GOMAXPROCS = '2'
$env:Path = "$(Resolve-Path .scratch/life-native/dart-sass);$env:Path"
$cache = Join-Path (Resolve-Path .scratch/life-native) 'cache'
& .\.scratch\engine\hugo.exe --source sources/life --cacheDir $cache --noBuildLock --printPathWarnings --minify
```

主题使用 `.Params.description` 读取摘要，Hugo 0.173.1 会提示该写法将来停用。本版本仍能生成文章摘要。升级 Hugo 时需要重新核对三篇摘要。

## 照片与外部资源

三张照片于 2019 年在 Unsplash 发表，按 [Unsplash License](https://unsplash.com/license) 使用。原图由本地提供，适应不同屏幕的图片由 Hugo 自动生成。

| 日记 | 摄影师与出处 | 原始文件 |
| --- | --- | --- |
| 站台上的两声“哎” | [Tom Grünbauer](https://unsplash.com/photos/well-lit-street-lamp-during-night-time-8_9Rix4OvrM) | [train.jpg](https://images.unsplash.com/photo-1567492857242-74b9f843a0c2) |
| 请把灯再开一下 | [Pedro Forester Da Silva](https://unsplash.com/photos/a-window-with-a-light-shining-in-it-wbqGYlFqZvo) | [window.jpg](https://images.unsplash.com/photo-1548104080-dfce8e0ad7da) |
| 风扇摇到左边的时候 | [MChe Lee](https://unsplash.com/photos/pink-paper-lanterns-LrCfWqUssYU) | [lanterns.jpg](https://images.unsplash.com/photo-1547984784-6262ad08d854) |

主题从 Google Fonts 请求 Lato 字体。正文目前只用文字，封面图不会触发主题的 PhotoSwipe 灯箱。若以后在正文中添加图片，主题会通过 jsDelivr 加载 PhotoSwipe。深浅色偏好由主题在浏览器本地保存。本站没有启用评论或统计服务。
