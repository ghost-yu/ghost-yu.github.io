# 磁带房间

基于 [Erol Çelik 的 bmo-portfolio](https://github.com/erol-celik/bmo-portfolio/tree/87db1b52891fcc26197c226331d53af14a875e2d)。保留原版房间、电视、抽屉、声音、过场与 CSS。上游作者的项目正文、简历、照片和游戏没有收录。原作是独立同人作品，与 Cartoon Network 无关联。代码沿用 [MIT 许可](LICENSE)，[字体许可和署名](public/licenses/)随站点发布。

墙上的语言切换开关改为打开海边手记。电视上的「全文」打开对应项目。磁带用中文短标题，公告板用本站的公开昵称和导航。首次进入工作区时播放原作的开场。浏览器支持本地存储时，重新进入会按上次选择打开房间或海边。访问 `/work/?view=room` 可直接选择房间，`/work/?tape=night-bus` 可直接播放指定磁带。

日常编辑用 [工作 · 项目列表](https://app.pagescms.org/github/ghost-yu/ghost-yu.github.io/main/collection/work-projects)。[全站构建](../../README.md#构建与维护)先将同一批项目交给 [render_work.py](../../tools/render_work.py)，再编译两套主题。生成的 `src/content` 各数据子目录和 `src/assets/work` 由构建器管理，手动修改会被覆盖。
