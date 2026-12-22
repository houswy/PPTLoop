#!/usr/bin/env python3
"""Read-only checks for an editable deck. Python 3.9+, pypdf only for --pdf."""
import argparse
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import unicodedata
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import posixpath
import re
import sys
from urllib.parse import unquote
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")


def rels(z, part):
    folder, leaf = posixpath.split(part)
    name = posixpath.join(folder, "_rels", leaf + ".rels")
    if name not in z.namelist():
        return {}
    result = {}
    for rel in ET.fromstring(z.read(name)):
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
            if part.startswith(("xl/sharedStrings", "xl/worksheets/", "xl/workbook.")) and part.endswith(".xml"):
                root = ET.fromstring(book.read(part))
                if han_fields(root) or any(CJK.search(v.get("name", "")) for v in root.findall(".//{*}sheet")):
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


def link_rectangle(owner, node, parents, canvas):
    # Whole, unrotated, top-level shape links are directly comparable with PDF annotations.
    if owner is None or canvas is None or parents[node].tag.split("}")[-1] != "cNvPr":
        return None
    if parents[owner].tag.split("}")[-1] != "spTree":
        return None
    transform = owner.find("./{*}spPr/{*}xfrm")
    if transform is None:
        transform = owner.find("./{*}xfrm")
    if transform is None or transform.get("rot", "0") != "0":
        return None
    off, ext = transform.find("{*}off"), transform.find("{*}ext")
    if off is None or ext is None:
        return None
    width, height = int(canvas.get("cx")), int(canvas.get("cy"))
    if min(width, height) <= 0:
        return None
    x, y = int(off.get("x"))/width, int(off.get("y"))/height
    return [x, y, x+int(ext.get("cx"))/width, y+int(ext.get("cy"))/height]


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
                key = f"表{index}第{r}行第{c}列"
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
            return [f"第{page}页工作簿缺少 workbook.xml"]
        rel = rels(book, wb)
        sheets = {s.get("name"): rel.get(s.get(R+"id"), ("", ""))[1]
                  for s in ET.fromstring(book.read(wb)).findall(".//{*}sheet")}
        sheet_cache = {}
        for series in chart.findall(".//{*}ser"):
            for axis in ("val", "xVal", "yVal", "bubbleSize"):
                ref = series.find("./{*}"+axis+"/{*}numRef")
                if ref is None or ref.find("{*}numCache") is None:
                    continue
                formula = ref.findtext("{*}f") or ""
                match = re.fullmatch(r"(?:'((?:[^']|'')+)'|([^!]+))!\$?([A-Z]+)\$?(\d+)(?::\$?\3\$?(\d+))?", formula)
                if not match:
                    continue
                quoted, plain, col, start, end = match.groups()
                sheet = (quoted or plain).replace("''", "'")
                if "[" in sheet:
                    continue
                target = sheets.get(sheet)
                if target not in book.namelist():
                    issues.append(f"第{page}页图表引用了不存在的工作表 {sheet}")
                    continue
                if target not in sheet_cache:
                    sheet_cache[target] = {c.get("r"): c for c in ET.fromstring(book.read(target)).findall(".//{*}c")}
                start, end = int(start), int(end or start)
                for point in ref.findall("./{*}numCache/{*}pt"):
                    pos = start + int(point.get("idx"))
                    addr = col+str(pos)
                    c = sheet_cache[target].get(addr)
                    expected = point.findtext("{*}v")
                    if expected in ("", None):
                        continue
                    if pos > end or c is None or c.find("{*}v") is None:
                        issues.append(f"第{page}页图表缓存有值，工作簿 {sheet}!{addr} 无可核对的值")
                        continue
                    if c.get("t", "n") != "n":
                        continue
                    actual = c.findtext("{*}v")
                    try:
                        same = Decimal(actual) == Decimal(expected)
                    except (InvalidOperation, TypeError):
                        same = (actual == expected)
                    if not same:
                        issues.append(f"第{page}页图表缓存 {expected} 与工作簿 {sheet}!{addr} 的 {actual} 不符")
    return issues


def compare_rows(before, rows, same_text=False):
    issues = []
    if len(rows) != len(before):
        return ["原稿与新稿页数不同，无法按页对比"]
    for old, new in zip(before, rows):
        page = new["page"]
        for key, label in (("tables","表格数"),("charts","图表数"),("workbooks","内嵌工作簿数"),
                           ("images","图片引用数"),("table_sizes","表格行列结构"),("chart_values","图表系列数值")):
            if old[key] != new[key]:
                issues.append(f"第{page}页{label}发生变化")
        for key, title in (("table_cells" if same_text else "table_numbers", "表格文字" if same_text else "表格数字"),
                           ("link_map","内部跳转"), ("media_map","图片或图表预览")):
            left, right = old[key], new[key]
            for location in sorted(left.keys() | right.keys()):
                a, b = left.get(location), right.get(location)
                if a == b:
                    continue
                if key == "media_map" or key == "table_cells":
                    detail = "新增" if a is None else ("移除" if b is None else "变化")
                else:
                    detail = f"{a} → {b}"
                issues.append(f"第{page}页{title}，{location} {detail}")
    return issues


