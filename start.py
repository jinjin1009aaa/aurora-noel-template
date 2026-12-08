"""Download the pinned upstream revision and launch a local-only copy."""
import functools
import http.server
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import webbrowser

UPSTREAM = "https://github.com/guoshanshan520/christmas-tree.git"
REVISION = "bd50b046714aab5bbbf536a23d8eec45d4f629a0"
ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / ".local-site"
PORT = 8765


def build(source, output):
    subprocess.run(
        [sys.executable, str(ROOT / "patch.py"), str(source), str(output)],
        check=True,
    )
    for folder in ("audio", "fonts"):
        shutil.copytree(source / folder, output / folder)
    shutil.copy2(source / "favicon.png", output / "favicon.png")
    index = (source / "index.html").read_text(encoding="utf-8")
    root = index.index('<div id="root"></div>')
    head = index.index("    <script>")
    module = index.index('    <script type="module"')
    html = index[:head] + index[module:root] + '<div id="root"></div>\n</body>\n</html>\n'
    policy = '<meta http-equiv="Content-Security-Policy" content="connect-src \'self\' blob: data:">'
    html = html.replace("<head>", "<head>" + policy, 1)
    (output / "index.html").write_text(html, encoding="utf-8")


def prepare(source=None):
    if RUNTIME.exists():
        return
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        staging = Path(directory)
        if source is None:
            source = staging / "upstream"
            subprocess.run(["git", "init", "-q", str(source)], check=True)
            subprocess.run(
                ["git", "-C", str(source), "fetch", "-q", "--depth", "1", UPSTREAM, REVISION],
                check=True,
            )
            subprocess.run(["git", "-C", str(source), "checkout", "-q", "--detach", "FETCH_HEAD"], check=True)
        output = staging / "site"
        build(source, output)
        os.replace(output, RUNTIME)


def run():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=RUNTIME)
    with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler) as server:
        url = f"http://127.0.0.1:{PORT}/"
        print(f"极光圣诞已启动：{url}。关闭此窗口可停止。", flush=True)
        threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    try:
        prepare(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None)
        run()
    except (OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"启动失败：{error}") from error
