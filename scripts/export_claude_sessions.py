#!/usr/bin/env python3
"""Bu makinedeki Claude Code oturumlarını zaman damgalı Markdown olarak kaydeder.

Claude Code her oturumu ~/.claude/projects/<klasör-adı>/<oturum>.jsonl olarak tutar.
Bu script, bu repoya ait oturumları bulur ve her birini
docs/yz_konusmalari/<YYYY-MM-DD>_<kaynak>_<oturum-kısa-id>.md olarak yazar.
Tekrar çalıştırmak güvenlidir: dosyalar güncellenir.

Kullanım:
  python scripts/export_claude_sessions.py                    # varsayılan: ubuntu-claude-code
  python scripts/export_claude_sessions.py --source mac-claude-code
  python scripts/export_claude_sessions.py --projects-dir ~/.claude/projects --all
"""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "yz_konusmalari"
TZ = datetime.now().astimezone().tzinfo  # yerel saat (Türkiye)


def ts(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(TZ)
    except Exception:
        return None


def render_content(content, max_tool=1500):
    if isinstance(content, str):
        return content
    parts = []
    for b in content or []:
        t = b.get("type")
        if t == "text":
            parts.append(b.get("text", ""))
        elif t == "thinking":
            continue  # modelin iç düşünmesi rapora alınmaz
        elif t == "tool_use":
            inp = json.dumps(b.get("input", {}), ensure_ascii=False)
            parts.append(f"**[Araç: {b.get('name')}]** `{inp[:max_tool]}`")
        elif t == "tool_result":
            c = b.get("content")
            if isinstance(c, list):
                c = "\n".join(x.get("text", "") for x in c if isinstance(x, dict))
            c = str(c or "")
            if len(c) > max_tool:
                c = c[:max_tool] + f"\n… ({len(c) - max_tool} karakter kısaltıldı)"
            parts.append(f"<details><summary>Araç çıktısı</summary>\n\n```\n{c}\n```\n</details>")
        elif t == "image":
            parts.append("*[görsel]*")
    return "\n\n".join(p for p in parts if p.strip())


def role_of(r):
    """Mesajı kimin yazdığı. Arka plan bildirimleri, otomatik özetler ve beceri metinleri "user" türünde
    kaydedilir ama kullanıcı yazmamıştır, bu yüzden ayrı etiketlenir."""
    if r["type"] == "assistant":
        return "Claude"
    c = r["message"].get("content")
    if isinstance(c, list) and c and all(b.get("type") == "tool_result" for b in c):
        return "Araç sonucu"
    kind = (r.get("origin") or {}).get("kind")
    if r.get("isMeta") or r.get("isCompactSummary") or kind not in (None, "human"):
        return "Sistem (otomatik)"
    return "Kullanıcı"


def export(path, source):
    rows = []
    for line in path.open(encoding="utf-8"):
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    msgs = [r for r in rows if r.get("type") in ("user", "assistant") and r.get("message")]
    if not msgs:
        return None
    msgs.sort(key=lambda r: r.get("timestamp") or "")
    first = next((ts(r["timestamp"]) for r in msgs if r.get("timestamp")), None)
    last = next((ts(r["timestamp"]) for r in reversed(msgs) if r.get("timestamp")), None)
    day = (first or datetime.now(TZ)).strftime("%Y-%m-%d")
    sid = path.stem[:8]
    out = OUT / f"{day}_{source}_{sid}.md"
    lines = [f"# YZ konuşması — {source}", "",
             f"- Araç: Claude Code ({source})",
             f"- Oturum: `{path.stem}`",
             f"- Başlangıç: {first:%Y-%m-%d %H:%M:%S %Z}" if first else "- Başlangıç: ?",
             f"- Bitiş: {last:%Y-%m-%d %H:%M:%S %Z}" if last else "- Bitiş: ?", "", "---", ""]
    for r in msgs:
        m = r["message"]
        role = role_of(r)
        body = render_content(m.get("content"))
        if not body.strip():
            continue
        t = ts(r.get("timestamp", "")) if r.get("timestamp") else None
        lines.append(f"### [{t:%Y-%m-%d %H:%M:%S}] {role}" if t else f"### {role}")
        lines.append("")
        lines.append(body)
        lines.append("")
    OUT.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="ubuntu-claude-code")
    ap.add_argument("--projects-dir", default=str(Path.home() / ".claude" / "projects"))
    ap.add_argument("--all", action="store_true", help="bu repoya ait olmayan oturumları da al")
    args = ap.parse_args()
    base = Path(args.projects_dir).expanduser()
    # Claude Code klasör adını yoldaki / ve . karakterlerini - yaparak üretir
    key = re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    dirs = [d for d in base.iterdir() if d.is_dir() and (args.all or d.name == key or ROOT.name in d.name)]
    if not dirs:
        print(f"Oturum klasörü bulunamadı ({base}). Mevcutlar:")
        for d in sorted(base.iterdir()):
            print("  ", d.name)
        print("Doğru klasörü görüyorsan --all ile çalıştır.")
        return
    n = 0
    for d in dirs:
        for f in sorted(d.glob("*.jsonl")):
            o = export(f, args.source)
            if o:
                n += 1
                print(f"[yazıldı] {o.relative_to(ROOT)}")
    print(f"{n} oturum kaydedildi → {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
