"""Read a resume and report config errors before rendering."""

import re
import tomllib
from pathlib import Path
from urllib.parse import urlsplit

ICONS = Path(__file__).with_name("icons")


def _fields(obj, path, valid, required=()):
    if not isinstance(obj, dict):
        raise TypeError(f"{path} 应为 TOML 表")
    for key in obj:
        if key not in valid:
            raise ValueError(f"{path}.{key} 不是支持的字段")
    for key in required:
        if not obj.get(key):
            raise ValueError(f"缺少 {path}.{key}")
    for key, value in obj.items():
        expected = valid[key]
        if not isinstance(value, expected) or isinstance(value, bool):
            raise TypeError(f"{path}.{key} 类型错误")
        if isinstance(value, str) and not value.strip():
            raise ValueError(f"{path}.{key} 不能为空，请填写或移除此项")


def _url(value, field):
    link = urlsplit(value)
    if (
        link.scheme not in ("http", "https")
        or not link.hostname
        or re.search(r"\s", value)
    ):
        raise ValueError(f"{field} 请使用完整的 http(s) 链接")


def load(source):
    """Parse TOML. Logo paths are relative to the config file, not the shell."""
    source = Path(source).resolve()
    with source.open("rb") as stream:
        data = tomllib.load(stream)
    _fields(
        data,
        "resume",
        {"profile": dict, "sections": list, "theme": dict},
        ["profile", "sections"],
    )
    profile = data["profile"]
    _fields(
        profile,
        "profile",
        {
            "name": str,
            "phone": str,
            "email": str,
            "github": str,
            "education": str,
            "dates": str,
        },
        ["name"],
    )
    if "github" in profile:
        _url(profile["github"], "profile.github")
    if "dates" in profile and "education" not in profile:
        raise ValueError("profile.dates 需要 profile.education")

    theme = data.get("theme", {})
    ranges = {"size": (8, 14), "line": (10, 23), "gap": (0, 10), "margin": (16, 65)}
    _fields(
        theme,
        "theme",
        dict(font=str, latin=str, accent=str, **{k: (int, float) for k in ranges}),
    )
    for key, (low, high) in ranges.items():
        if key in theme and not low <= theme[key] <= high:
            raise ValueError(f"theme.{key} 应在 {low} 到 {high} 之间")
    if theme.get("line", 13) < theme.get("size", 9.5) + 1:
        raise ValueError("theme.line 至少应比 theme.size 大 1 pt")
    if "accent" in theme and not re.fullmatch(r"[\da-fA-F]{6}", theme["accent"]):
        raise ValueError("theme.accent 应为六位十六进制色值，例如 1D4ED8")

    if not data["sections"]:
        raise ValueError("至少需要一个 [[sections]]")
    common = {"type": str, "summary": str, "bullets": list, "note": str}
    extra = {
        "job": {"name": str, "role": str, "dates": str, "logo": str},
        "project": {
            "name": str,
            "role": str,
            "module": str,
            "url": str,
            "stars": str,
            "logo": str,
        },
        "text": {},
    }
    for i, section in enumerate(data["sections"], 1):
        key = f"sections[{i}]"
        _fields(section, key, {"title": str, "items": list}, ["title", "items"])
        for j, item in enumerate(section["items"], 1):
            path = f"{key}.items[{j}]"
            kind = item.get("type", "text") if isinstance(item, dict) else None
            if not isinstance(kind, str) or kind not in extra:
                raise ValueError(f"{path}.type 应为 job、project 或 text")
            _fields(
                item, path, common | extra[kind], [] if kind == "text" else ["name"]
            )
            if kind == "text" and not any(
                item.get(k) for k in ("summary", "note", "bullets")
            ):
                raise ValueError(f"{path} 缺少正文")
            if any(
                not isinstance(x, str) or not x.strip() for x in item.get("bullets", [])
            ):
                raise ValueError(f"{path}.bullets 应为非空字符串组成的数组")
            if "url" in item:
                _url(item["url"], path + ".url")
            if "logo" in item:
                logo = item["logo"]
                file = (
                    ICONS / f"{logo}.png"
                    if logo in ("office", "layers", "box")
                    else source.parent / logo
                )
                if (
                    file.suffix.lower() not in (".jpg", ".jpeg", ".png")
                    or not file.is_file()
                ):
                    raise ValueError(f"{path}.logo 需要存在的 PNG 或 JPEG 文件")
                item["logo"] = file.resolve()
    return data
