# 海边手记

作品列表和详情基于 [umutxyp/Personal-Website 的 5f8f26a 版本](https://github.com/umutxyp/Personal-Website/tree/5f8f26a)。保留上游两份 CSS、原版风景 SVG、手绘边框、标题和入场效果。导航、中文文案、作品数据和子目录路径已适配本站。列表使用上游的海边场景，详情循环使用其余四个场景。

## 内容与构建

在后台编辑工作区。全站构建时，[render_work.py](../../tools/render_work.py) 校验内容，将 Markdown 转为经过过滤的 HTML，并为两套主题生成同一份内容。请勿手改或提交构建中间文件 `work-data.json`。页面不执行 MDX。

已有 `work-data.json` 时，可在本目录单独验证静态导出。

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run build
```

全站构建会把 `out/` 下的 `sea`、`projects`、`scenes`、`credits` 和 `_next` 复制到 `/work/`。项目图片从全站的 `/uploads/` 加载。浏览器在访问 `/work/sea/` 时记住该视图。打开工作方法或单个项目时会保留原先的选择。

## 署名

- 上游源代码和画面沿用 [MIT 许可证](LICENSE)，[剪影作者名单](public/credits/silhouettes.txt) 来自上游。
- [Gochi Hand](public/credits/gochi-hand.txt) 和 [Shantell Sans](public/credits/shantell-sans.txt) 由 Fontsource 本地打包，采用 SIL Open Font License。
