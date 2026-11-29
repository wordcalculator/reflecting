import re
import sys

# Confirms a formatted Markdown copy keeps every word of its original, in order.
# Layout may differ: front matter, heading marks, list dashes, bold marks, case, line breaks.
# Use: python3 check_format.py <original.txt> <copy.md>


def strip_front_matter(text):
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], start=1):
            if line.strip() == "---":
                return "\n".join(lines[i + 1:])
    return text


def words(text, drop_domain_line=False):
    kept = []
    for line in text.split("\n"):
        if drop_domain_line and line.strip().lower().startswith("domain:"):
            continue
        line = re.sub(r"^\s*#+\s*", "", line)
        line = re.sub(r"^\s*-\s+", "", line)
        kept.append(line.replace("**", ""))
    return " ".join(kept).lower().split()


with open(sys.argv[1], encoding="utf-8") as handle:
    original = words(handle.read(), drop_domain_line=True)
with open(sys.argv[2], encoding="utf-8") as handle:
    copy = words(strip_front_matter(handle.read()))

if original == copy:
    print("OK: %d words, identical in order" % len(original))
else:
    for i, (a, b) in enumerate(zip(original, copy)):
        if a != b:
            print("DIFF at word %d: original %r, copy %r" % (i, a, b))
            print("  original: ...%s..." % " ".join(original[max(0, i - 6):i + 6]))
            print("  copy:     ...%s..." % " ".join(copy[max(0, i - 6):i + 6]))
            break
    else:
        print("DIFF: lengths differ (original %d words, copy %d words)" % (len(original), len(copy)))
    sys.exit(1)
