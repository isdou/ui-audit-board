#!/usr/bin/env python3
"""Build a standalone UI review board from local screenshots and a JSON manifest."""

import argparse
import base64
import json
import re
import tempfile
from pathlib import Path
from urllib.parse import urlsplit


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "board.html"
DATA_MARKER = "/* AUDIT_DATA */"
ID_PATTERN = re.compile(r"[A-Za-z0-9_-]+")
STATUSES = {"open", "fixed", "keep", "verify"}


def mapping(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonempty text")
    return value.strip()


def stable_id(value, label):
    value = text(value, label)
    if not ID_PATTERN.fullmatch(value):
        raise ValueError(f"{label} allows only letters, digits, underscores, and hyphens")
    return value


def unique(rows, label):
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{label} has duplicate IDs")
    return rows


def picture(root, value, label):
    path = root / text(value, label)
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ValueError(f"{label} cannot read {path}") from exc
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        media = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        media = "image/jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        media = "image/webp"
    else:
        raise ValueError(f"{label} must reference a PNG, JPEG, or WebP screenshot")
    encoded = base64.b64encode(data).decode("ascii")
    return {"src": f"data:{media};base64,{encoded}"}


def marker(source, output, x_key, y_key, label):
    if x_key not in source and y_key not in source:
        return
    for key in (x_key, y_key):
        value = source.get(key)
        if type(value) not in (int, float) or not 0 <= value <= 1:
            raise ValueError(f"{label}.{x_key} and {y_key} must both be between 0 and 1")
        output[key] = value


def issue(source, has_after, label):
    source = mapping(source, label)
    row = {
        "id": stable_id(source.get("id"), f"{label}.id"),
        "title": text(source.get("title"), f"{label}.title"),
        "detail": text(source.get("detail"), f"{label}.detail"),
    }
    label = f"{label} {row['id']}"
    status = text(source.get("status", "open"), f"{label}.status")
    if status not in STATUSES:
        raise ValueError(f"{label}.status must be open, fixed, keep, or verify")
    row["status"] = status
    for key in ("proposal", "result"):
        if key in source:
            row[key] = text(source[key], f"{label}.{key}")
    if status == "fixed" and (not has_after or "result" not in row):
        raise ValueError(f"{label} needs an after screenshot and result to be marked fixed")
    marker(source, row, "x", "y", label)
    marker(source, row, "afterX", "afterY", label)
    if "afterX" in row and not has_after:
        raise ValueError(f"{label} needs an after screenshot for an after marker")
    return row


def page(source, root, label):
    source = mapping(source, label)
    page_id = stable_id(source.get("id"), f"{label}.id")
    viewport = mapping(source.get("viewport"), f"{page_id}.viewport")
    dimensions = {key: viewport.get(key) for key in ("width", "height")}
    if any(type(value) is not int or value <= 0 for value in dimensions.values()):
        raise ValueError(f"{page_id}.viewport requires positive integer width and height")
    row = {
        "id": page_id,
        "title": text(source.get("title"), f"{page_id}.title"),
        "viewport": dimensions,
        "before": picture(root, source.get("before"), f"{page_id}.before"),
    }
    if "group" in source:
        row["group"] = text(source["group"], f"{page_id}.group")
    if "designUrl" in source:
        link = text(source["designUrl"], f"{page_id}.designUrl")
        url = urlsplit(link)
        if url.scheme not in ("https", "http") or not url.hostname or url.username is not None:
            raise ValueError(f"{page_id}.designUrl must be an HTTP(S) link without credentials")
        row["designUrl"] = link
    if "reference" in source:
        ref = mapping(source["reference"], "reference")
        url = text(ref.get("url"), "reference.url")
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username is not None:
            raise ValueError("reference.url must be a public HTTP(S) source URL")
        row["reference"] = {**picture(root, ref.get("image"), "reference.image"), "url": url,
                            "label": text(ref.get("label"), "reference.label")}
    for key in ("proposal", "after"):
        if key in source:
            row[key] = picture(root, source[key], f"{page_id}.{key}")
    issues = source.get("issues")
    if not isinstance(issues, list):
        raise ValueError(f"{page_id}.issues must be an array")
    label = f"{page_id}.issues"
    row["issues"] = unique([issue(item, "after" in row, label) for item in issues], label)
    return row


def board(source, root):
    source = mapping(source, "manifest")
    pages = source.get("pages")
    if not isinstance(pages, list) or not pages:
        raise ValueError("manifest.pages must contain at least one captured page")
    data = {
        "kind": "ui-audit-board", "schemaVersion": 1,
        "title": text(source.get("title"), "manifest.title"),
        "boardId": stable_id(source.get("boardId"), "manifest.boardId"),
        "pages": unique([page(item, root, "page") for item in pages], "manifest.pages"),
    }
    if "baseline" in source:
        data["baseline"] = text(source["baseline"], "manifest.baseline")
    return data


def render(manifest, output, bundle=None):
    manifest = manifest.resolve()
    output = output.resolve()
    if output.suffix.lower() not in (".html", ".htm") or output == TEMPLATE:
        raise ValueError("choose a separate HTML output path")
    if bundle and (bundle.suffix.lower() != ".json" or bundle.resolve() == manifest):
        raise ValueError("choose a separate .json file for the portable bundle")
    source = json.loads(manifest.read_text(encoding="utf-8"))
    data = json.dumps(board(source, manifest.parent), ensure_ascii=True, separators=(",", ":"))
    # Protect the inline script boundary even when issue text contains markup.
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    if bundle:
        bundle.parent.mkdir(parents=True, exist_ok=True)
        bundle.write_text(data + "\n", encoding="utf-8")
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count(DATA_MARKER) != 1:
        raise ValueError("board template must have exactly one data marker")
    content = template.replace(DATA_MARKER, data)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=output.parent, suffix=".tmp", delete=False
    ) as stream:
        temp = Path(stream.name)
        try:
            stream.write(content)
            stream.close()
            temp.replace(output)
        finally:
            temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="path to the JSON review manifest")
    parser.add_argument("--output", type=Path, help="HTML path (default: beside the manifest)")
    parser.add_argument("--bundle", type=Path, help="optional self-contained .ui-audit.json for the asset library")
    args = parser.parse_args()
    output = args.output or args.manifest.parent / "ui-audit.html"
    try:
        render(args.manifest, output, args.bundle)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(output.resolve())


if __name__ == "__main__":
    main()
