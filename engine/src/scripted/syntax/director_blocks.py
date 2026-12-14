from __future__ import annotations

import re
from typing import Any

from scripted.syntax.tokens import Span, SyntaxFinding

KNOWN_BLOCK_KINDS = {
    "meta",
    "project",
    "character",
    "attire",
    "location",
    "object",
    "scene",
    "shot",
    "note",
}

_DISALLOWED_YAML_RE = re.compile(r"(^|\s)([&*!][A-Za-z0-9_-]+|<<\s*:)")


def _make_span(file: str, base_byte: int, base_line: int, rel_line: int, line_start_byte: int, col: int, length: int) -> Span:
    return Span(
        file=file,
        start_byte=base_byte + line_start_byte + col,
        end_byte=base_byte + line_start_byte + col + length,
        line=base_line + rel_line,
        col=col + 1,
    )


def parse_director_block_body(
    body_lines: list[str],
    file: str,
    base_byte: int,
    base_line: int,
    line_byte_offsets: list[int],
) -> tuple[dict[str, Any], dict[str, Span], list[SyntaxFinding]]:
    """Parse restricted YAML subset inside [[@kind ID ... ]].

    All scalars remain strings (no implicit bool/int/float coercion).
    Duplicate keys -> E-SYN-003. Anchors/aliases/tags -> E-SYN-002.
    """
    data: dict[str, Any] = {}
    spans: dict[str, Span] = {}
    findings: list[SyntaxFinding] = []

    current_key: str | None = None
    current_list: list[Any] | None = None
    current_dict: dict[str, str] | None = None
    current_list_item: dict[str, str] | None = None

    for idx, raw_line in enumerate(body_lines):
        line_no_nl = raw_line.rstrip("\r\n")
        if not line_no_nl.strip():
            continue

        indent = len(line_no_nl) - len(line_no_nl.lstrip(" "))
        stripped = line_no_nl.strip()
        l_off = line_byte_offsets[idx]

        if _DISALLOWED_YAML_RE.search(stripped):
            sp = _make_span(file, base_byte, base_line, idx, l_off, indent, len(stripped.encode("utf-8")))
            findings.append(
                SyntaxFinding(
                    code="E-SYN-002",
                    severity="E",
                    message="YAML anchors, aliases, tags, or merge keys are disallowed in director blocks.",
                    span=sp,
                )
            )
            continue

        if indent == 0:
            current_list = None
            current_dict = None
            current_list_item = None

            if ":" not in stripped:
                sp = _make_span(file, base_byte, base_line, idx, l_off, 0, len(stripped.encode("utf-8")))
                findings.append(
                    SyntaxFinding(
                        code="E-SYN-002",
                        severity="E",
                        message=f"Expected 'key: value' at top level, got '{stripped}'.",
                        span=sp,
                    )
                )
                continue

            key, val = stripped.split(":", 1)
            key = key.strip()
            val = val.strip()

            if key in data:
                sp = _make_span(file, base_byte, base_line, idx, l_off, 0, len(key.encode("utf-8")))
                findings.append(
                    SyntaxFinding(
                        code="E-SYN-003",
                        severity="E",
                        message=f"Duplicate key '{key}' in director block.",
                        span=sp,
                    )
                )
                continue

            current_key = key
            val_col = line_no_nl.index(":") + 1
            while val_col < len(line_no_nl) and line_no_nl[val_col] == " ":
                val_col += 1
            sp = _make_span(file, base_byte, base_line, idx, l_off, val_col, len(val.encode("utf-8")))
            spans[key] = sp

            if val == "":
                # Nested list or mapping will follow
                data[key] = {}
                current_dict = data[key]
            else:
                data[key] = val
        else:
            # Indented line under current_key
            if current_key is None:
                continue

            if stripped.startswith("- "):
                if isinstance(data[current_key], dict) and len(data[current_key]) == 0:
                    data[current_key] = []
                    current_dict = None
                if not isinstance(data[current_key], list):
                    data[current_key] = []
                current_list = data[current_key]
                item_str = stripped[2:].strip()
                if ":" in item_str:
                    # Support pipe-delimited or multi-line item dict
                    item_dict: dict[str, str] = {}
                    parts = [p.strip() for p in item_str.split("|")] if "|" in item_str else [item_str]
                    for part in parts:
                        if ":" in part:
                            ik, iv = part.split(":", 1)
                            ik = ik.strip()
                            if ik in item_dict:
                                sp = _make_span(file, base_byte, base_line, idx, l_off, indent, len(stripped.encode("utf-8")))
                                findings.append(SyntaxFinding("E-SYN-003", "E", f"Duplicate key '{ik}' in list item.", sp))
                            item_dict[ik] = iv.strip()
                    current_list.append(item_dict)
                    current_list_item = item_dict
                else:
                    current_list.append(item_str)
                    current_list_item = None
            elif ":" in stripped:
                sub_k, sub_v = stripped.split(":", 1)
                sub_k = sub_k.strip()
                sub_v = sub_v.strip()
                if current_list_item is not None and indent >= 4:
                    if sub_k in current_list_item:
                        sp = _make_span(file, base_byte, base_line, idx, l_off, indent, len(sub_k.encode("utf-8")))
                        findings.append(SyntaxFinding("E-SYN-003", "E", f"Duplicate key '{sub_k}' in list item.", sp))
                    else:
                        current_list_item[sub_k] = sub_v
                else:
                    if current_dict is None:
                        data[current_key] = {}
                        current_dict = data[current_key]
                    if sub_k in current_dict:
                        sp = _make_span(file, base_byte, base_line, idx, l_off, indent, len(sub_k.encode("utf-8")))
                        findings.append(SyntaxFinding("E-SYN-003", "E", f"Duplicate key '{sub_k}' in '{current_key}'.", sp))
                    else:
                        current_dict[sub_k] = sub_v
                        spans[f"{current_key}.{sub_k}"] = _make_span(
                            file, base_byte, base_line, idx, l_off, indent, len(stripped.encode("utf-8"))
                        )

    return data, spans, findings
