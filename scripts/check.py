#!/usr/bin/env python3
"""Validate outputs produced by the figure-series-unify skill.

Read-only, Python 3 stdlib only. Checks:
  1. result.json exists, is valid JSON, and has case_id.
  2. Every field the case's output_contract marks required is present
     (supports object schema, field-name list, and prose forms; recognizes
     output_contract / outputContract / result_schema / outputs / expected_artifacts).
  3. Figure lists are found recursively; svg/png/path fields resolve to real files.
  4. Reusable style_config / asset_mapping files referenced exist.
  5. Every string in the case's preserve/keep/required_content list appears
     verbatim (after Unicode NFKC normalization) in the output SVG text or result.json.
Exit code 0 = pass, 1 = fail.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

CONTRACT_KEYS = ("output_contract", "outputContract", "result_schema",
                 "outputs", "expected_artifacts")
PATH_KEYS = {"svg", "png", "path", "file", "svg_path", "png_path",
             "asset_mapping", "style_config", "styleConfig", "assetMapping"}
PRESERVE_KEYS = ("preserve", "keep", "保留", "required_content", "requiredContent")


def norm(s):
    return unicodedata.normalize("NFKC", str(s))


def notice(msg):
    print("NOTICE:", msg)


def collect_strings(node, acc):
    if isinstance(node, str):
        acc.append(node)
    elif isinstance(node, list):
        for item in node:
            collect_strings(item, acc)
    elif isinstance(node, dict):
        for value in node.values():
            collect_strings(value, acc)
    return acc


def collect_keys(node, acc):
    if isinstance(node, dict):
        for key, value in node.items():
            acc.add(str(key))
            collect_keys(value, acc)
    elif isinstance(node, list):
        for item in node:
            collect_keys(item, acc)
    return acc


def extract_required(node, acc):
    """Extract required-field names from a contract in object/list/prose form."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("required", "requiredFields") and isinstance(value, list):
                acc.extend(str(x) for x in value)
            if isinstance(value, dict):
                flag = value.get("required")
                if flag is True or (isinstance(flag, str) and flag.lower() == "true"):
                    acc.append(str(key))
                extract_required(value, acc)
            elif isinstance(value, list):
                extract_required(value, acc)
    elif isinstance(node, list):
        has_nested = any(isinstance(x, (dict, list)) for x in node)
        for item in node:
            if isinstance(item, str):
                acc.append(item)
            elif has_nested:
                extract_required(item, acc)
    return acc


def resolve(path, base):
    return path if os.path.isabs(path) else os.path.join(base, path)


def is_likely_path(value):
    if not isinstance(value, str) or not value.strip():
        return False
    if "\n" in value or len(value) > 400:
        return False
    return "/" in value or "\\" in value or value.lower().endswith(
        (".svg", ".png", ".jpg", ".jpeg", ".yaml", ".yml", ".json", ".txt", ".toml"))


def collect_path_refs(node, acc):
    """Recursively collect (key, path-string) references that should exist as files."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in PATH_KEYS and is_likely_path(value):
                acc.append((key, value))
            elif isinstance(value, (dict, list)):
                collect_path_refs(value, acc)
    elif isinstance(node, list):
        for item in node:
            collect_path_refs(item, acc)
    return acc


def strip_svg_text(svg):
    text = re.sub(r"<[^>]+>", "", svg)
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    text = text.replace("&quot;", '"').replace("&#39;", "'")
    return text


def find_preserve(node):
    items = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key in PRESERVE_KEYS:
                collect_strings(value, items)
            items.extend(find_preserve(value))
    elif isinstance(node, list):
        for item in node:
            items.extend(find_preserve(item))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="/app/output")
    ap.add_argument("--input", default="/input/case.json")
    args = ap.parse_args()
    out = args.output
    failures = []

    def bad(msg):
        failures.append(msg)
        print("FAIL:", msg)

    # ---- result.json ----
    result = {}
    rp = os.path.join(out, "result.json")
    if not os.path.isfile(rp):
        bad("missing result.json")
    else:
        try:
            with open(rp, encoding="utf-8-sig") as fh:
                result = json.load(fh)
        except Exception as exc:  # noqa: BLE001
            bad("result.json is not valid JSON: %s" % exc)
    if not isinstance(result, dict):
        bad("result.json must be a JSON object")
        result = {}

    all_result_keys = collect_keys(result, set())

    if not result.get("case_id"):
        bad("result.json missing case_id")

    # ---- case input ----
    case = {}
    if os.path.isfile(args.input):
        try:
            with open(args.input, encoding="utf-8-sig") as fh:
                case = json.load(fh)
        except Exception:  # noqa: BLE001
            case = {}
    if not isinstance(case, dict):
        case = {}

    # ---- output_contract required fields ----
    contract = None
    for key in CONTRACT_KEYS:
        if key in case:
            contract = case[key]
            break
    required = []
    if contract is not None:
        extract_required(contract, required)
    if isinstance(contract, str) and contract.strip():
        print("NOTICE: output_contract is prose; cannot auto-extract required "
              "fields. Confirm result.json covers every field the contract names.")
    for field in dict.fromkeys(x for x in required if x):
        if field not in all_result_keys:
            bad("result.json missing output_contract required field: %s" % field)

    # ---- figure/path files ----
    refs = collect_path_refs(result, [])
    if not refs:
        bad("result.json references no figure files (svg/png/path)")
    seen = set()
    for key, value in refs:
        target = resolve(value, out)
        if target in seen:
            continue
        seen.add(target)
        if not os.path.isfile(target):
            if key in ("png", "png_path"):
                notice("optional PNG preview missing (allowed when not required): %s" % value)
            else:
                bad("missing file referenced by %s: %s" % (key, value))

    # ---- preserve list check ----
    svg_texts = []
    for root, _dirs, files in os.walk(out):
        for name in files:
            if name.lower().endswith(".svg"):
                p = os.path.join(root, name)
                try:
                    with open(p, encoding="utf-8-sig", errors="replace") as fh:
                        svg_texts.append(strip_svg_text(fh.read()))
                except OSError:
                    pass
    # Preservation is judged on the generated figures (SVG text), not on the
    # agent's own claim in result.json: searching result.json would let a
    # "preserved" entry pass even when the SVG never contains the text.
    all_svg_text = norm("\n".join(svg_texts))

    preserved = [p for p in find_preserve(case) if isinstance(p, str) and p.strip()]
    for item in preserved:
        needle = norm(item)
        if needle and needle not in all_svg_text:
            bad("preserve item not found in generated SVG text: %s" % item)

    if preserved:
        print("preserve items checked: %d" % len(preserved))

    # ---- object-label coverage (best-effort, non-fatal) ----
    def object_labels(node):
        out = []
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("objects", "nodes", "elements", "entities", "对象"):
                    for item in (value if isinstance(value, list) else [value]):
                        if isinstance(item, dict):
                            for f in ("label", "name", "text", "title"):
                                if isinstance(item.get(f), str) and item[f].strip():
                                    out.append(item[f])
                        elif isinstance(item, str) and item.strip():
                            out.append(item)
                out.extend(object_labels(value))
        elif isinstance(node, list):
            for item in node:
                out.extend(object_labels(item))
        return out

    labels = [norm(x) for x in object_labels(case) if isinstance(x, str) and x.strip()]
    missing_labels = [x for x in labels if x and x not in all_svg_text]
    if labels:
        print("object labels checked: %d (%d not found in SVG text)"
              % (len(labels), len(missing_labels)))
    for x in missing_labels:
        notice("object label not found in generated SVG text: %s" % x)

    print("PASS" if not failures else "FAIL")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
