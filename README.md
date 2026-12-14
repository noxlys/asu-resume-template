# ASU Resume Template

用一份 TOML 配置生成中文技术简历。Word 版可以继续编辑，PDF 版适合投递。姓名、经历、项目、技能和版式都在本地配置，生成时无需联网。

[查看示例 PDF](examples/resume.pdf) · [下载可编辑 Word](examples/resume.docx?raw=true) · [阅读示例配置](asu_resume/example.toml)

<img src="examples/preview.png" width="690" alt="中文单栏简历示例，含教育信息、两段实习、两项开源贡献和专业技能">

示例中的人物、经历、指标、项目及链接均为演示数据。只想用 Word 时，下载上面的文档并替换内容即可。

## 从模板开始

在 GitHub 上选择 **Use this template** 可以创建自己的副本。也可以直接克隆这个仓库。需要 Python 3.11 或更新版本。

```bash
git clone https://github.com/noxlys/asu-resume-template.git
cd asu-resume-template
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
asu-resume init
asu-resume build
```

Windows PowerShell 下用 `py -3.11 -m venv .venv` 创建环境，运行 `.\.venv\Scripts\Activate.ps1` 激活，之后的命令相同。

`init` 生成一份 `resume.toml`，不会覆盖已有文件。修改这份配置后再次执行 `asu-resume build`，就会得到 `dist/resume.docx`。每次生成都会替换同名输出，直接在 Word 里修改时请另存一份。

**个人资料**建议放在仓库外或 `private/` 下。默认忽略个人 TOML、`private/` 和 `dist/`。仓库里的 `asu_resume/example.toml` 和 `examples/` 中的示例文件受 Git 跟踪，请勿直接用真实资料替换后提交。

## 导出 PDF

安装 [LibreOffice](https://www.libreoffice.org/download/download-libreoffice/) 后运行以下命令。工具会在生成 Word 后调用 LibreOffice 导出 PDF。

```bash
asu-resume build --pdf
```

若命令行找不到 LibreOffice，可用环境变量 `SOFFICE` 指向它的可执行文件。也可以直接在 Word 中另存为 PDF。只生成 Word 不依赖 LibreOffice。

为不同岗位准备独立版本时，可指定配置文件和输出目录。

```bash
asu-resume init private/backend.toml
asu-resume build private/backend.toml --out-dir dist/backend --pdf
```

## 编写配置

下面是一份完整的最小示例。每个 `[[sections]]` 定义一个栏目，紧随其后的 `[[sections.items]]` 会按顺序排入该栏目。复制条目可以添加更多项目。

```toml
[profile]
name = "陈知远"
email = "zhiyuan@example.com"
github = "https://github.com/example"

[[sections]]
title = "开源贡献"

[[sections.items]]
type = "project"
name = "Parcelkit"
module = "Go SDK"
role = "Go SDK Maintainer"
url = "https://example.org/parcelkit"
logo = "box"
stars = "860"
bullets = [
  "批量导入：按需读取下一页，将峰值内存降至 **180 MB**。",
  "维护可运行示例，覆盖初始化、批量写入和资源释放。",
]
```

项目标题分为 **Parcelkit ｜ Go SDK ｜ Go SDK Maintainer**，右侧独立显示 Star 数。项目名可点击，省略可选字段时分隔线也会随之隐藏。

| 位置 | 字段和用途 |
| --- | --- |
| `[profile]` | 必填 `name`。可选 `phone`、`email`、`github`、`education` 和教育时间 `dates`。 |
| `type = "job"` | 灰底经历栏。必填 `name`，可选 `role`、`dates`、`logo`。 |
| `type = "project"` | 开源贡献或项目。必填 `name`，可选 `module`、`role`、`url`、`stars`、`logo`。 |
| `type = "text"` | 纯正文，适合技能、奖项或个人简介。省略 `type` 时使用该样式。 |
| 通用正文 | 按 `summary`、`bullets`、`note` 的顺序排列。短标签后的中文冒号让标签自动加粗，正文用 `**重点**` 加粗。 |

- 电话、日期和 Star 数按字符串填写，例子为 `stars = "2.4k"`。Star 数手动填写，工具不会请求 GitHub。
- 内置图标为 `office`、`layers`、`box`。自定义 Logo 用 `logo = "images/logo.png"`，路径相对配置文件，支持 PNG 和 JPEG。建议使用方形透明背景图标。
- 编写长简历时可省略不需要的字段。配置项拼写或类型有误时，命令会指出字段位置。

## 调整版式

在配置文件中单独添加或编辑 `[theme]`。以下为紧凑版参数，字号、行高、段后间距、左右边距的单位均为 pt。

```toml
[theme]
accent = "1D4ED8"
size = 9.5
line = 13
gap = 2
margin = 30
# font = "Noto Sans CJK SC"
# latin = "Times New Roman"
```

默认中文字体为 macOS 的苹方、Windows 的微软雅黑、Linux 的 Noto Sans CJK SC。请确保本机和导出环境安装了对应字体。示例按 A4 单页排版，内容较长时会自然分页，字体替换也可能影响换行。可先精简描述，再适当减小 `gap` 或 `line`。

## Python 接口与测试

```python
from asu_resume import load, render

document = render(load("resume.toml"))
document.save("resume.docx")
```

开发时可用 `python -m pip install -e .` 安装，并运行 `python -m unittest discover -s tests -v`。单元测试不需要 LibreOffice。

内置图标来自 [Lucide](https://lucide.dev/)，已转为 PNG，许可和署名见 [图标许可](asu_resume/icons/LICENSE)。
