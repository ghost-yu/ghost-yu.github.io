# 重建一页 PDF 简历

人物、院校和研究成果均为虚构示例。页面使用 [al-folio 随附的 RenderCV 配置](https://github.com/alshedivat/al-folio/tree/97634414bc9aa7bbbc540c3c8309fad5e7e867b4/assets/rendercv)，沿用 [Classic 主题](https://docs.rendercv.com/user_guide/yaml_input_structure/design/)、A4 纸张和隐藏页脚、顶注的设置。中文正文使用 Noto Sans SC。内容放在 `_data/cv.yml`，语言、字体和输出文件名在 `assets/rendercv/` 下的三个 YAML 文件中。

使用带有 Noto Sans SC 的 Python 3.12 独立环境，从本文件所在目录运行。也可以将字体文件放进 `_data/fonts/`。

```shell
python -m pip install "rendercv[full]==2.8" "typst==0.15.2" "rendercv-fonts==0.5.1"
python -m rendercv render _data/cv.yml --settings assets/rendercv/settings.yaml --design assets/rendercv/design.yaml --locale-catalog assets/rendercv/locale.yaml
```

产物为 `assets/rendercv/rendercv_output/acheng-cv.pdf`。`.typ` 是渲染中间文件。发布时只需要 PDF。

## Typst 无法自动取得字体图标依赖时

如果遇到 `package not found (searched for @preview/fontawesome:0.6.0)`，下载 [Typst 官方归档](https://packages.typst.org/preview/fontawesome-0.6.0.tar.gz)，以 `fontawesome-0.6.0.tar.gz` 放到本文件所在目录。以下命令会校验归档，在 RenderCV 的进程临时目录中解包依赖，再执行同一条渲染命令。

```shell
python -c "import hashlib, pathlib, tarfile; from rendercv.renderer.pdf_png import get_package_path; from rendercv.cli.entry_point import entry_point; pkg=pathlib.Path('fontawesome-0.6.0.tar.gz'); digest=hashlib.sha256(pkg.read_bytes()).hexdigest(); digest=='31374c788d6850c7fd3da742a67e8a753e5644fa0c677b845f75be8aa488380c' or exit('Checksum mismatch'); tarfile.open(pkg).extractall(get_package_path()/'preview'/'fontawesome'/'0.6.0',filter='data'); entry_point()" render _data/cv.yml --settings assets/rendercv/settings.yaml --design assets/rendercv/design.yaml --locale-catalog assets/rendercv/locale.yaml
```

首次生成时检查 PDF 页数、中文字体以及首行的虚构示例说明。正文中的两个链接应分别打开[夜班车声音地图](https://ghost-yu.github.io/work/projects/night-bus/)和[给十秒钟的录音起个名字](https://ghost-yu.github.io/share/sound-files/)。
