#!/usr/bin/env python3
"""Read-only checks for an editable deck. Python 3.9+. Optional pypdf and Pillow checks."""

import argparse
import json
import posixpath
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
from struct import unpack_from
from urllib.parse import unquote
from zipfile import BadZipFile, ZipFile
from zlib import crc32

R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")


VERSION = "0.1.0"
LANG = "zh"


def tr(zh, en):
    return en if LANG == "en" else zh


def local_name(node):
    return node.tag.rsplit("}", 1)[-1]


def slide_order(presentation, relations, members):
    """Resolve the actual slide list, including hidden slides and custom part names."""
    order, seen, ids = [], set(), set()
    for i, entry in enumerate(presentation.findall("./{*}sldIdLst/{*}sldId"), 1):
        rid = entry.get(R + "id")
        kind, path = relations.get(rid, ("", ""))
        sid = entry.get("id")
        if not rid or kind != "slide" or path not in members:
            raise ValueError(
                tr(f"第{i}页的页面引用无效", f"Invalid slide reference at page {i}")
                + f" ({rid}, {kind}, {path})"
            )
        if path in seen or (sid is not None and sid in ids):
            raise ValueError(tr(f"第{i}页重复引用幻灯片", f"Duplicate slide at page {i}") + f" ({path})")
        order.append(path)
        seen.add(path)
        ids.add(sid)
    if not order:
        raise ValueError(tr("演示文稿没有页面", "Empty slide list"))
    return order


def inherited_geometry(z, targets, cache):
    """Resolve slide → layout by index, then layout → master by role. Never guess ties."""

    def linked(links, kind):
        paths = [path for typ, path in links.values() if typ == kind]
        if len(paths) != 1:
            return [], {}
        key = paths[0]
        if key not in cache:
            xml = ET.fromstring(z.read(key))
            slots = []
            for shape in xml.findall("./{*}cSld/{*}spTree/*"):
                ph = shape.find("./*/{*}nvPr/{*}ph")
                if ph is not None:
                    slots.append((shape, ph))
            cache[key] = slots, rels(z, key)
        return cache[key]

    def role(ph):
        t = ph.get("type", "obj")
        if t == "ctrTitle":
            return "title"
        if t in ("obj", "subTitle", "chart", "tbl", "pic", "media", "dgm", "clipArt"):
            return "body"
        return t

    def find(ph):
        slots, links = linked(targets, "slideLayout")
        same = [(s, p) for s, p in slots if p.get("idx", "0") == ph.get("idx", "0")]
        if len(same) != 1:
            return None
        shape, layout_ph = same[0]
        pos = transform_of(shape)
        if pos is not None:
            return pos
        master, _ = linked(links, "slideMaster")
        same = [s for s, p in master if role(p) == role(layout_ph)]
        return transform_of(same[0]) if len(same) == 1 else None

    return find


def transform_of(shape):
    transform = shape.find("./{*}spPr/{*}xfrm")
    return transform if transform is not None else shape.find("./{*}xfrm")