def compare_rects(row, pdf_links):
    """Match full shape hit areas by all four edges, with tolerance for export rounding."""
    matches, issues = 0, []
    for key, box in row["link_boxes"].items():
        if box is None:
            continue
        found = [target for rect, target in pdf_links if max(abs(a-b) for a,b in zip(rect,box)) < .004]
        if len(found) != 1:
            continue
        matches += 1
        if row["link_map"][key] != found[0]:
            issues.append(f"第{row['page']}页{key}在PPT跳至第{row['link_map'][key]}页，PDF同位置跳至第{found[0]}页")
    row["matched_pdf_boxes"] = matches
    return issues


def inspect(path, english=False, no_notes=False):
    errors, rows = [], []
    with ZipFile(path) as z:
        members = set(z.namelist())
        pres = "ppt/presentation.xml"
        pres_rels = rels(z, pres)
        canvas = ET.fromstring(z.read(pres)).find("./{*}sldSz")
        hashes = {}
        order = [pres_rels[x.get(R+"id")][1] for x in
                 ET.fromstring(z.read(pres)).findall("./{*}sldIdLst/{*}sldId")]
        if not order or len(order) != len(set(order)):
            raise ValueError("空稿或重复的幻灯片引用")
        numbers = {name: i for i, name in enumerate(order, 1)}
        for i, part in enumerate(order, 1):
            root, targets = ET.fromstring(z.read(part)), rels(z, part)
            row = dict(page=i, tables=len(root.findall(".//{*}tbl")), charts=0, workbooks=0,
                       images=0, notes=False, jumps=[], chart_values=[])
            parents = {child: parent for parent in root.iter() for child in parent}
            row["table_numbers"], row["table_cells"], row["table_sizes"] = table_fields(root)
            row["link_map"], row["link_boxes"], row["media_map"] = {}, {}, {}
            link_seq, image_seq = Counter(), Counter()
            if english and han_fields(root):
                errors.append(f"第{i}页有汉字，检查正文、表格、替代文字或提示")
            for node in root.findall(".//{*}hlinkClick"):
                rid = node.get(R+"id")
                typ, dest = targets.get(rid, ("", ""))
                if typ == "slide" or node.get("action", "").endswith("hlinksldjump"):
                    if dest in numbers:
                        row["jumps"].append(numbers[dest])
                        owner, ident = owner_info(node, parents)
                        link_seq[ident] += 1
                        key = f"对象{ident}链接{link_seq[ident]}"
                        row["link_map"][key] = numbers[dest]
                        row["link_boxes"][key] = link_rectangle(owner, node, parents, canvas)
                    else:
                        errors.append(f"第{i}页跳转无有效目标 {rid}")
            for node in root.findall(".//{*}blip") + root.findall(".//{*}svgBlip") + root.findall(".//{*}chart"):
                rid = node.get(R+"embed") or node.get(R+"id")
                if not rid:
                    continue
                typ, target = targets.get(rid, ("", ""))
                if target not in members:
                    errors.append(f"第{i}页缺少图片或图表 {rid}")
                if typ == "image" and target in members:
                    row["images"] += 1
                    owner, ident = owner_info(node, parents)
                    image_seq[ident] += 1
                    key = f"对象{ident}图{image_seq[ident]}"
                    if target not in hashes:
                        hashes[target] = sha256(z.read(target)).hexdigest()
                    crop = parents[node].find("./{*}srcRect")
                    edges = [crop.get(edge,"0") if crop is not None else "0" for edge in ("l","t","r","b")]
                    row["media_map"][key] = [hashes[target],edges]
            for typ, target in targets.values():
                if typ not in ("notesSlide", "chart", "chartEx"):
                    continue
                if target not in members:
                    errors.append(f"第{i}页缺文件 {target}")
                    continue
                item = ET.fromstring(z.read(target))
                if typ == "notesSlide":
                    row["notes"] = get_notes(item)
                    if no_notes and row["notes"]:
                        errors.append(f"第{i}页仍有备注文字")
                    if english and han_fields(item):
                        errors.append(f"第{i}页备注有汉字")
                    continue
                row["charts"] += 1
                if english and han_fields(item):
                    errors.append(f"第{i}页图表有汉字")
                for series in item.findall(".//{*}ser"):
                    for key in ("val", "xVal", "yVal", "bubbleSize"):
                        values = [v.text for v in series.findall("./{*}"+key+"//{*}pt/{*}v")]
                        if values:
                            row["chart_values"].append(values)
                for _, book in rels(z, target).values():
                    if book.lower().endswith(".xlsx"):
                        if book not in members:
                            errors.append(f"第{i}页缺少内嵌工作簿")
                            continue
                        row["workbooks"] += 1
                        errors.extend(check_book_values(z, book, item, i))
                        if english and check_embedded(z, book):
                            errors.append(f"第{i}页内嵌工作簿有汉字")
            row["jumps"].sort()
            rows.append(row)
    return rows, errors


