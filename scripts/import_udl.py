#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Convert a conservative subset of local Notepad++ UDL 2.x XML to a NotepadCP plugin manifest."""
import argparse
import collections
import json
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

MAX_INPUT = 512 * 1024
MAX_OUTPUT = 256 * 1024
IDENT = re.compile(r"[a-z][a-z0-9._-]{0,63}")
EXT = re.compile(r"[a-z][a-z0-9_-]{0,63}")


def load_language(path, selector):
    if not path.is_file() or path.is_symlink():
        raise ValueError("expected a regular local XML file")
    with path.open("rb") as f:
        raw = f.read(MAX_INPUT + 1)
    if len(raw) > MAX_INPUT:
        raise ValueError("XML exceeds 512 KiB")
    text = raw.decode("utf-8-sig")
    if re.search(r"<!\s*(DOCTYPE|ENTITY)\b", text, re.I):
        raise ValueError("DTD and custom entity declarations are not supported")
    root = ET.fromstring(text)
    if root.tag != "NotepadPlus":
        raise ValueError("expected a NotepadPlus XML root")
    choices = root.findall("UserLang")
    if selector is not None:
        choices = [x for x in choices if x.get("name") == selector]
    if len(choices) != 1:
        raise ValueError("select exactly one UDL with --language NAME")
    u = choices[0]
    if u.get("udlVersion") not in ("2.0", "2.1"):
        raise ValueError("expected UDL version 2.0 or 2.1")
    return u


def fields(text, bound):
    result = collections.defaultdict(list)
    for token in text.split():
        hit = re.fullmatch(r"([0-9]{2})(.*)", token)
        if not hit or int(hit[1]) >= bound:
            return None
        if hit[2]:
            result[int(hit[1])].append(hit[2])
    return result


def marker(s):
    return 0 < len(s.encode("utf-8")) <= 16 and not any(c.isspace() for c in s) and         "((" not in s and "))" not in s


