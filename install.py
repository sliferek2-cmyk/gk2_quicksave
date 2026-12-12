"""Local installation of an exact-version GK2 DLL patch.

Uses the existing build.py without modifying its validation. Nothing is
downloaded. A verified backup and explicit confirmation are required.
"""
import argparse
import csv
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
REL_DLL = Path("GraveyardKeeper2_Data") / "Managed" / "Assembly-CSharp.dll"
HASHES = {
    "original": "bebea4deae1e879bb3ff5231acb9ffb81c16a750972a76d51f6511ea3ffac116",
    "water": "c6b80d04085261fc2ba9f59b8fbac6589e959a643780fa8a69a2c9ffdfba277b",
    "q1": "0c66f30b06cb7f22e0ddfa00229dad09544355e41f65e3f62fdaffc7d454bc96",
    "q2": "778a97b34dec230876a3bab1f66108c30621ef32b50a7bb70e76e44653a4241f",
    "c1": "8bcfd0a8497782bc680ae5184ae5cd43bab0b271fc6b3f71133bfd30cbace70f",
    "c2": "7f8170ceee77ca3750aae1532a989f696742ecccb16491090dffb3f52099dfa4",
}
BY_HASH = {digest: name for name, digest in HASHES.items()}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_game(path):
    return (path / "GraveyardKeeper2.exe").is_file() and (path / REL_DLL).is_file()


def find_game(explicit=None):
    if explicit is not None:
        candidate = explicit.resolve()
        if not is_game(candidate):
            raise RuntimeError("Podana sciezka nie jest katalogiem gry.")
        return candidate
    for candidate in (ROOT, *ROOT.parents):
        if is_game(candidate):
            return candidate
    raise RuntimeError(
        "Wypakuj caly ZIP do folderu mody w katalogu gry albo przeciagnij "
        "folder gry na Zbuduj-i-zainstaluj.cmd."
    )


