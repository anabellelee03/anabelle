#!/usr/bin/env python3
"""Simple website copier (stdlib only)."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
from pathlib import Path
from typing import Dict
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

DEFAULT_TIMEOUT = 15
USER_AGENT = "Mozilla/5.0 (compatible; WebsiteCopier/1.0)"


class WebsiteCopier:
    def __init__(self, base_url: str, output_dir: str) -> None:
        self.base_url = base_url
        self.output_dir = Path(output_dir)
        self.assets_dir = self.output_dir / "assets"
        self.visited_assets: Dict[str, str] = {}

    def run(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.assets_dir.mkdir(parents=True, exist_ok=True)

        print(f"[+] Fetching HTML: {self.base_url}")
        html = self._fetch_text(self.base_url)

        html = self._replace_asset_urls(html)

        output_html = self.output_dir / "index.html"
        output_html.write_text(html, encoding="utf-8")
        print(f"[+] Saved HTML: {output_html}")
        print(f"[+] Done. Open file://{output_html.resolve()}")

    def _replace_asset_urls(self, html: str) -> str:
        patterns = [
            r'(<link[^>]*?rel=["\'][^"\']*stylesheet[^"\']*["\'][^>]*?href=["\'])([^"\']+)(["\'])',
            r'(<script[^>]*?src=["\'])([^"\']+)(["\'])',
            r'(<img[^>]*?src=["\'])([^"\']+)(["\'])',
        ]

        def replace(match: re.Match[str]) -> str:
            prefix, source, suffix = match.groups()
            if source.startswith("data:"):
                return match.group(0)

            absolute_url = urljoin(self.base_url, source)
            if not self._is_http_url(absolute_url):
                return match.group(0)

            try:
                local_asset_path = self._download_asset(absolute_url)
            except Exception as error:
                print(f"[!] Failed to download {absolute_url}: {error}")
                return match.group(0)

            return f"{prefix}{local_asset_path}{suffix}"

        for pattern in patterns:
            html = re.sub(pattern, replace, html, flags=re.IGNORECASE)
        return html

    def _download_asset(self, asset_url: str) -> str:
        if asset_url in self.visited_assets:
            return self.visited_assets[asset_url]

        print(f"    [-] Downloading: {asset_url}")
        content = self._fetch_bytes(asset_url)

        parsed = urlparse(asset_url)
        original_name = Path(parsed.path).name or "file"
        extension = Path(original_name).suffix
        digest = hashlib.sha1(asset_url.encode("utf-8")).hexdigest()[:10]
        local_name = f"{digest}{extension}"

        local_file = self.assets_dir / local_name
        local_file.write_bytes(content)

        relative_path = os.path.relpath(local_file, self.output_dir)
        self.visited_assets[asset_url] = relative_path
        return relative_path

    @staticmethod
    def _is_http_url(url: str) -> bool:
        return url.startswith("http://") or url.startswith("https://")

    @staticmethod
    def _fetch_text(url: str) -> str:
        req = Request(url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=DEFAULT_TIMEOUT) as response:
            content_type = response.headers.get_content_charset() or "utf-8"
            return response.read().decode(content_type, errors="replace")

    @staticmethod
    def _fetch_bytes(url: str) -> bytes:
        req = Request(url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=DEFAULT_TIMEOUT) as response:
            return response.read()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Copy a website page (HTML + CSS/JS/images) into a local folder."
    )
    parser.add_argument("url", help="Website URL to copy (e.g. https://example.com)")
    parser.add_argument(
        "-o",
        "--output",
        default="cloned_site",
        help="Output directory (default: cloned_site)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    copier = WebsiteCopier(args.url, args.output)
    copier.run()


if __name__ == "__main__":
    main()
