"""Command line entry point for asu-resume."""

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from docx.image.exceptions import UnrecognizedImageError

from . import load, render


def export_pdf(docx):
    binary = (
        os.environ.get("SOFFICE")
        or shutil.which("soffice")
        or shutil.which("libreoffice")
    )
    if not binary:
        candidates = (
            Path("/Applications/LibreOffice.app/Contents/MacOS/soffice"),
            Path(os.environ.get("ProgramFiles", "C:/Program Files"))
            / "LibreOffice/program/soffice.exe",
        )
        binary = next((str(path) for path in candidates if path.is_file()), None)
    if not binary:
        raise ValueError(
            "已生成 Word。导出 PDF 需要安装 LibreOffice，或用 SOFFICE 指定可执行文件。"
        )
    # Use an isolated profile and check the new file, even if an older PDF exists.
    with tempfile.TemporaryDirectory(dir=docx.parent) as tmp:
        folder = Path(tmp).resolve()
        profile = (folder / "profile").as_uri()
        result = subprocess.run(
            [
                binary,
                "-env:UserInstallation=" + profile,
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(folder),
                str(docx.resolve()),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=90,
        )
        pdf = folder / docx.with_suffix(".pdf").name
        if result.returncode or not pdf.exists() or not pdf.stat().st_size:
            raise ValueError(
                "PDF 转换失败：" + (result.stderr or result.stdout).strip()
            )
        return pdf.replace(docx.with_suffix(".pdf"))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="asu-resume", description="从 TOML 生成中文简历"
    )
    commands = parser.add_subparsers(required=True, dest="command")
    init = commands.add_parser("init", help="复制示例配置，不覆盖已有文件")
    build = commands.add_parser("build", help="生成 Word，可同时导出 PDF")
    for command in (init, build):
        command.add_argument(
            "source", type=Path, default=Path("resume.toml"), nargs="?"
        )
    build.add_argument("--out-dir", type=Path, default=Path("dist"), help="输出文件夹")
    build.add_argument("--pdf", action="store_true", help="调用 LibreOffice 导出 PDF")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            template = Path(__file__).with_name("example.toml").read_bytes()
            args.source.parent.mkdir(exist_ok=True, parents=True)
            with args.source.open("xb") as file:
                file.write(template)
            print(args.source)
            return
        doc = render(load(args.source))
        args.out_dir.mkdir(exist_ok=True, parents=True)
        output = args.out_dir / (args.source.stem + ".docx")
        doc.save(output)
        print(output)
        if args.pdf:
            print(export_pdf(output))
    except UnrecognizedImageError:
        parser.error("无法读取 Logo，请检查 PNG 或 JPEG 文件内容")
    except (ValueError, TypeError, OSError, subprocess.TimeoutExpired) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
