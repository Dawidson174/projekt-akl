"""Pobranie repozytorium GitHub w konkretnym commicie razem z submodułami (rekurencyjnie) jako paczek .tar.gz.

    python3 fetch_github_tree.py ArduPilot/ardupilot <pełny_sha> <katalog_docelowy> [--tarball PLIK]

Zamiast `git clone`, gdy łącze zrywa długie transfery protokołu gita (curl 92 / early EOF), a zwykłe HTTPS działa.
Wersje submodułów: wpisy "submodule" z GitHub API (contents?ref=<sha>), adresy z .gitmodules. Każde pobranie
z ponowieniami. Wynik: drzewo jak po `git clone --recursive` + `git checkout <sha>`, bez historii.
"""
from __future__ import annotations

import configparser
import io
import json
import re
import shutil
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

UA = {"User-Agent": "fetch-github-tree"}


def get(url: str, tries: int = 6) -> bytes:
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as e:
            print(f"  ponowienie {i + 1}/{tries}: {url} ({e})", flush=True)
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"nie udało się pobrać {url}")


def extract(data: bytes, dest: Path):
    """Rozpakowanie paczki codeload (jeden katalog główny repo-sha/) do dest."""
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        for m in tf.getmembers():
            parts = m.name.split("/", 1)
            if len(parts) < 2 or not parts[1]:
                continue
            m.name = parts[1]
            tf.extract(m, dest, set_attrs=True)


def repo_of(url: str) -> str | None:
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(\.git)?/?$", url.strip())
    return m.group(1) if m else None


def fetch(repo: str, sha: str, dest: Path, tarball: Path | None = None, depth: int = 0):
    ind = "  " * depth
    print(f"{ind}{repo}@{sha[:8]} -> {dest}", flush=True)
    data = tarball.read_bytes() if tarball else get(f"https://codeload.github.com/{repo}/tar.gz/{sha}")
    if dest.exists() and any(dest.iterdir()):
        shutil.rmtree(dest)
    extract(data, dest)
    gm = dest / ".gitmodules"
    if not gm.exists():
        return
    cp = configparser.ConfigParser()
    # wcięcia w .gitmodules bywają spacjami: configparser czytałby je jako kontynuację poprzedniej wartości
    cp.read_string("\n".join(l.strip() for l in gm.read_text(encoding="utf-8").splitlines()))
    for sec in cp.sections():
        path, url = cp[sec].get("path"), cp[sec].get("url")
        sub_repo = repo_of(url or "")
        if not path or not sub_repo:
            print(f"{ind}  pominięty submoduł {sec} ({url})", flush=True)
            continue
        info = json.loads(get(f"https://api.github.com/repos/{repo}/contents/{path}?ref={sha}"))
        if not isinstance(info, dict) or info.get("type") != "submodule":
            print(f"{ind}  {path}: brak wpisu submodułu w commicie - pomijam", flush=True)
            continue
        fetch(sub_repo, info["sha"], dest / path, None, depth + 1)


def main():
    a = sys.argv[1:]
    tb = None
    if "--tarball" in a:
        i = a.index("--tarball")
        tb = Path(a[i + 1])
        del a[i:i + 2]
    repo, sha, dest = a
    fetch(repo, sha, Path(dest).expanduser().resolve(), tb)
    print("gotowe", flush=True)


if __name__ == "__main__":
    main()
