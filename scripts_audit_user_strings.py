#!/usr/bin/env python3
"""Inventory likely hard-coded user-facing strings in Katsu Userbot modules.

This is an audit helper, not an automatic translator. It deliberately reports
candidate literals for human review so command syntax, callback data, API
payloads, and database identifiers are not translated accidentally.
"""
from __future__ import annotations

import ast
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULES = ROOT / "PyroUbot" / "modules"

# Calls whose arguments commonly become visible to Telegram users.
VISIBLE_METHODS = {
    "reply", "reply_text", "edit", "edit_text", "edit_message_text",
    "answer", "answer_text", "send_message", "send_photo", "send_video",
    "send_document", "send_audio", "send_animation", "send_sticker",
    "send_voice", "send_video_note", "edit_caption", "reply_document",
    "reply_photo", "reply_video", "reply_audio", "reply_animation",
}
VISIBLE_CONSTRUCTORS = {"InlineKeyboardButton", "InputTextMessageContent"}
VISIBLE_KEYWORDS = {"text", "caption", "label", "title", "description"}


def literal_nodes(node: ast.AST):
    """Yield string literals and f-strings contained in an expression."""
    for child in ast.walk(node):
        if isinstance(child, ast.Constant) and isinstance(child.value, str):
            yield child
        elif isinstance(child, ast.JoinedStr):
            yield child


def call_name(node: ast.Call) -> str:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def is_translated(node: ast.AST) -> bool:
    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            name = call_name(child)
            if name in {"translate_text", "tr", "_t"}:
                return True
    return False


def scan_file(path: Path):
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
    except (OSError, SyntaxError, UnicodeDecodeError) as error:
        return [], [f"{path.relative_to(ROOT)}: cannot parse: {error}"]

    findings = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = call_name(node)
        if name not in VISIBLE_METHODS | VISIBLE_CONSTRUCTORS:
            continue

        expressions = []
        if node.args:
            # For button constructors the first argument is the visible label.
            # For message methods the first argument is usually the message.
            expressions.append(node.args[0])
        for keyword in node.keywords:
            if keyword.arg in VISIBLE_KEYWORDS:
                expressions.append(keyword.value)

        for expression in expressions:
            if is_translated(expression):
                continue
            for literal in literal_nodes(expression):
                value = literal.value if isinstance(literal, ast.Constant) else "<f-string>"
                if not value or not value.strip():
                    continue
                # Skip one-character formatting fragments and likely URLs.
                if len(value.strip()) < 2 or value.strip().startswith(("http://", "https://")):
                    continue
                findings.append((literal.lineno, name, value.replace("\\n", " ")[:120]))

    return findings, []


def main() -> int:
    files = sorted(MODULES.rglob("*.py"))
    totals = defaultdict(int)
    errors = []
    total = 0

    for path in files:
        findings, file_errors = scan_file(path)
        errors.extend(file_errors)
        if findings:
            relative = path.relative_to(ROOT)
            totals[str(relative)] += len(findings)
            total += len(findings)
            for line, method, value in findings:
                print(f"{relative}:{line}: {method}: {value!r}")

    print()
    print(f"module_files_scanned={len(files)}")
    print(f"files_with_candidates={len(totals)}")
    print(f"hardcoded_string_candidates={total}")
    print("note=Review each candidate before migration; this report is not a translation verdict.")

    if errors:
        for error in errors:
            print(error)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
