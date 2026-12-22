"""Add the blank line Python-Markdown needs before a list.

CHANGELOG.md is written for GitHub, where a list may follow a paragraph directly.
"""

import re

ITEM = re.compile(r"^\s*([-*+]|1\.) ")


def separate_lists(text: str) -> str:
    """Make GitHub-style lists parse the same way in Python-Markdown.

    Adds the blank line before a list, and widens the 2- or 3-space indent of a
    list item's later paragraphs to the 4 spaces Python-Markdown expects.
    """
    out: list[str] = []
    fenced = in_list = widen = False
    for line in text.split("\n"):
        indent = len(line) - len(line.lstrip(" "))
        fence = line.lstrip().startswith("```")
        if not fenced and line.strip():
            previous_blank = bool(out) and not out[-1].strip()
            was_widened = widen
            if in_list and previous_blank and indent in (2, 3):
                widen = True
            elif indent == 0:
                widen = False
            item = bool(ITEM.match(line))
            starts_block = out and out[-1].strip() and not ITEM.match(out[-1])
            if item and starts_block and (not in_list or was_widened):
                out.append("")
            if item:
                in_list = True
            elif indent == 0:
                in_list = False
        if widen and line.strip():
            line = "  " + line if indent >= 2 else line
        if fence:
            fenced = not fenced
        out.append(line)
    return "\n".join(out)
