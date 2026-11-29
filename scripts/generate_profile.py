import io
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

from PIL import Image, ImageOps

USER = "nsvk13"
ROOT = Path(__file__).resolve().parents[1]
RAMP = " .,:;irsXA253hMHGS#9B&@"


def fetch(url, api=False):
    headers = {"User-Agent": "terminal-profile"}
    if api and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return response.read()


def main():
    profile = json.loads(fetch(f"https://api.github.com/users/{USER}", True))
    avatar = Image.open(io.BytesIO(fetch(profile["avatar_url"]))).convert("L")
    avatar = ImageOps.autocontrast(ImageOps.fit(avatar, (42, 24), method=Image.Resampling.LANCZOS))
    art = [
        "".join(RAMP[avatar.getpixel((x, y)) * (len(RAMP) - 1) // 255]
                for x in range(42))
        for y in range(24)
    ]
    rows = [
        (USER + "@github", ""),
        ("Role", "DevOps / Platform Engineering"),
        ("OS", "Linux / NixOS"),
        ("Editor", "VS Code"),
        ("", ""),
        ("Infrastructure", ""),
        ("Containers", "Kubernetes, Docker"),
        ("IaC", "Terraform, Pulumi, Ansible"),
        ("CI/CD", "GitHub Actions, GitLab CI"),
        ("Observability", "Prometheus, Grafana"),
        ("Databases", "PostgreSQL, ClickHouse"),
        ("Languages", "Go, Python, TypeScript"),
        ("", ""),
        ("GitHub", ""),
        ("Public repos", str(profile["public_repos"])),
        ("Followers", str(profile["followers"])),
        ("Following", str(profile["following"])),
    ]
    for theme, bg, fg, key, val, muted in [
        ("dark", "#161b22", "#c9d1d9", "#ffa657", "#a5d6ff", "#6e7681"),
        ("light", "#f6f8fa", "#24292f", "#953800", "#0550ae", "#57606a"),
    ]:
        parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="390" viewBox="0 0 900 390">',
            f'<rect width="900" height="390" rx="12" fill="{bg}"/>',
            '<g font-family="monospace" font-size="13" xml:space="preserve">',
        ]
        for i, line in enumerate(art):
            parts.append(f'<text x="16" y="{24 + i * 15}" fill="{fg}">{escape(line)}</text>')
        for i, (label, value) in enumerate(rows):
            y = 24 + i * 20
            if value:
                dots = "." * max(2, 65 - len(label) - len(value) - 2)
                parts.append(f'<text x="375" y="{y}" fill="{key}">{escape(label)} <tspan fill="{muted}">{dots}</tspan> <tspan fill="{val}">{escape(value)}</tspan></text>')
            elif label:
                parts.append(f'<text x="375" y="{y}" fill="{fg}">{escape(label)} ───────────────────────────</text>')
        parts.append("</g></svg>")
        output = ROOT / "assets" / f"profile-{theme}.svg"
        output.parent.mkdir(exist_ok=True)
        output.write_text("\n".join(parts) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
