# ASU Resume Template

Build an editable Word resume and a matching PDF from one TOML file. The single-column A4 layout is designed for technical resumes in English or Chinese, with space for internships, open-source contributions, and skills. Once installed, the generator runs offline.

[View the sample PDF](examples/resume.pdf) · [Download the Word template](examples/resume.docx?raw=true) · [Browse the sample TOML](asu_resume/example.toml)

<img src="examples/preview.png" width="690" alt="One-page English resume with education, two internships, two open-source projects, and technical skills">

The default sample is in English and uses fictional experience, projects, and metrics. If you prefer to edit in Word, download the template above and replace the sample content. No installation is required.

## Quick start

You need **Python 3.11 or later** to generate a resume from TOML. Choose **Use this template** on GitHub to create your own repository, or clone this one directly.

### macOS and Linux

```bash
git clone https://github.com/noxlys/asu-resume-template.git
cd asu-resume-template
python3 -m venv .venv
source .venv/bin/activate
```

### Windows PowerShell

```powershell
git clone https://github.com/noxlys/asu-resume-template.git
cd asu-resume-template
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Generate your first resume

Run these commands in the activated environment on any platform.

```bash
python -m pip install .
asu-resume init
asu-resume build
```

Open `dist/resume.docx` to see the result. Edit `resume.toml` and run `asu-resume build` again to apply your changes. The `init` command never overwrites an existing configuration. Each build replaces the output file, so save any manual Word edits under a different name.

**Keep personal details private.** Store your files outside the repository or in `private/`. Git ignores personal TOML files, `private/`, and `dist/` by default. Git tracks the sample configuration in `asu_resume/example.toml` and the files in `examples/`. Leave those sample files unchanged when adding your own details.

## Export a PDF

Install [LibreOffice](https://www.libreoffice.org/download/download-libreoffice/) to generate both `dist/resume.docx` and `dist/resume.pdf` in one step.

```bash
asu-resume build --pdf
```

If the generator cannot find LibreOffice, set the `SOFFICE` environment variable to the full path of its executable. You can also open the DOCX in Word and save it as a PDF. Generating the DOCX alone requires no LibreOffice installation.

To keep separate versions for different roles, choose a configuration file and an output directory for each one.

```bash
asu-resume init private/backend.toml
asu-resume build private/backend.toml --out-dir dist/backend --pdf
```

## Configure your resume

The following example is a complete `resume.toml`. Each `[[sections]]` block starts a section. Add one `[[sections.items]]` block per entry underneath it. The document follows the order of the blocks in the file.

```toml
[profile]
name = "Zhiyuan Chen"
email = "zhiyuan@example.com"
github = "https://github.com/example"

[[sections]]
title = "Open Source Contributions"

[[sections.items]]
type = "project"
name = "Parcelkit"
module = "Go SDK"
role = "Go SDK Maintainer"
url = "https://example.org/parcelkit"
logo = "box"
stars = "860"
bullets = [
  "Reduced peak memory usage to **180 MB** by fetching pages on demand during bulk imports.",
  "Maintained runnable examples for client setup, batch writes, and resource cleanup.",
]
```

The project heading reads **Parcelkit | Go SDK | Go SDK Maintainer**. The project name links to its URL, and the star count aligns to the right. Omit a field to hide it and its separator.

| Block or entry | Required fields | Optional fields |
| --- | --- | --- |
| `[profile]` | `name` | `phone`, `email`, `github`, `education`, and `dates` for education |
| `[[sections]]` | `title` and at least one item | |
| `type = "job"` | `name` | `role`, `dates`, `logo`, and body fields |
| `type = "project"` | `name` | `module`, `role`, `url`, `stars`, `logo`, and body fields |
| `type = "text"` (default) | At least one body field | Omit `type` for plain text entries such as skills or awards. |

- **Body text.** Entries display `summary`, `bullets`, and `note` in that order. Use strings for the summary and note, and an array of strings for bullets. Wrap a phrase in `**double asterisks**` to make it bold. A short opening label followed by a full-width colon (`：`) is bold automatically.
- **Numbers and links.** Quote phone numbers, dates, and star counts as strings, such as `stars = "2.4k"`. Enter star counts manually. The generator never queries GitHub. Use full HTTP or HTTPS URLs for links.
- **Logos.** Choose a built-in icon (`office`, `layers`, or `box`) or use a PNG or JPEG file such as `logo = "images/logo.png"`. Paths are relative to the TOML file. Square PNGs with transparent backgrounds work well at heading size.

If you misspell a field or supply the wrong value type, the CLI identifies the field to fix.

## Adjust the layout

Add or edit the `[theme]` block to change the accent color, typography, and spacing. These settings produce a compact layout. All measurements are in points.

```toml
[theme]
accent = "1D4ED8"
size = 9.5   # Body font size
line = 13    # Body line height
gap = 2      # Space after each body paragraph
margin = 30  # Left and right page margins
# font = "Noto Sans CJK SC"
# latin = "Times New Roman"
```

The default Latin font is Times New Roman. For Chinese text, the default fonts are PingFang SC on macOS, Microsoft YaHei on Windows, and Noto Sans CJK SC on Linux. Install the selected fonts on the machine that exports the PDF to avoid unexpected line breaks.

The sample fits one A4 page. Longer resumes flow onto additional pages. To keep yours on one page, shorten long descriptions first, then reduce `gap` or `line` if needed.

## Python API

```python
from asu_resume import load, render

document = render(load("resume.toml"))
document.save("resume.docx")
```

## Development

Install the package in editable mode and run the unit tests. The tests run without LibreOffice.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Credits

The built-in icons are PNG versions of [Lucide](https://lucide.dev/) icons. See the [icon license and attribution](asu_resume/icons/LICENSE).
