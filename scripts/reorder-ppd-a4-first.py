#!/usr/bin/env python3
"""Reorder paper sizes in a PPD so A4 and other ISO sizes are listed first.

Clients (iOS, macOS, Windows) show paper sizes in PPD order. Usage:
    sudo python3 -I reorder-ppd-a4-first.py /etc/cups/ppd/Samsung_C480W.ppd
A backup is written next to the file (.bak).
"""
import re
import shutil
import sys

ORDER = ["A4", "A5", "A6", "B5-ISO", "B5-JIS", "Letter", "Legal",
         "Executive", "US-Folio", "Oficio_S", "Postcard_S"]
KEYS = ["PageSize", "PageRegion", "ImageableArea", "PaperDimension"]

path = sys.argv[1]
shutil.copy2(path, path + ".bak")
lines = open(path, encoding="latin-1").read().split("\n")
for key in KEYS:
    idx = [i for i, l in enumerate(lines) if re.match(r"^\*%s [A-Za-z]" % key, l)]
    if idx != list(range(idx[0], idx[-1] + 1)):
        sys.exit(f"{key}: entries are not contiguous, aborting")
    block = {re.match(r"^\*%s ([^/:]+)" % key, lines[i]).group(1): lines[i] for i in idx}
    if sorted(block) != sorted(ORDER):
        sys.exit(f"{key}: unexpected sizes {sorted(block)}, aborting")
    for i, name in zip(idx, ORDER):
        lines[i] = block[name]
open(path, "w", encoding="latin-1").write("\n".join(lines))
print("Reordered. Restart CUPS: systemctl restart cups")
