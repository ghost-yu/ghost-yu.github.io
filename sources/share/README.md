# 分享

三篇虚构笔记位于 `source/_posts/`。站点使用 [Hexo](https://hexo.io/) 和 [Stellar 的官方 npm 包](https://github.com/xaoxuu/hexo-theme-stellar)，配置见 `_config.yml` 与 `_config.stellar.yml`。外观使用上游 minimal 浅色预设，文章的结构化数据沿用首页海浪封面。

在本目录使用 Node.js 24.12.0 和 npm 11.11.1 构建。首次安装或锁文件变化后执行第一条命令。

```powershell
npm.cmd ci
npm.cmd run doctor
npm.cmd run build
```

构建直接输出到 `../../docs/share/`。从仓库的 `docs/` 启动静态服务器后访问 `/share/`。如需清除旧输出，可先执行 `npm.cmd run clean`，它会删除分享区发布目录和本地数据库。

- 发布时只取 `docs/share/`，保留其中的 `vendor/` 和 `credits.md`。源码、`node_modules/`、`source/vendor/`、`db.json` 与临时目录不发布。
- 构建前会从依赖中原样复制许可声明及 vanilla-lazyload 的脚本。即使文章无图，Stellar 仍会加载该脚本。
- 顶栏路径由 Hexo 自动添加 `/share/`。例如配置中的 `/../life/` 生成 `/share/../life/`，浏览器将它解析为 `/life/`。页脚使用根路径。
- 主题自动生成设置页和 404 页。当前页面没有启用搜索、评论、轮播、社交分享、追踪或远程内容。主题内保留了未启用组件的资源地址，新增图片、轮播或动态组件后需再次核对网络请求。
