from __future__ import annotations

import re

from scripted.syntax.director_blocks import KNOWN_BLOCK_KINDS, parse_director_block_body
from scripted.syntax.tokens import Span, SyntaxFinding, Token

_SCENE_HEADING_RE = re.compile(r"^(INT\.|EXT\.|I/E|INT/EXT|\.[A-Z0-9])", re.IGNORECASE)
_TITLE_KV_RE = re.compile(r"^[A-Za-z][A-Za-z0-9 _-]*:\s*.*$")


def tokenize_fountain(source: str, file: str = "screenplay.fountain") -> tuple[list[Token], list[SyntaxFinding]]:
    """Lossless, span-preserving Fountain + director-block tokenizer.

    Guarantee: ''.join(t.raw for t in tokens) == source.
    """
    tokens: list[Token] = []
    findings: list[SyntaxFinding] = []
    raw_lines = source.splitlines(keepends=True)

    byte_pos = 0
    line_num = 1
    i = 0
    n = len(raw_lines)

    # 1. Optional title page block at top of file
    if n > 0 and _TITLE_KV_RE.match(raw_lines[0].rstrip("\r\n")):
        while i < n and raw_lines[i].strip() != "":
            raw = raw_lines[i]
            b_len = len(raw.encode("utf-8"))
            sp = Span(file=file, start_byte=byte_pos, end_byte=byte_pos + b_len, line=line_num, col=1)
            tokens.append(Token(kind="title_page", raw=raw, text=raw.rstrip("\r\n"), span=sp))
            byte_pos += b_len
            line_num += 1
            i += 1

    expect_dialogue = False

    while i < n:
        raw = raw_lines[i]
        stripped = raw.strip()
        b_len = len(raw.encode("utf-8"))
        sp = Span(file=file, start_byte=byte_pos, end_byte=byte_pos + b_len, line=line_num, col=1)

        if stripped == "":
            expect_dialogue = False
            tokens.append(Token(kind="blank", raw=raw, text="", span=sp))
            byte_pos += b_len
            line_num += 1
            i += 1
            continue

        # Multi-line director block or note [[ ... ]]
        if stripped.startswith("[["):
            start_byte = byte_pos
            start_line = line_num
            block_raw_lines = [raw]
            closed = "]]" in stripped[2:]

            j = i + 1
            while not closed and j < n:
                nxt = raw_lines[j]
                block_raw_lines.append(nxt)
                if "]]" in nxt:
                    closed = True
                j += 1

            full_raw = "".join(block_raw_lines)
            full_bytes = len(full_raw.encode("utf-8"))
            block_span = Span(file=file, start_byte=start_byte, end_byte=start_byte + full_bytes, line=start_line, col=1)

            if not closed:
                findings.append(
                    SyntaxFinding(
                        code="E-SYN-001",
                        severity="E",
                        message="Unterminated note or director block (missing ']]').",
                        span=block_span,
                    )
                )
                tokens.append(Token(kind="unterminated_block", raw=full_raw, text=full_raw.strip(), span=block_span))
            elif stripped.startswith("[[@"):
                header = block_raw_lines[0].strip()
                header_inner = header[3:].rstrip("]").strip()
                parts = header_inner.split(None, 1)
                b_kind = parts[0].lower() if parts else ""
                b_id = parts[1].strip() if len(parts) > 1 else None

                if b_kind not in KNOWN_BLOCK_KINDS:
                    findings.append(
                        SyntaxFinding(
                            code="E-SYN-004",
                            severity="E",
                            message=f"Unknown director block kind '@{b_kind}'.",
                            span=block_span,
                        )
                    )

                # Extract inner body lines between header and closing ']]'
                body_lines: list[str] = []
                rel_offsets: list[int] = []
                running_off = len(block_raw_lines[0].encode("utf-8"))
                for b_idx in range(1, len(block_raw_lines)):
                    bl = block_raw_lines[b_idx]
                    if bl.strip() == "]]":
                        break
                    if bl.strip().endswith("]]"):
                        bl_trimmed = bl[: bl.rfind("]]")]
                        body_lines.append(bl_trimmed)
                        rel_offsets.append(running_off)
                        break
                    body_lines.append(bl)
                    rel_offsets.append(running_off)
                    running_off += len(bl.encode("utf-8"))

                b_data, f_spans, b_findings = parse_director_block_body(
                    body_lines, file, start_byte, start_line + 1, rel_offsets
                )
                findings.extend(b_findings)
                tokens.append(
                    Token(
                        kind="director_block",
                        raw=full_raw,
                        text=full_raw.strip(),
                        span=block_span,
                        block_kind=b_kind,
                        block_id=b_id,
                        block_data=b_data,
                        field_spans=f_spans,
                    )
                )
            else:
                tokens.append(Token(kind="note", raw=full_raw, text=full_raw.strip()[2:-2].strip(), span=block_span))

            byte_pos += full_bytes
            line_num += len(block_raw_lines)
            i += len(block_raw_lines)
            continue

        # Boneyard /* ... */
        if stripped.startswith("/*"):
            start_byte = byte_pos
            start_line = line_num
            by_lines = [raw]
            closed = "*/" in stripped[2:]
            j = i + 1
            while not closed and j < n:
                by_lines.append(raw_lines[j])
                if "*/" in raw_lines[j]:
                    closed = True
                j += 1
            full_raw = "".join(by_lines)
            full_bytes = len(full_raw.encode("utf-8"))
            by_span = Span(file=file, start_byte=start_byte, end_byte=start_byte + full_bytes, line=start_line, col=1)
            tokens.append(Token(kind="boneyard", raw=full_raw, text=full_raw.strip(), span=by_span))
            byte_pos += full_bytes
            line_num += len(by_lines)
            i += len(by_lines)
            continue

        # Single-line Fountain elements
        kind = "action"
        text = stripped

        if stripped == "===":
            kind = "page_break"
            expect_dialogue = False
        elif re.match(r"^#{1,6}\s+", stripped):
            kind = "section"
            text = re.sub(r"^#+\s*", "", stripped)
            expect_dialogue = False
        elif stripped.startswith("="):
            kind = "synopsis"
            text = stripped[1:].strip()
            expect_dialogue = False
        elif _SCENE_HEADING_RE.match(stripped):
            kind = "scene_heading"
            text = stripped[1:].strip() if stripped.startswith(".") else stripped
            # Strip optional #scene_num#
            text = re.sub(r"\s*#[^#]+#\s*$", "", text).strip()
            expect_dialogue = False
        elif stripped.startswith(">") and stripped.endswith("<"):
            kind = "centered"
            text = stripped[1:-1].strip()
            expect_dialogue = False
        elif stripped.startswith(">") or stripped.endswith("TO:"):
            kind = "transition"
            text = stripped[1:].strip() if stripped.startswith(">") else stripped
            expect_dialogue = False
        elif stripped.startswith("~"):
            kind = "lyrics"
            text = stripped[1:].strip()
            expect_dialogue = False
        elif expect_dialogue and stripped.startswith("(") and stripped.endswith(")"):
            kind = "parenthetical"
            text = stripped
        elif expect_dialogue:
            kind = "dialogue"
            text = raw.rstrip("\r\n")
        elif (
            stripped.startswith("@")
            or (
                stripped == stripped.upper()
                and any(c.isalpha() for c in stripped)
                and i + 1 < n
                and raw_lines[i + 1].strip() != ""
            )
        ):
            kind = "character"
            text = stripped.lstrip("@").rstrip("^").strip()
            expect_dialogue = True
        else:
            kind = "action"
            text = stripped[1:].strip() if stripped.startswith("!") else raw.rstrip("\r\n")

        tokens.append(Token(kind=kind, raw=raw, text=text, span=sp))
        byte_pos += b_len
        line_num += 1
        i += 1

    return tokens, findings