def compare_pdf(file, rows):
    from pypdf import PdfReader
    doc = PdfReader(file)
    if len(doc.pages) != len(rows):
        return ["PDF与PPT页数不同"]
    numbers = {p.indirect_reference.idnum:i for i,p in enumerate(doc.pages, 1)}
    issues = []
    for row, page in zip(rows, doc.pages):
        destinations, pdf_links = [], []
        box = page.mediabox
        for ref in page.get("/Annots", []):
            a = ref.get_object()
            if a.get("/Subtype") != "/Link":
                continue
            action = a["/A"] if "/A" in a else {}
            dest = a.get("/Dest") or (action.get("/D") if action.get("/S")=="/GoTo" else None)
            if dest is None:
                continue
            if hasattr(dest, "get_object"):
                dest = dest.get_object()
            if isinstance(dest, list) and dest:
                destinations.append(numbers.get(getattr(dest[0], "idnum", None), -1))
            elif isinstance(dest, str) and dest in doc.named_destinations:
                destinations.append(1+doc.get_destination_page_number(doc.named_destinations[dest]))
            else:
                destinations.append(-1)
            if "/Rect" in a and not page.rotation and float(box.width)>0 and float(box.height)>0:
                x0,y0,x1,y1 = map(float, a["/Rect"])
                fx = lambda x:(x-float(box.left))/float(box.width)
                fy = lambda y:(float(box.top)-y)/float(box.height)
                pdf_links.append(([fx(x0),fy(y1),fx(x1),fy(y0)],destinations[-1]))
        issues.extend(compare_rects(row, pdf_links))
        if Counter(destinations) != Counter(row["jumps"]):
            issues.append(f"第{row['page']}页PDF跳转需复查，PPT {row['jumps']}，PDF {destinations}")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--compare", type=Path, help="同页序的原始PPTX")
    parser.add_argument("--same-table-text", action="store_true", help="与原稿严格比较表格全部文字，需配合 --compare")
    parser.add_argument("--pdf", type=Path, help="对比PDF页数和逐页内部跳转目标，需pypdf")
    parser.add_argument("--pages", type=int)
    parser.add_argument("--english", action="store_true", help="在内容、备注和图表数据中查找汉字")
    parser.add_argument("--no-notes", action="store_true", help="发现演讲者备注文字时报错")
    parser.add_argument("--details", action="store_true", help="附逐页清单、表格数字、图表数值、图片指纹和跳转映射")
    args = parser.parse_args()
    if args.same_table_text and not args.compare:
        parser.error("--same-table-text 需要 --compare")
    rows, issues = inspect(args.pptx, args.english, args.no_notes)
    if args.pages is not None and args.pages != len(rows):
        issues.append(f"预期{args.pages}页，实际{len(rows)}页")
    if args.compare:
        before, base_errors = inspect(args.compare)
        issues += ["原稿 " + e for e in base_errors]
        issues.extend(compare_rows(before, rows, args.same_table_text))
    if args.pdf:
        issues.extend(compare_pdf(args.pdf, rows))
    result = {"pages":len(rows), "internal_jumps":sum(len(r["jumps"]) for r in rows),
              "notes_pages":[r["page"] for r in rows if r["notes"]]}
    for key in ("tables", "charts", "workbooks", "images"):
        result[key] = sum(r[key] for r in rows)
    if args.pdf:
        result["matched_pdf_boxes"] = sum(r.get("matched_pdf_boxes",0) for r in rows)
    result["issues"] = issues
    if args.details:
        result["slides"] = [{k:v for k,v in row.items() if k not in ("table_cells","link_boxes")} for row in rows]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(issues))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, ImportError, BadZipFile, ET.ParseError) as exc:
        sys.exit(f"无法完成检查 {exc}")