def lower_ascii(s):
    return s.translate(str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"))


def convert(u, plugin_id, added_extensions):
    if not IDENT.fullmatch(plugin_id):
        raise ValueError("id must match [a-z][a-z0-9._-]{0,63}")
    name = (u.get("name") or "").strip()
    if not name or len(name.encode("utf-8")) > 100 or any(unicodedata.category(c) == "Cc" for c in name):
        raise ValueError("UDL name must be a nonempty display string up to 100 UTF-8 bytes")
    issues = []

    def warn(msg):
        if msg not in issues:
            issues.append(msg)

    keywordsets = {}
    for node in u.findall("./KeywordLists/Keywords"):
        key = node.get("name")
        if not key or key in keywordsets or len(node):
            raise ValueError("ambiguous or nested Keywords entry")
        keywordsets[key] = (node.text or "").strip()
    if len(u.findall("./Settings/Global")) > 1 or len(u.findall("./Settings/Prefix")) > 1:
        raise ValueError("ambiguous Global or Prefix settings")
    glob = u.find("./Settings/Global")
    glob = {} if glob is None else glob.attrib
    prefix = u.find("./Settings/Prefix")
    prefix = {} if prefix is None else prefix.attrib
    ignore_case = glob.get("caseIgnored", "no")
    if ignore_case not in ("yes", "no"):
        raise ValueError("unexpected caseIgnored value")
    fold = ignore_case == "yes"
    ext = set()
    for item in [*(u.get("ext") or "").split(), *added_extensions]:
        normalized = lower_ascii(item.removeprefix("."))
        if EXT.fullmatch(normalized):
            ext.add(normalized)
        else:
            warn("Invalid or unsupported extension patterns omitted.")
    if not 1 <= len(ext) <= 64:
        raise ValueError("provide 1–64 simple extensions (use --extension if needed)")
    lang = {"id": plugin_id, "extensions": sorted(ext)}
    keywords = set()
    for i in range(1,9):
        group = f"Keywords{i}"
        text = keywordsets.pop(group, "")
        if not text:
            continue
        if prefix.get(group, "no") != "no":
            warn(f"{group}: prefix matching is unsupported; entire group omitted.")
            continue
        if '"' in text or "'" in text or "((" in text or "))" in text:
            warn(f"{group}: quoted phrases or grouped tokens are unsupported; entire group omitted.")
            continue
        for w in text.split():
            if len(w.encode("utf-8")) > 64 or w[0] in "0123456789" or not all(c.isalnum() or c in "_$" for c in w):
                warn(f"{group}: some tokens are not simple host words; omitted.")
                continue
            if fold and any(ord(c) > 127 and c.lower() != c.upper() for c in w):
                warn(f"{group}: non-ASCII letters with case are omitted because the host folds only ASCII.")
                continue
            keywords.add(lower_ascii(w) if fold else w)
    if len(keywords) > 4096:
        raise ValueError("more than 4096 representable keywords; split the UDL first")
    if keywords:
        lang["keywords"] = sorted(keywords)
        if fold:
            lang["case_insensitive"] = True

    raw_comments = keywordsets.pop("Comments", "")
    comments = fields(raw_comments,5)
    if comments is None:
        warn("Grouped or malformed comment fields omitted.")
    elif comments:
        line = sorted(set(comments[0]))
        if line:
            if glob.get("forcePureLC", "0") not in ("0", "no") or comments[1] or any(x != "((EOL))" for x in comments[2]):
                warn("Position-limited, continued or early-ending line comments omitted.")
            elif len(line) <= 8 and all(marker(x) for x in line):
                lang["line_comments"] = line
            else:
                warn("Line comment markers exceed host limits; omitted.")
        if comments[3] or comments[4]:
            if len(comments[3]) == len(comments[4]) == 1 and all(marker(x) for x in comments[3]+comments[4]):
                lang["block_comments"] = [[comments[3][0], comments[4][0]]]
            else:
                warn("Ambiguous multiple, unpaired or grouped block comments omitted.")
    raw_quotes = keywordsets.pop("Delimiters", "")
    delimiters = fields(raw_quotes,24)
    quotes = set()
    if delimiters is None:
        warn("Grouped or malformed delimiter fields omitted.")
    elif delimiters:
        for i in range(0,24,3):
            start, escape, end = [delimiters[i+j] for j in range(3)]
            if not (start or escape or end):
                continue
            if len(start) == len(end) == 1 and start == end and start[0] in ("\"", "'") and escape == ["\\"]:
                quotes.add(start[0])
            else:
                warn(f"Delimiter group {i//3+1}: only symmetric single/double quotes with explicit backslash escape are supported; omitted.")
    if quotes:
        lang["quotes"] = sorted(quotes)
    if fold:
        for key in ("line_comments", "block_comments"):
            values = lang.get(key, [])
            markers = values if key == "line_comments" else [x for pair in values for x in pair]
            if any(any(c.lower() != c.upper() for c in x) for x in markers):
                lang.pop(key)
                warn("Case-insensitive letter-based comment markers omitted.")
    starts = [(key, value) for key in ("line_comments", "quotes") for value in lang.get(key, [])]
    starts += [("block_comments", pair[0]) for pair in lang.get("block_comments", [])]
    conflicts = {a for a,x in starts for b,y in starts if a != b and (x.startswith(y) or y.startswith(x))}
    if conflicts:
        for key in conflicts:
            lang.pop(key, None)
        warn("Overlapping comment and quote openings omitted; lexer precedence is not interchangeable.")
    if any(v for k,v in keywordsets.items() if k.startswith("Numbers,") or k == "Numbers"):
        warn("Custom number rules omitted; generic NotepadCP number highlighting remains.")
    if any(v for k,v in keywordsets.items() if "folder" in k.lower() or k.startswith("Operators")):
        warn("Operator styles and UDL folding rules omitted.")
    unknown = [k for k,v in keywordsets.items() if v and not (k.startswith("Numbers") or "folder" in k.lower() or k.startswith("Operators"))]
    if unknown:
        warn("Unrecognized nonempty keyword-list fields omitted.")
    if glob.get("decimalSeparator", "0") != "0":
        warn("Custom decimal separators omitted.")
    if u.findall("./Styles/WordsStyle"):
        warn("UDL colors and font styles omitted; current NotepadCP theme colors apply.")
    nested = any(x.get("nesting","0") != "0" for x in u.findall("./Styles/WordsStyle"))
    if nested:
        for k in ("line_comments", "block_comments", "quotes"):
            lang.pop(k, None)
        warn("UDL nesting/lexical states are unsupported; all comment and quote rules omitted.")
    if not any(k in lang for k in ("keywords","line_comments","block_comments","quotes")):
        raise ValueError("nothing safely representable; " + "; ".join(issues))
    manifest = {"format":"notepadcp-plugin", "id":plugin_id, "name":name, "version":"1.0.0",
                "permissions":["syntax"], "languages":[lang]}
    out = (json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True)+"\n").encode()
    if len(out) > MAX_OUTPUT:
        raise ValueError("manifest exceeds host limit of 256 KiB")
    return out, issues


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--id", required=True)
    p.add_argument("--language", help="exact UDL name for a multi-language export")
    p.add_argument("--extension", action="append", default=[], help="explicit additional extension (repeatable)")
    p.add_argument("--strict", action="store_true", help="refuse output if any features are omitted")
    a = p.parse_args()
    try:
        payload, issues = convert(load_language(a.source,a.language),a.id,a.extension)
        for issue in issues:
            print("warning: "+issue, file=sys.stderr)
        if a.strict and issues:
            raise ValueError("strict mode: some UDL features were omitted")
        with a.output.open("xb") as f:
            f.write(payload)
    except (OSError, ValueError, ET.ParseError) as exc:
        p.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
