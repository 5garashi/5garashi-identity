"""
ファイル名 / File: tools/build_standalone.py
概要 / Description: Web版 index.html から、画像と音源を内蔵した単一ファイル版 5garashi_identity_vX_Y_Z.html を生成する。番号は VERSION から付ける(第12条 12-3・12-7 (5))
作成者 / Author: 5garashi.com設計事務所 / 5garashi.com Design Office
作成日 / Created: 2026-10-08
最終更新 / Last updated: 2026-12-29
ライセンス / License: MIT
SPDX-License-Identifier: MIT

使い方 / Usage:
    python tools/build_standalone.py
"""

import base64
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# 内蔵するアセット(index.html 内の参照, MIMEタイプ)/ Assets to embed (reference in index.html, MIME type)
EMBED = [
    ("assets/5garashi_mark_original.png", "image/png"),
    ("assets/5garashi_logotype_name_stencil_outlined.svg", "image/svg+xml"),
    ("assets/5garashi_logotype_en_stencil_outlined.svg", "image/svg+xml"),
    ("assets/5garashi_stencil_alphabet.svg", "image/svg+xml"),
    ("assets/5garashi_logotype_name_stencil_flat_outlined.svg", "image/svg+xml"),
    ("assets/5garashi_logotype_en_stencil_flat_outlined.svg", "image/svg+xml"),
    ("assets/5garashi_stencil_alphabet_flat.svg", "image/svg+xml"),
    ("assets/5garashi_logotype_ja_stencil_outlined.svg", "image/svg+xml"),
    ("assets/5garashi_logotype_ja_stencil_flat_outlined.svg", "image/svg+xml"),
    ("assets/5garashi_stencil_katakana.svg", "image/svg+xml"),
    ("assets/5garashi_stencil_katakana_flat.svg", "image/svg+xml"),
    ("assets/5garashi_theme.mp3", "audio/mpeg"),
    ("assets/5garashi_light_steps.mp3", "audio/mpeg"),
]


def main() -> int:
    src = (ROOT / "index.html").read_text(encoding="utf-8")

    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        print(f"VERSION は 1.0.3 のような3つの数字にしてください(got '{version}')", file=sys.stderr)
        return 1
    out_name = f"5garashi_identity_v{version.replace('.', '_')}.html"

    for rel, mime in EMBED:
        ref = f'src="{rel}"'
        if src.count(ref) != 1:
            print(f"{ref} が index.html に1回だけ現れる必要があります", file=sys.stderr)
            return 1
        data = base64.b64encode((ROOT / rel).read_bytes()).decode("ascii")
        src = src.replace(ref, f'src="data:{mime};base64,{data}"')

    # EMBED への足し忘れを止める / Stop if an asset was left out of EMBED
    left = re.findall(r'src="(assets/[^"]+)"', src)
    if left:
        print(f"内蔵されていないアセットがあります。EMBED に足してください: {left}", file=sys.stderr)
        return 1

    src = re.sub(
        r"ファイル名 / File: index\.html[^\n]*",
        f"ファイル名 / File: {out_name}(単一ファイル版。index.html から tools/build_standalone.py で生成。直接編集しない)",
        src,
        count=1,
    )

    out = ROOT / out_name
    out.write_text(src, encoding="utf-8", newline="")
    print(f"{out_name}: {out.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
