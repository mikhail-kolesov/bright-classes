#!/usr/bin/env python3
"""Собирает сайт в один самодостаточный HTML-файл для показа.

Стили, скрипты и фотографии вшиваются внутрь файла, поэтому его можно
отправить по почте или в мессенджере — откроется без интернета.

Запуск:  python3 build-preview.py
Результат: yasny-preview.html рядом со скриптом.
"""

import base64
import mimetypes
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
SITE = ROOT / "site"
OUT = ROOT / "yasny-preview.html"

html = (SITE / "index.html").read_text(encoding="utf-8")

# стили и скрипты — внутрь файла
html = html.replace(
    '<link rel="stylesheet" href="styles.css">',
    "<style>\n" + (SITE / "styles.css").read_text(encoding="utf-8") + "\n</style>",
)
html = html.replace(
    '<script src="script.js"></script>',
    "<script>\n" + (SITE / "script.js").read_text(encoding="utf-8") + "\n</script>",
)


def inline(path: str) -> str | None:
    """Файл → строка data:... для вставки прямо в HTML."""
    f = SITE / path
    if not f.exists():
        return None
    mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
    return f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()


missing: list[str] = []

for src in sorted(set(re.findall(r'src="(img/[^"]+)"', html))):
    data = inline(src)
    if data:
        html = html.replace(f'src="{src}"', f'src="{data}"')
        print(f"  вшито фото: {src}")
    else:
        missing.append(src)

favicon = inline("favicon.svg")
if favicon:
    html = html.replace('href="favicon.svg"', f'href="{favicon}"')

# в одиночном файле форма отправиться не может — честно говорим об этом
html = html.replace(
    '<p class="form-status" id="form-status" role="status"></p>',
    '<p class="form-status" id="form-status" role="status">'
    "Это демонстрационный файл: на готовом сайте заявка придёт в Telegram."
    "</p>",
)

OUT.write_text(html, encoding="utf-8")

print(f"\nГотово: {OUT}")
if missing:
    print("\nНет файлов фото (вместо них будет цветная заглушка):")
    for m in missing:
        print(f"  {m}")
    print("Как их добавить — см. site/img/КАК_ДОБАВИТЬ_ФОТО.txt")