def valid_png(data):
    """Check chunk framing, checksums, dimensions and end marker without decoding pixels."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return False
    cursor, payload = 8, False
    while cursor + 12 <= len(data):
        size = int.from_bytes(data[cursor : cursor + 4], "big")
        kind = data[cursor + 4 : cursor + 8]
        end = cursor + 8 + size
        if end + 4 > len(data):
            return False
        if crc32(data[cursor + 4 : end]) != int.from_bytes(data[end : end + 4], "big"):
            return False
        if cursor == 8 and (kind != b"IHDR" or size != 13 or min(unpack_from(">II", data, 16)) == 0):
            return False
        if kind == b"IDAT" and size:
            payload = True
        if kind == b"IEND":
            return size == 0 and payload
        cursor = end + 4
    return False


def image_problem(path, data, decode):
    if not data:
        return tr("文件为空", "empty file")
    ext = posixpath.splitext(path)[-1].lower()
    if ext == ".svg":
        try:
            if local_name(ET.fromstring(data)) == "svg":
                return None
        except ET.ParseError:
            pass
        return tr("SVG 无效", "invalid SVG")
    if ext == ".png":
        ok = valid_png(data)
    elif ext in (".jpg", ".jpeg", ".jpe"):
        ok = data.startswith(b"\xff\xd8\xff") and b"\xff\xd9" in data[3:]
    elif ext == ".gif":
        ok = len(data) >= 14 and data[:6] in (b"GIF87a", b"GIF89a") and data.rstrip().endswith(b";")
    elif ext == ".webp":
        ok = data.startswith(b"RIFF") and data[8:12] == b"WEBP" and len(data) >= 20
    else:
        ok = True
    if not ok:
        return tr("文件格式不符或内容损坏", "invalid or truncated image data")
    if decode and ext in (".png", ".jpg", ".jpeg", ".jpe", ".gif", ".webp", ".bmp", ".tif", ".tiff"):
        from PIL import Image, ImageSequence

        try:
            with Image.open(BytesIO(data)) as im:
                for frame in ImageSequence.Iterator(im):
                    frame.load()
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
            return tr("无法解码", "decode failed") + f" ({exc})"
    return None


def is_picture(owner, parents):
    """Count picture objects once, excluding fallback previews and embedded video posters."""
    if owner is None or local_name(owner) != "pic":
        return False
    if any(owner.find(".//{*}" + k) is not None for k in ("videoFile", "audioFile", "media")):
        return False
    while owner in parents:
        owner = parents[owner]
        if local_name(owner) == "Fallback":
            return False
    return True


def required_pictures(rows, expected):
    issues = []
    for page, minimum in expected:
        if not 1 <= page <= len(rows):
            issues.append(
                tr(f"图像要求引用了不存在的第{page}页", f"Image requirement for absent page {page}")
            )
            continue
        count = rows[page - 1]["pictures"]
        if count < minimum:
            issues.append(
                tr(
                    f"第{page}页至少需要{minimum}张图片，实际{count}张",
                    f"Page {page} requires at least {minimum} picture(s), found {count}",
                )
            )
    return issues


def reachable(edges, seeds):
    visited = set(seeds)
    todo = list(visited)
    while todo:
        for dest in edges[todo.pop()]:
            if dest not in visited:
                todo.append(dest)
                visited.add(dest)
    return visited


def navigation(links, *, check_self=False, toc=None, sections=(), backups=(), nav_from=None):
    """Check only requested routes. Self-links remain visible in the raw jump inventory."""
    edges = {i: set(targets) - {i} for i, targets in enumerate(links, 1)}
    pages = set(edges)
    required = set(sections) | set(backups) | {i for i in (toc, nav_from) if i is not None}
    if not required <= pages:
        return [tr("导航页码越界", "Navigation page out of range") + f" {sorted(required - pages)}"]
    reverse = {i: set() for i in pages}
    for src, targets in edges.items():
        for dest in targets:
            reverse[dest].add(src)
    issues = []
    if check_self:
        for page, dest in enumerate(links, 1):
            if dest and not edges[page] and page not in backups:
                issues.append(tr(f"第{page}页只链接自身", f"Page {page} only links to itself"))
    if toc is not None:
        returns = reachable(reverse, [toc])
        for page in sorted(set(sections)):
            if page not in edges[toc]:
                issues.append(
                    tr(
                        f"目录第{toc}页没有直达第{page}页的链接",
                        f"Contents page {toc} has no direct link to page {page}",
                    )
                )
            if page not in returns:
                issues.append(
                    tr(
                        f"第{page}页无法返回目录第{toc}页",
                        f"Page {page} has no path back to contents page {toc}",
                    )
                )
    if backups:
        main = pages - set(backups)
        access = reachable(edges, main)
        returns = reachable(reverse, main)
        for page in sorted(set(backups)):
            if page not in access:
                issues.append(
                    tr(f"备答页{page}无法从正文进入", f"Backup page {page} is unreachable from the main deck")
                )
            elif page not in returns:
                issues.append(
                    tr(
                        f"备答页{page}没有返回正文的路径",
                        f"Backup page {page} has no return path to the main deck",
                    )
                )
    if nav_from is not None:
        missing = pages - reachable(edges, [nav_from])
        if missing:
            issues.append(
                tr(f"从第{nav_from}页仅靠链接无法到达", f"Unreachable by links from page {nav_from}")
                + f" {sorted(missing)}"
            )
    return issues


def rels(z, part):
    folder, leaf = posixpath.split(part)
    name = posixpath.join(folder, "_rels", leaf + ".rels")
    if name not in z.namelist():
        return {}
    result = {}
    seen = set()
    for rel in ET.fromstring(z.read(name)):
        rid = rel.get("Id")
        if not rid or rid in seen:
            raise ValueError(
                tr("关系编号缺失或重复", "Missing or duplicate relationship ID") + f" ({name}, {rid})"
            )
        seen.add(rid)
        target = rel.get("Target", "")
        if rel.get("TargetMode") == "External":
            continue
        path = posixpath.normpath(posixpath.join(folder, unquote(target.split("#")[0]))).lstrip("/")
        result[rel.get("Id")] = (rel.get("Type", "").split("/")[-1], path)
    return result


def han_fields(root):
    for node in root.iter():
        if node.tag.split("}")[-1] in ("t", "v", "f") and CJK.search(node.text or ""):
            return True
        if any(CJK.search(node.get(k, "")) for k in ("tooltip", "descr", "title")):
            return True
    return False


def check_embedded(z, name):
    with ZipFile(BytesIO(z.read(name))) as book:
        for part in book.namelist():
            if part.startswith(("xl/sharedStrings", "xl/worksheets/", "xl/workbook.")) and part.endswith(
                ".xml"
            ):
                root = ET.fromstring(book.read(part))
                if han_fields(root) or any(
                    CJK.search(v.get("name", "")) for v in root.findall(".//{*}sheet")
                ):
                    return True
    return False


def get_notes(root):
    for shape in root.findall(".//{*}sp"):
        ph = shape.find(".//{*}ph")
        if ph is not None and ph.get("type") in ("sldNum", "dt", "ftr", "hdr", "sldImg"):
            continue
        if any((t.text or "").strip() for t in shape.findall(".//{*}t")):
            return True
    return False


def owner_info(node, parents):
    """Return the closest owning shape, including a picture in a fallback branch."""
    while node in parents:
        node = parents[node]
        if node.tag.split("}")[-1] in ("sp", "pic", "graphicFrame", "grpSp", "cxnSp"):
            shape_id = node.find("./*/{*}cNvPr")
            return node, shape_id.get("id", "?") if shape_id is not None else "?"
    return None, "page"


def link_rectangle(owner, node, parents, canvas, find_geometry=None):
    # Whole, unrotated, top-level shape links are directly comparable with PDF annotations.
    if owner is None or canvas is None or parents[node].tag.split("}")[-1] != "cNvPr":
        return None
    if parents[owner].tag.split("}")[-1] != "spTree":
        return None
    transform = transform_of(owner)
    if transform is None and find_geometry:
        ph = owner.find("./*/{*}nvPr/{*}ph")
        if ph is not None:
            transform = find_geometry(ph)
    if transform is None or transform.get("rot", "0") != "0":
        return None
    off, ext = transform.find("{*}off"), transform.find("{*}ext")
    if off is None or ext is None:
        return None
    width, height = int(canvas.get("cx")), int(canvas.get("cy"))
    if min(width, height) <= 0:
        return None
    x, y = int(off.get("x")) / width, int(off.get("y")) / height
    return [x, y, x + int(ext.get("cx")) / width, y + int(ext.get("cy")) / height]


def field_text(el):
    return "".join(t.text or "" for t in el.findall(".//{*}t"))


def table_fields(root):
    # Preserve row/column addresses. Keep the signs of negative values and percentage units.
    numbers, cells, sizes = {}, {}, []
    for index, table in enumerate(root.findall(".//{*}tbl"), 1):
        shape = []
        for r, row in enumerate(table.findall("./{*}tr"), 1):
            cols = row.findall("./{*}tc")
            shape.append(len(cols))
            for c, cell in enumerate(cols, 1):
                key = tr(f"表{index}第{r}行第{c}列", f"table {index} row {r} column {c}")
                value = "\n".join(field_text(p) for p in cell.findall("./{*}txBody/{*}p")).strip()
                cells[key] = value
                text = unicodedata.normalize("NFKC", value).replace("−", "-")
                tokens = re.findall(r"(?<!\d)[+-]?\d+(?:,\d{3})*(?:\.\d+)?(?:[Ee][+-]?\d+)?\s*[%‰]?", text)
                if tokens:
                    numbers[key] = [v.replace(",", "").replace(" ", "").strip() for v in tokens]
        sizes.append(shape)
    return numbers, cells, sizes


def check_book_values(z, filename, chart, page):
    """Compare directly referenced, single-column numeric caches with saved Excel values."""
    issues = []
    with ZipFile(BytesIO(z.read(filename))) as book:
        wb = "xl/workbook.xml"
        if wb not in book.namelist():
            return [tr(f"第{page}页工作簿缺少 workbook.xml", f"Page {page} workbook lacks workbook.xml")]
        rel = rels(book, wb)
        sheets = {
            s.get("name"): rel.get(s.get(R + "id"), ("", ""))[1]
            for s in ET.fromstring(book.read(wb)).findall(".//{*}sheet")
        }
        sheet_cache = {}
        for series in chart.findall(".//{*}ser"):
            for axis in ("val", "xVal", "yVal", "bubbleSize"):
                ref = series.find("./{*}" + axis + "/{*}numRef")
                if ref is None or ref.find("{*}numCache") is None:
                    continue
                formula = ref.findtext("{*}f") or ""
                match = re.fullmatch(
                    r"(?:'((?:[^']|'')+)'|([^!]+))!\$?([A-Z]+)\$?(\d+)(?::\$?\3\$?(\d+))?", formula
                )
                if not match:
                    continue
                quoted, plain, col, start, end = match.groups()
                sheet = (quoted or plain).replace("''", "'")
                if "[" in sheet:
                    continue
                target = sheets.get(sheet)
                if target not in book.namelist():
                    issues.append(
                        tr(
                            f"第{page}页图表引用了不存在的工作表 {sheet}",
                            f"Page {page} chart refers to missing sheet {sheet}",
                        )
                    )
                    continue
                if target not in sheet_cache:
                    sheet_cache[target] = {
                        c.get("r"): c for c in ET.fromstring(book.read(target)).findall(".//{*}c")
                    }
                start, end = int(start), int(end or start)
                for point in ref.findall("./{*}numCache/{*}pt"):
                    pos = start + int(point.get("idx"))
                    addr = col + str(pos)
                    c = sheet_cache[target].get(addr)
                    expected = point.findtext("{*}v")
                    if expected in ("", None):
                        continue
                    if pos > end or c is None or c.find("{*}v") is None:
                        issues.append(
                            tr(
                                f"第{page}页图表缓存有值，工作簿 {sheet}!{addr} 无可核对的值",
                                f"Page {page} missing workbook value at {sheet}!{addr}",
                            )
                        )
                        continue
                    if c.get("t", "n") != "n":
                        continue
                    actual = c.findtext("{*}v")
                    try:
                        same = Decimal(actual) == Decimal(expected)
                    except (InvalidOperation, TypeError):
                        same = actual == expected
                    if not same:
                        issues.append(
                            tr(
                                f"第{page}页图表缓存 {expected} 与工作簿 {sheet}!{addr} 的 {actual} 不符",
                                f"Page {page} chart value {expected} differs from {sheet}!{addr} ({actual})",
                            )
                        )
    return issues


def compare_rows(before, rows, same_text=False):
    issues = []
    if len(rows) != len(before):
        return [
            tr("原稿与新稿页数不同，无法按页对比", "Slide counts differ. Cannot compare pages by position.")
        ]
    for old, new in zip(before, rows):
        page = new["page"]
        for key, label in (
            ("tables", "表格数"),
            ("charts", "图表数"),
            ("workbooks", "内嵌工作簿数"),
            ("images", "图片引用数"),
            ("table_sizes", "表格行列结构"),
            ("chart_values", "图表系列数值"),
        ):
            if old[key] != new[key]:
                issues.append(tr(f"第{page}页{label}发生变化", f"Page {page} changed {key}"))
        for key, title in (
            ("table_cells" if same_text else "table_numbers", "表格文字" if same_text else "表格数字"),
            ("link_map", "内部跳转"),
            ("media_map", "图片或图表预览"),
        ):
            left, right = old[key], new[key]
            for location in sorted(left.keys() | right.keys()):
                a, b = left.get(location), right.get(location)
                if a == b:
                    continue
                if key == "media_map" or key == "table_cells":
                    detail = (
                        tr("新增", "added")
                        if a is None
                        else (tr("移除", "removed") if b is None else tr("变化", "changed"))
                    )
                else:
                    detail = f"{a} → {b}"
                issues.append(
                    tr(f"第{page}页{title}，{location} {detail}", f"Page {page} {key}, {location} {detail}")
                )
    return issues


def compare_rects(row, pdf_links):
    """Match full shape hit areas by all four edges, with tolerance for export rounding."""
    matched, issues = {}, []
    for key, box in row["link_boxes"].items():
        if box is None:
            continue
        found = [
            i for i, (rect, _) in enumerate(pdf_links) if max(abs(a - b) for a, b in zip(rect, box)) < 0.004
        ]
        if len(found) == 1:
            matched.setdefault(found[0], []).append(key)
    row["matched_pdf_boxes"] = 0
    for index, keys in matched.items():
        if len(keys) != 1:
            continue
        key = keys[0]
        row["matched_pdf_boxes"] += 1
        ppt_target, pdf_target = row["link_map"][key], pdf_links[index][1]
        if ppt_target != pdf_target:
            issues.append(
                tr(
                    f"第{row['page']}页{key}在PPT跳至第{ppt_target}页，PDF同位置跳至第{pdf_target}页",
                    f"Page {row['page']} {key} points to {ppt_target} in PPT and {pdf_target} in PDF",
                )
            )
    return issues


def inspect(path, english=False, no_notes=False, *, decode=False, metadata=None):
    errors, rows = [], []
    with ZipFile(path) as z:
        members = set(z.namelist())
        pres = "ppt/presentation.xml"
        pres_rels = rels(z, pres)
        presentation = ET.fromstring(z.read(pres))
        canvas = presentation.find("./{*}sldSz")
        order = slide_order(presentation, pres_rels, members)
        if metadata is not None:
            extra = members - set(order)
            metadata["unlisted_slide_parts"] = sorted(
                k for k in extra if re.fullmatch(r"ppt/slides/slide[0-9]+\.xml", k)
            )
        hashes, layouts = {}, {}
        numbers = {name: i for i, name in enumerate(order, 1)}
        for i, part in enumerate(order, 1):
            root, targets = ET.fromstring(z.read(part)), rels(z, part)
            if local_name(root) != "sld":
                raise ValueError(
                    tr("引用的文件不是幻灯片", "Reference does not point to slide XML") + f" ({part})"
                )
            find_geometry = inherited_geometry(z, targets, layouts)
            pictures = set()
            row = {
                "page": i,
                "part": part,
                "hidden": root.get("show") in ("0", "false", "off"),
                "tables": len(root.findall(".//{*}tbl")),
                "charts": 0,
                "workbooks": 0,
                "images": 0,
                "notes": False,
                "jumps": [],
                "chart_values": [],
            }
            parents = {child: parent for parent in root.iter() for child in parent}
            row["table_numbers"], row["table_cells"], row["table_sizes"] = table_fields(root)
            row["link_map"], row["link_boxes"], row["media_map"] = {}, {}, {}
            link_seq, image_seq = Counter(), Counter()
            if english and han_fields(root):
                errors.append(
                    tr(
                        f"第{i}页有汉字，检查正文、表格、替代文字或提示",
                        f"Page {i} contains Chinese characters in text, tables, alt text or tooltips",
                    )
                )
            for node in root.findall(".//{*}hlinkClick"):
                rid = node.get(R + "id")
                typ, dest = targets.get(rid, ("", ""))
                if typ == "slide" or node.get("action", "").endswith("hlinksldjump"):
                    if typ == "slide" and dest in numbers:
                        row["jumps"].append(numbers[dest])
                        owner, ident = owner_info(node, parents)
                        link_seq[ident] += 1
                        key = tr(
                            f"对象{ident}链接{link_seq[ident]}", f"object {ident} link {link_seq[ident]}"
                        )
                        row["link_map"][key] = numbers[dest]
                        row["link_boxes"][key] = link_rectangle(owner, node, parents, canvas, find_geometry)
                    else:
                        errors.append(
                            tr(f"第{i}页跳转无有效目标 {rid}", f"Page {i} invalid link target {rid}")
                        )
            for pic in root.findall(".//{*}pic"):
                if pic.find("./{*}blipFill/{*}blip") is None:
                    props = pic.find("./*/{*}cNvPr")
                    ident = props.get("id", "?") if props is not None else "?"
                    errors.append(
                        tr(
                            f"第{i}页图片对象{ident}缺少图像引用",
                            f"Page {i} picture {ident} has no image reference",
                        )
                    )
            for node in (
                root.findall(".//{*}blip") + root.findall(".//{*}svgBlip") + root.findall(".//{*}chart")
            ):
                rid = node.get(R + "embed") or node.get(R + "id")
                owner, ident = owner_info(node, parents)
                if not rid and node.get(R + "link"):
                    continue  # Never fetch external images.
                typ, target = targets.get(rid, ("", ""))
                is_chart = local_name(node) == "chart"
                if not rid and local_name(node) == "blip" and (owner is None or local_name(owner) != "pic"):
                    continue  # Empty fills on non-picture objects are allowed.
                if target not in members or typ != ("chart" if is_chart else "image"):
                    errors.append(
                        tr(
                            f"第{i}页对象{ident}的图片或图表引用无效",
                            f"Page {i} object {ident} has an invalid image or chart reference",
                        )
                        + f" ({rid})"
                    )
                    continue
                if is_chart:
                    continue
                row["images"] += 1
                image_seq[ident] += 1
                key = tr(f"对象{ident}图{image_seq[ident]}", f"object {ident} image {image_seq[ident]}")
                if target not in hashes:
                    data = z.read(target)
                    hashes[target] = sha256(data).hexdigest(), image_problem(target, data, decode)
                digest, problem = hashes[target]
                if problem:
                    errors.append(
                        tr(f"第{i}页图片异常", f"Page {i} image error") + f" ({key}, {target}) {problem}"
                    )
                elif is_picture(owner, parents):
                    pictures.add(owner)
                crop = parents[node].find("./{*}srcRect")
                edges = [crop.get(edge, "0") if crop is not None else "0" for edge in ("l", "t", "r", "b")]
                row["media_map"][key] = [digest, edges]
            row["pictures"] = len(pictures)
            for typ, target in targets.values():
                if typ not in ("notesSlide", "chart", "chartEx"):
                    continue
                if target not in members:
                    errors.append(tr(f"第{i}页缺文件 {target}", f"Page {i} missing file {target}"))
                    continue
                item = ET.fromstring(z.read(target))
                if typ == "notesSlide":
                    row["notes"] = get_notes(item)
                    if no_notes and row["notes"]:
                        errors.append(tr(f"第{i}页仍有备注文字", f"Page {i} contains speaker notes"))
                    if english and han_fields(item):
                        errors.append(tr(f"第{i}页备注有汉字", f"Page {i} notes contain Chinese characters"))
                    continue
                row["charts"] += 1
                if english and han_fields(item):
                    errors.append(tr(f"第{i}页图表有汉字", f"Page {i} chart contains Chinese characters"))
                for series in item.findall(".//{*}ser"):
                    for key in ("val", "xVal", "yVal", "bubbleSize"):
                        values = [v.text for v in series.findall("./{*}" + key + "//{*}pt/{*}v")]
                        if values:
                            row["chart_values"].append(values)
                for _, book in rels(z, target).values():
                    if book.lower().endswith(".xlsx"):
                        if book not in members:
                            errors.append(tr(f"第{i}页缺少内嵌工作簿", f"Page {i} missing embedded workbook"))
                            continue
                        row["workbooks"] += 1
                        errors.extend(check_book_values(z, book, item, i))
                        if english and check_embedded(z, book):
                            errors.append(
                                tr(
                                    f"第{i}页内嵌工作簿有汉字",
                                    f"Page {i} workbook contains Chinese characters",
                                )
                            )
            row["jumps"].sort()
            rows.append(row)
    return rows, errors


def compare_pdf(file, rows):
    from pypdf import PdfReader

    doc = PdfReader(file)
    if len(doc.pages) != len(rows):
        return [tr("PDF与PPT页数不同", "PDF and PPTX page counts differ")]
    numbers = {p.indirect_reference.idnum: i for i, p in enumerate(doc.pages, 1)}
    issues = []
    for row, page in zip(rows, doc.pages):
        destinations, pdf_links = [], []
        box = page.mediabox
        annotations = page.get("/Annots", [])
        if hasattr(annotations, "get_object"):
            annotations = annotations.get_object()
        for ref in annotations:
            a = ref.get_object()
            if a.get("/Subtype") != "/Link":
                continue
            action = a.get("/A", {})
            if hasattr(action, "get_object"):
                action = action.get_object()
            dest = a.get("/Dest") or (action.get("/D") if action.get("/S") == "/GoTo" else None)
            if dest is None:
                continue
            if hasattr(dest, "get_object"):
                dest = dest.get_object()
            if isinstance(dest, list) and dest:
                destinations.append(numbers.get(getattr(dest[0], "idnum", None), -1))
            elif isinstance(dest, str) and dest in doc.named_destinations:
                destinations.append(1 + doc.get_destination_page_number(doc.named_destinations[dest]))
            else:
                destinations.append(-1)
            if "/Rect" in a and not page.rotation and float(box.width) > 0 and float(box.height) > 0:
                x0, y0, x1, y1 = map(float, a["/Rect"])
                left, top, width, height = map(float, (box.left, box.top, box.width, box.height))
                rect = [(x0 - left) / width, (top - y1) / height, (x1 - left) / width, (top - y0) / height]
                pdf_links.append((rect, destinations[-1]))
        issues.extend(compare_rects(row, pdf_links))
        if Counter(destinations) != Counter(row["jumps"]):
            issues.append(
                tr(
                    f"第{row['page']}页PDF跳转需复查，PPT {row['jumps']}，PDF {destinations}",
                    f"Page {row['page']} differs: PPT links {row['jumps']}, PDF links {destinations}",
                )
            )
    return issues


def parse_picture(value):
    match = re.fullmatch(r"([1-9]\d*)(?::([1-9]\d*))?", value)
    if not match:
        raise argparse.ArgumentTypeError(tr("应使用 页码 或 页码:最少数量", "Use PAGE or PAGE:MIN"))
    return int(match[1]), int(match[2] or 1)


def main():
    global LANG
    first = argparse.ArgumentParser(add_help=False)
    first.add_argument("--lang", choices=("zh", "en"), default="zh", help="报告语言 / report language")
    LANG = first.parse_known_args()[0].lang
    parser = argparse.ArgumentParser(parents=[first], description=tr("只读检查 PPTX", __doc__))
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("pptx", type=Path)
    parser.add_argument(
        "--compare", type=Path, help=tr("同页序的原始PPTX", "Original PPTX in the same slide order")
    )
    parser.add_argument(
        "--same-table-text", action="store_true", help=tr("比较完整表格文字", "Compare full cell text")
    )
    parser.add_argument(
        "--pdf", type=Path, help=tr("对比 PDF 页数及跳转", "Compare PDF pages and links (pypdf)")
    )
    parser.add_argument(
        "--strict-pdf-links",
        action="store_true",
        help=tr("未匹配的热区也报错", "Fail on unmatched link areas"),
    )
    parser.add_argument("--pages", type=int)
    parser.add_argument(
        "--english", action="store_true", help=tr("检查残留汉字", "Look for remaining Chinese characters")
    )
    parser.add_argument(
        "--no-notes", action="store_true", help=tr("检查备注为空", "Require empty speaker notes")
    )
    parser.add_argument(
        "--details", action="store_true", help=tr("显示逐页清单", "Include per-slide inventory")
    )
    parser.add_argument(
        "--decode-images",
        action="store_true",
        help=tr("用 Pillow 解码常见位图", "Decode common raster images (Pillow)"),
    )
    parser.add_argument(
        "--require-image",
        type=parse_picture,
        action="append",
        default=[],
        metavar="PAGE[:MIN]",
        help=tr("指定页面的最少图片数，可重复使用", "Minimum picture count on a slide, repeatable"),
    )
    parser.add_argument(
        "--check-navigation",
        action="store_true",
        help=tr("检查只链接自身的页面", "Flag slides that only link to themselves"),
    )
    parser.add_argument(
        "--nav-from",
        type=int,
        help=tr("从指定页经链接到达所有页", "Require paths from this page to every page"),
    )
    parser.add_argument(
        "--backup-pages",
        type=int,
        nargs="+",
        default=[],
        help=tr("检查备答页往返", "Require paths into and out of the backup set"),
    )
    parser.add_argument("--toc", type=int, help=tr("目录页码", "Contents page number"))
    parser.add_argument(
        "--sections",
        type=int,
        nargs="+",
        default=[],
        help=tr("需要直达并可返回的章首页", "Section starts linked from the contents, with a way back"),
    )
    args = parser.parse_args()
    if args.same_table_text and not args.compare:
        parser.error(tr("--same-table-text 需要 --compare", "--same-table-text requires --compare"))
    if args.strict_pdf_links and not args.pdf:
        parser.error(tr("--strict-pdf-links 需要 --pdf", "--strict-pdf-links requires --pdf"))
    if (args.toc is not None) != bool(args.sections):
        parser.error(tr("--toc 和 --sections 需要一起使用", "Use --toc and --sections together"))
    if args.decode_images and find_spec("PIL") is None:
        raise ImportError(tr("--decode-images 需要 Pillow", "--decode-images requires Pillow"))
    metadata = {}
    rows, issues = inspect(
        args.pptx, args.english, args.no_notes, decode=args.decode_images, metadata=metadata
    )
    if args.pages is not None and args.pages != len(rows):
        issues.append(
            tr(f"预期{args.pages}页，实际{len(rows)}页", f"Expected {args.pages} pages, found {len(rows)}")
        )
    issues.extend(required_pictures(rows, args.require_image))
    if args.check_navigation or args.backup_pages or args.toc is not None or args.nav_from is not None:
        issues.extend(
            navigation(
                [r["jumps"] for r in rows],
                check_self=args.check_navigation,
                toc=args.toc,
                sections=args.sections,
                backups=args.backup_pages,
                nav_from=args.nav_from,
            )
        )
    if args.compare:
        before, base_errors = inspect(args.compare, decode=args.decode_images)
        issues += [tr("原稿 ", "Original: ") + e for e in base_errors]
        issues.extend(compare_rows(before, rows, args.same_table_text))
    result = {
        "pages": len(rows),
        "internal_jumps": sum(len(r["jumps"]) for r in rows),
        "notes_pages": [r["page"] for r in rows if r["notes"]],
        **metadata,
    }
    for key in ("tables", "charts", "workbooks", "images", "pictures"):
        result[key] = sum(r[key] for r in rows)
    result["self_link_pages"] = [r["page"] for r in rows if r["page"] in r["jumps"]]
    if args.pdf:
        try:
            from pypdf.errors import PyPdfError
        except ImportError as exc:
            raise ImportError(tr("--pdf 需要 pypdf", "--pdf requires pypdf")) from exc
        try:
            issues.extend(compare_pdf(args.pdf, rows))
        except PyPdfError as exc:
            raise ValueError(f"PDF: {exc}") from exc
        matched = sum(r.get("matched_pdf_boxes", 0) for r in rows)
        result["matched_pdf_boxes"] = matched
        missed = result["internal_jumps"] - matched
        result["unmatched_pdf_boxes"] = missed
        result["unmatched_pdf_pages"] = [
            r["page"] for r in rows if r.get("matched_pdf_boxes", 0) < len(r["jumps"])
        ]
        if missed:
            message = tr(
                f"有{missed}个PDF热区未能逐一配对，请人工核对",
                f"Review {missed} unmatched PDF link areas manually",
            )
            if args.strict_pdf_links:
                issues.append(message)
            else:
                result["warnings"] = [message]
    result["issues"] = issues
    if args.details:
        result["slides"] = [
            {k: v for k, v in row.items() if k not in ("table_cells", "link_boxes")} for row in rows
        ]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(issues))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError, ImportError, BadZipFile, ET.ParseError) as exc:
        print(
            json.dumps(
                {"error": tr("无法完成检查", "Check could not complete") + f" ({exc})"}, ensure_ascii=False
            )
        )
        sys.exit(2)
