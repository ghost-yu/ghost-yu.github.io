# 工作区

[Toha 现代作品集](https://github.com/hugo-themes/toha/blob/b09b4a1b63eaa42a44c0c82e64930506029779ca/docs/layouts.md)负责项目筛选，详情页使用同一主题的文档布局。工作区的发布基址为 `https://ghost-yu.github.io/work/`。人物、项目、记录与成果均为虚构示例，页头照片另有署名。

## 更新内容

日常编辑只需改这里的源文件，然后执行下方的“重建”。首次在新电脑上使用，请先完成“准备构建环境”。

| 要改的内容 | 对应文件 |
| --- | --- |
| 页头标题、简介、页面摘要 | [author.yaml](data/zh-cn/author.yaml)、[site.yaml](data/zh-cn/site.yaml) |
| 卡片、标签、筛选按钮及项目顺序 | [projects.yaml](data/zh-cn/sections/projects.yaml) |
| 工作方法和项目索引 | [项目手记](content/projects/_index.md) |
| 四个案例的标题、说明、正文和翻页顺序 | [夜班车](content/projects/night-bus.md)、[街角](content/projects/street-corner.md)、[旧站](content/projects/old-station.md)、[河岸](content/projects/river-steps.md) |
| 跨区菜单、中文界面文字 | [navbar.yaml](data/zh-cn/config/navbar.yaml)、[zh-cn.toml](i18n/zh-cn.toml) |
| 发布基址、背景图、主题和资源挂载 | [hugo.yaml](hugo.yaml) |

保留 Markdown 文件名可沿用原网址。比如 `night-bus.md` 对应卡片的 `url: /projects/night-bus/`，Toha 会自动加上 `/work/`。修改项目时同步更新卡片和详情的名称、角色与日期。筛选按钮的 `filter` 要与项目的 `tags` 一致，`all` 表示全部。卡片按 YAML 顺序排列，详情页按 `weight` 从小到大排列。增删项目时还要更新[项目手记](content/projects/_index.md)中的链接。

## 重建

以下命令均从仓库根目录在 Windows PowerShell 中执行。构建会清理并重新生成 `docs/work/`，请保留命令中的目标目录。源文件和构建工具分别在 `sources/work/` 和 `.scratch/work-native/`，只需保存源文件及发布产物。

```powershell
$env:GOMAXPROCS = '2'
$env:RAYON_NUM_THREADS = '2'
Push-Location -LiteralPath '.scratch/work-native' -ErrorAction Stop
try {
    $env:HUGO_CACHEDIR = Join-Path (Get-Location) 'cache'
    ../engine/hugo.exe --config ../../sources/work/hugo.yaml --destination ../../docs/work --minify --cleanDestinationDir
    if ($LASTEXITCODE -ne 0) { throw 'Hugo 构建失败' }
} finally {
    Pop-Location
}
```

可从仓库根目录运行 `python -m http.server 8080 --bind 127.0.0.1 --directory docs`，打开[工作区](http://127.0.0.1:8080/work/)。本版四个筛选条件“全部、录音、摄影、口述史”分别显示 4、3、2、1 个项目。点击项目可打开详情，正文末尾有返回项目选集的链接。桌面导航和手机菜单都可返回首页。

## 准备构建环境

本版在 Windows x64 上使用以下工具。

- [Node.js 24.12.0](https://nodejs.org/dist/v24.12.0/) 和 [npm 11.11.1](https://github.com/npm/cli/releases/tag/v11.11.1)，对应的许可见 [Node.js](https://github.com/nodejs/node/blob/v24.12.0/LICENSE) 和 [npm](https://github.com/npm/cli/blob/v11.11.1/LICENSE)。
- [Hugo Extended 0.173.1](https://github.com/gohugoio/hugo/releases/tag/v0.173.1)，采用 [Apache-2.0](https://github.com/gohugoio/hugo/blob/v0.173.1/LICENSE) 许可。将 [Windows x64 压缩包](https://github.com/gohugoio/hugo/releases/download/v0.173.1/hugo_extended_0.173.1_windows-amd64.zip) 中的 `hugo.exe` 放到仓库的 `.scratch/engine/hugo.exe`，可与其他分区共用。压缩包的 [SHA-256](https://github.com/gohugoio/hugo/releases/download/v0.173.1/hugo_0.173.1_checksums.txt) 为 `27186436f9db67605bb156ff4de040152adc33baf2e524ba444e3f2933019121`。

以下命令用于在空的 `.scratch/work-native/` 目录中安装主题及依赖。现有环境可跳过。

```powershell
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Path '.scratch/work-native/themes/toha' -Force | Out-Null
Push-Location -LiteralPath '.scratch/work-native'
try {
    $rev = 'b09b4a1b63eaa42a44c0c82e64930506029779ca'
    Invoke-WebRequest -Uri "https://codeload.github.com/hugo-themes/toha/zip/$rev" -OutFile 'toha-pinned.zip'
    if ((Get-FileHash -LiteralPath 'toha-pinned.zip').Hash -ne '178DB4F7DD0E417A1AFF09AF1582C086778B2F8D8531E9C0E7B8D6B3A1396840') {
        throw 'Toha 压缩包与本版校验值不符'
    }
    tar.exe -xf toha-pinned.zip --strip-components=1 -C themes/toha
    if ($LASTEXITCODE -ne 0) { throw '解压 Toha 失败' }
    Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/alpinejs/alpine/v3.17.6/LICENSE.md' -OutFile 'alpine-license.md'
    if ((Get-FileHash -LiteralPath 'alpine-license.md').Hash -ne '08B7502DA6E7AA1D0BBDC97D220FBF669B9366C61BD0F072238283C89BC4773A') {
        throw 'Alpine.js 许可文件与本版校验值不符'
    }
    $env:npm_config_cache = Join-Path (Get-Location) 'npm-cache'
    npm.cmd install --prefix . --registry=https://registry.npmjs.org --ignore-scripts --no-fund --no-audit --no-save --package-lock=false '@tailwindcss/cli@4.3.5' 'tailwindcss@4.3.5' 'alpinejs@3.17.6' '@vue/reactivity@3.5.48' '@vue/shared@3.5.48'
    if ($LASTEXITCODE -ne 0) { throw '安装工作区依赖失败' }
} finally {
    Pop-Location
}
```

`--prefix .` 让 npm 把依赖安装到当前工作区。若依赖落在上级目录，Hugo 会拒绝从项目外导入脚本。准备完毕后，执行上面的“重建”。

## 来源与许可

| 用途 | 来源 | 许可 |
| --- | --- | --- |
| 主题及原生交互 | [Toha b09b4a1](https://github.com/hugo-themes/toha/tree/b09b4a1b63eaa42a44c0c82e64930506029779ca) | [MIT](https://github.com/hugo-themes/toha/blob/b09b4a1b63eaa42a44c0c82e64930506029779ca/LICENSE) |
| 主题自带图标 | [Lucide 0.562.0](https://github.com/lucide-icons/lucide/tree/0.562.0) | [ISC，含 Feather 的 MIT 声明](https://github.com/hugo-themes/toha/blob/b09b4a1b63eaa42a44c0c82e64930506029779ca/LICENSES/lucide.txt) |
| 样式构建 | [Tailwind CSS 4.3.5](https://www.npmjs.com/package/tailwindcss/v/4.3.5)、[CLI 4.3.5](https://www.npmjs.com/package/@tailwindcss/cli/v/4.3.5) | [MIT](https://github.com/tailwindlabs/tailwindcss/blob/v4.3.5/LICENSE) |
| 菜单及深浅色模式 | [Alpine.js 3.17.6](https://www.npmjs.com/package/alpinejs/v/3.17.6) | [MIT](https://github.com/alpinejs/alpine/blob/v3.17.6/LICENSE.md) |
| Alpine.js 的依赖 | [@vue/reactivity 3.5.48](https://www.npmjs.com/package/@vue/reactivity/v/3.5.48)、[@vue/shared 3.5.48](https://www.npmjs.com/package/@vue/shared/v/3.5.48) | [MIT](https://github.com/vuejs/core/blob/v3.5.48/LICENSE) |

Hugo 会把上表五组许可复制到 `docs/work/licenses/`。发布时请一并保留。

[雨夜街景](assets/images/rainy-night.jpg)由 Marcan Edwards 拍摄，2019 年 8 月 15 日[发布于 Unsplash](https://unsplash.com/photos/a-view-of-a-city-street-at-night-through-a-rain-covered-windshield-Kncw0pLGKzY)，采用 [Unsplash License](https://unsplash.com/license)。仓库含[本版使用的 2000 像素宽 JPEG](https://images.unsplash.com/photo-1565895583607-c20dc6c3006d?fm=jpg&w=2000&q=85)，SHA-256 为 `38F0074D1C1299FC428E4B4DD20FD3189C08C7A0287730C8D6C38D5892F6F29B`。重建时直接使用本地文件。替换照片后，请更新来源与许可说明。

### 构建时的间接依赖

以下是本次 Windows x64 安装中其余 26 个包的版本和许可，按本地 `package.json` 记录。上面的 npm 命令会处理这些依赖。

| 许可 | 包及版本 |
| --- | --- |
| MIT | [@jridgewell/gen-mapping 0.3.13](https://www.npmjs.com/package/@jridgewell/gen-mapping/v/0.3.13)、[@jridgewell/remapping 2.3.5](https://www.npmjs.com/package/@jridgewell/remapping/v/2.3.5)、[@jridgewell/resolve-uri 3.1.3](https://www.npmjs.com/package/@jridgewell/resolve-uri/v/3.1.3)、[@jridgewell/sourcemap-codec 1.6.0](https://www.npmjs.com/package/@jridgewell/sourcemap-codec/v/1.6.0)、[@jridgewell/trace-mapping 0.3.31](https://www.npmjs.com/package/@jridgewell/trace-mapping/v/0.3.31) |
| MIT | [@parcel/watcher 2.6.0](https://www.npmjs.com/package/@parcel/watcher/v/2.6.0)、[@parcel/watcher-win32-x64 2.6.0](https://www.npmjs.com/package/@parcel/watcher-win32-x64/v/2.6.0) |
| MIT | [@tailwindcss/node 4.3.5](https://www.npmjs.com/package/@tailwindcss/node/v/4.3.5)、[@tailwindcss/oxide 4.3.5](https://www.npmjs.com/package/@tailwindcss/oxide/v/4.3.5)、[@tailwindcss/oxide-wasm32-wasi 4.3.5](https://www.npmjs.com/package/@tailwindcss/oxide-wasm32-wasi/v/4.3.5)、[@tailwindcss/oxide-win32-x64-msvc 4.3.5](https://www.npmjs.com/package/@tailwindcss/oxide-win32-x64-msvc/v/4.3.5) |
| Apache-2.0 | [detect-libc 2.1.2](https://www.npmjs.com/package/detect-libc/v/2.1.2) |
| MIT | [enhanced-resolve 5.27.3](https://www.npmjs.com/package/enhanced-resolve/v/5.27.3)、[is-extglob 2.1.1](https://www.npmjs.com/package/is-extglob/v/2.1.1)、[is-glob 4.0.3](https://www.npmjs.com/package/is-glob/v/4.0.3)、[jiti 2.7.0](https://www.npmjs.com/package/jiti/v/2.7.0)、[magic-string 1.5.3](https://www.npmjs.com/package/magic-string/v/1.5.3)、[mri 1.2.0](https://www.npmjs.com/package/mri/v/1.2.0)、[node-addon-api 7.1.1](https://www.npmjs.com/package/node-addon-api/v/7.1.1)、[picomatch 4.0.7](https://www.npmjs.com/package/picomatch/v/4.0.7)、[tapable 2.3.6](https://www.npmjs.com/package/tapable/v/2.3.6) |
| BlueOak-1.0.0 | [graceful-fs 4.2.12](https://www.npmjs.com/package/graceful-fs/v/4.2.12) |
| MPL-2.0 | [lightningcss 1.33.0](https://www.npmjs.com/package/lightningcss/v/1.33.0)、[lightningcss-win32-x64-msvc 1.33.0](https://www.npmjs.com/package/lightningcss-win32-x64-msvc/v/1.33.0) |
| ISC | [picocolors 1.1.1](https://www.npmjs.com/package/picocolors/v/1.1.1) |
| BSD-3-Clause | [source-map-js 1.3.0](https://www.npmjs.com/package/source-map-js/v/1.3.0) |

## 本版复核

使用上述提交及依赖，在独立目录和空 Hugo 缓存中重建，18 个产物逐字节一致，其中包括 6 个 HTML 页面。已核对 151 处链接、页内锚点及 6 个本地资源。安装命令固定了直接列出的版本，未保存全部间接依赖的锁文件。Hugo 0.173.1 会提示上游 `opengraph.html` 的三个字段已弃用，本版仍可正常构建。
