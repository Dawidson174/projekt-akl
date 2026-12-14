"""Skrypty .sh etap1 i etap2 a bash 3.2 (/bin/bash na macOS): statyczna kontrola konstrukcji z bash 4+
i uruchomienie każdego skryptu przez /bin/bash z --help oraz (skrypty lotów) z --dry-run i pustymi opcjami."""
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]                     # Projekt_AKL/
SCRIPTS = sorted(p for d in ("etap1", "etap2") for p in (ROOT / d).rglob("*.sh")
                 if ".venv" not in p.parts and "runs" not in p.parts and "deliverables" not in p.parts)
BASH = "/bin/bash"
FORBIDDEN = {r"declare\s+-A": "tablice asocjacyjne (bash 4+)", r"\bmapfile\b": "mapfile (bash 4+)",
             r"\breadarray\b": "readarray (bash 4+)", r"\$\{\w+,,\}": "${x,,} (bash 4+)", r"\$\{\w+\^\^\}": "${x^^} (bash 4+)",
             r"\|&": "|& (bash 4+)", r"\bcoproc\b": "coproc (bash 4+)"}
GUARDED = re.compile(r'\$\{(\w+)\[@\]\+"\$\{\1\[@\]\}"\}')
ARRAY_EXPANSION = re.compile(r'\$\{\w+\[@\]\}')


def _code(p: Path) -> str:
    return "\n".join(l for l in p.read_text().splitlines() if not l.lstrip().startswith("#"))


def test_scripts_found():
    names = {p.name for p in SCRIPTS}
    assert {"run_mission.sh", "run_scenarios.sh", "start_sitl.sh", "run_all.sh", "pack_logs.sh"} <= names


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: str(p.relative_to(ROOT)))
def test_no_bash4_constructs(script):
    code = _code(script)
    for pat, what in FORBIDDEN.items():
        assert not re.search(pat, code), f"{script.name}: {what}"
    rest = GUARDED.sub("", code)                                # rozwinięcia zabezpieczone przed pustą tablicą
    bad = ARRAY_EXPANSION.findall(rest)
    assert not bad, f"{script.name}: rozwinięcie tablicy bez zabezpieczenia przed pustą tablicą przy set -u: {bad}"


def _run(script: Path, args):
    r = subprocess.run([BASH, str(script), *args], capture_output=True, text=True, timeout=120)
    err = r.stderr
    for bad in ("unbound variable", "syntax error", "command not found", "bad substitution"):
        assert bad not in err, f"{script.name} {args}: {bad}\n{err}"
    assert r.returncode == 0, f"{script.name} {args}: kod {r.returncode}\n{r.stdout}\n{err}"
    return r


@pytest.mark.skipif(not Path(BASH).exists(), reason="brak /bin/bash")
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: str(p.relative_to(ROOT)))
def test_help_under_system_bash(script):
    r = _run(script, ["--help"])
    assert r.stdout.strip(), f"{script.name}: --help nic nie wypisał"


@pytest.mark.skipif(not Path(BASH).exists(), reason="brak /bin/bash")
@pytest.mark.parametrize("name,args", [
    ("run_mission.sh", ["--dry-run"]),                                  # puste MAP i RUNNER_ARGS
    ("run_mission.sh", ["--dry-run", "--no-sitl"]),
    ("run_mission.sh", ["--dry-run", "--map", "--speedup", "2", "--name", "x"]),
    ("run_scenarios.sh", ["--dry-run", "--no-battery", "--only", "nie_ma_takiego"]),   # pusta tablica RUNS
    ("run_scenarios.sh", ["--dry-run"]),
    ("pack_logs.sh", ["--dry-run"]),                                    # puste OUT i RUNS
])
def test_dry_run_with_empty_options(name, args):
    script = next(p for p in SCRIPTS if p.name == name)
    r = _run(script, args)
    assert "etap2." in r.stdout                                         # wypisane polecenia, nic nie uruchomione


def test_system_bash_is_old():
    """Informacyjnie: na macOS /bin/bash to 3.2 - właśnie dla niego są zabezpieczenia."""
    if not Path(BASH).exists():
        pytest.skip("brak /bin/bash")
    v = subprocess.run([BASH, "-c", "echo ${BASH_VERSINFO[0]}"], capture_output=True, text=True).stdout.strip()
    assert v.isdigit()
