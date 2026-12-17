#!/usr/bin/env python3
"""Replace the EDK II latest-release marker in mdBook chapter content."""

import json
import sys
from urllib.request import Request, urlopen


API_URL = "https://api.github.com/repos/tianocore/edk2/releases/latest"
MARKER = "{{latest_edk2_release}}"


def latest_release_tag():
    request = Request(
        API_URL,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "tianocore-wiki-mdbook-preprocessor",
        },
    )
    with urlopen(request, timeout=15) as response:
        release = json.load(response)

    tag = release.get("tag_name")
    if not isinstance(tag, str) or not tag:
        raise ValueError("GitHub latest release response has no tag_name")
    return tag


def replace_marker(items, tag):
    for item in items:
        if not isinstance(item, dict):
            continue

        chapter = item.get("Chapter", item)
        if not isinstance(chapter, dict):
            continue

        content = chapter.get("content")
        if isinstance(content, str):
            chapter["content"] = content.replace(MARKER, tag)

        replace_marker(chapter.get("sub_items", []), tag)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "supports":
        return 0

    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    raw_input = sys.stdin.read()
    try:
        context, book = json.loads(raw_input)
    except json.JSONDecodeError as error:
        excerpt = raw_input[max(0, error.pos - 40):error.pos + 40]
        print("Invalid mdBook JSON near {!r}: {}".format(excerpt, error), file=sys.stderr)
        return 1
    try:
        tag = latest_release_tag()
    except Exception as error:
        print("Could not retrieve the latest EDK II release: {}".format(error), file=sys.stderr)
        return 1

    replace_marker(book.get("sections", []), tag)
    json.dump(book, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