def ensure_closed():
    result = subprocess.run(
        ["tasklist", "/FO", "CSV", "/NH"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    )
    text = result.stdout.decode("utf-8", errors="replace")
    names = {row[0].lower() for row in csv.reader(io.StringIO(text)) if row}
    if not names or not any(name.endswith(".exe") for name in names):
        raise RuntimeError("Nie mozna sprawdzic uruchomionych procesow.")
    if names & {"graveyardkeeper2.exe", "galaxyclient.exe"}:
        raise RuntimeError("Zamknij gre oraz GOG Galaxy (takze w zasobniku).")


def choose_plan(mode, state):
    # Return (input variant, output variant), or None if already installed.
    # No unknown DLL is ever used or replaced; a standalone build may not
    # silently remove another known patch.
    if mode == "water":
        if state in ("water", "c1", "c2"):
            return None
        return state, {"original": "water", "q1": "c1", "q2": "c2"}[state]
    if mode == "quicksave":
        if state in ("q2", "c2"):
            return None
        if state in ("water", "c1"):
            raise RuntimeError(
                "Water Fix jest juz zainstalowany. Uzyj projektu gk2_fixes "
                "(QuickSave v2 + Water Fix), aby nie usunac poprawki wody."
            )
        return "original", "q2"
    if mode == "combined":
        return None if state == "c2" else ("original", "c2")
    raise ValueError("Unknown mode")


def backup_path(game, digest):
    return game / "mody" / "_kopie_dll" / digest / "Assembly-CSharp.dll"


def keep_backup(game, data):
    digest = hashlib.sha256(data).hexdigest()
    dest = backup_path(game, digest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if sha(dest) != digest:
            raise RuntimeError("Niezgodna istniejaca kopia DLL: " + str(dest))
    else:
        with dest.open("xb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if sha(dest) != digest:
            raise RuntimeError("Nie udalo sie zweryfikowac kopii DLL.")
    print("Kopia DLL:", dest)
    return dest


def find_original(game, current):
    digest = HASHES["original"]
    candidates = (
        current,
        backup_path(game, digest),
        current.with_name("Assembly-CSharp.dll.original"),
        current.with_name("Assembly-CSharp.original.dll"),
        ROOT / "input" / "Assembly-CSharp.dll",
    )
    for candidate in candidates:
        if candidate.is_file() and sha(candidate) == digest:
            return candidate
    raise RuntimeError(
        "Brak oryginalnego DLL dla wymaganej kompilacji GOG. "
        "Umiesc w input/Assembly-CSharp.dll kopie oryginalu, "
        "nie zmodyfikowany plik. Nie nadpisano gry."
    )


def install(mode, explicit):
    if os.name != "nt":
        raise RuntimeError("Instalator jest przeznaczony dla Windows.")
    if not __debug__:
        raise RuntimeError("Nie uruchamiaj Pythona z -O.")
    game = find_game(explicit)
    current = game / REL_DLL
    print("Katalog gry:", game)
    ensure_closed()
    old_data = current.read_bytes()
    old_sha = hashlib.sha256(old_data).hexdigest()
    state = BY_HASH.get(old_sha)
    if state is None:
        raise RuntimeError("Nieznany SHA-256 gry: " + old_sha + ". Nie nadpisano DLL.")
    plan = choose_plan(mode, state)
    if plan is None:
        print("Wymagana poprawka jest juz obecna. Nie zmieniono DLL.")
        return
    input_state, output_state = plan
    source = find_original(game, current) if input_state == "original" else current
    source_data = source.read_bytes()
    if hashlib.sha256(source_data).hexdigest() != HASHES[input_state]:
        raise RuntimeError("Zrodlo zmienilo sie lub ma zly SHA-256.")

    print("Wariant:", state, "->", output_state)
    print("Przed instalacja zrob pelny backup gry i zapisow (gk2_backupzip).")
    if input("Czy masz kopie i chcesz zainstalowac poprawke? [TAK/NIE]: ").strip().upper() != "TAK":
        print("Anulowano. Nie zmieniono DLL.")
        return

    # Preserve the exact current DLL and the original/source, without
    # replacing any backup from a previous installation.
    ensure_closed()
    if sha(current) != old_sha:
        raise RuntimeError("DLL gry zmienil sie podczas przygotowania.")
    keep_backup(game, old_data)
    verified_input = keep_backup(game, source_data)

    # The existing generator insists on a new output file. A fresh staging
    # directory allows repeated runs without deleting earlier builds.
    with tempfile.TemporaryDirectory(prefix="gk2-install-") as tmp:
        output = Path(tmp) / "Assembly-CSharp.dll"
        command = [sys.executable, str(ROOT / "build.py"), str(verified_input), "--out", str(output)]
        if mode in ("quicksave", "combined"):
            command += ["--variant", "v2"]
        env = dict(os.environ)
        env.pop("PYTHONOPTIMIZE", None)
        subprocess.run(command, cwd=str(ROOT), env=env, check=True)
        if sha(output) != HASHES[output_state]:
            raise RuntimeError("Nieoczekiwany SHA-256 wygenerowanego DLL.")
        new_data = output.read_bytes()

        # Stage beside the real DLL and atomically replace it only after
        # validation. A failed build never touches the current library.
        fd, temp_name = tempfile.mkstemp(prefix=".gk2-install-", suffix=".tmp", dir=str(current.parent))
        staged = Path(temp_name)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(new_data)
                handle.flush()
                os.fsync(handle.fileno())
            if sha(staged) != HASHES[output_state]:
                raise RuntimeError("Nieudana weryfikacja pliku do instalacji.")
            ensure_closed()
            if sha(current) != old_sha:
                raise RuntimeError("DLL gry zmienil sie podczas budowania.")
            os.replace(str(staged), str(current))
            if sha(current) != HASHES[output_state]:
                raise RuntimeError("Nieudana koncowa weryfikacja. Przywroc zweryfikowana kopie DLL.")
        finally:
            if staged.exists():
                staged.unlink()
    print("SUKCES. Zainstalowano:", output_state)
    print("SHA-256:", HASHES[output_state])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True, choices=("water", "quicksave", "combined"))
    parser.add_argument("game", nargs="?", type=Path, help="Opcjonalny katalog gry")
    args = parser.parse_args()
    try:
        install(args.mode, args.game)
        return 0
    except (Exception, KeyboardInterrupt) as exc:
        print("BLAD:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
