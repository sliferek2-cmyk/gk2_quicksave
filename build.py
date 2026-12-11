"""Generate and verify a local patch without distributing game binaries."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
ORIGINAL_SHA256 = 'bebea4deae1e879bb3ff5231acb9ffb81c16a750972a76d51f6511ea3ffac116'

EXPECTED = {
    'v1': '0c66f30b06cb7f22e0ddfa00229dad09544355e41f65e3f62fdaffc7d454bc96',
    'v2': '778a97b34dec230876a3bab1f66108c30621ef32b50a7bb70e76e44653a4241f',
}
SCRIPTS = {
    'v1': ('gk2_make_quicksave.py', 'gk2_verify_quicksave.py'),
    'v2': ('gk2_quicksave_v2.py', 'gk2_verify_v2.py'),
}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original', type=Path, help='Untouched Assembly-CSharp.dll from build 1.013.6.4038afd58a')
    p.add_argument('--variant', choices=EXPECTED, default='v2')
    p.add_argument('--out', type=Path, default=None, help='New output file, never overwrites an existing file')
    args = p.parse_args()
    if not __debug__:
        p.error('Do not disable assertions with -O')
    original = args.original.resolve()
    out = (args.out or ROOT / 'build' / args.variant / 'Assembly-CSharp.dll').resolve()
    if out == original or out.exists():
        p.error('Output must be a new file, not the original DLL or an existing file.')
    data = original.read_bytes()
    if hashlib.sha256(data).hexdigest() != ORIGINAL_SHA256:
        p.error('Wrong DLL hash. Use the original unmodified DLL for this exact build.')
    with tempfile.TemporaryDirectory(prefix='gk2-build-') as td:
        tmp = Path(td) / 'Assembly-CSharp.dll'
        env = dict(os.environ, GK2_ORIGINAL_DLL=str(original), GK2_PATCHED_DLL=str(tmp))
        env.pop('PYTHONOPTIMIZE', None)
        for script in SCRIPTS[args.variant]:
            subprocess.run([sys.executable, str(ROOT/'src'/script)], env=env, check=True)
        result = tmp.read_bytes()
        digest = hashlib.sha256(result).hexdigest()
        if digest != EXPECTED[args.variant]:
            raise RuntimeError(f'Unexpected patched hash: {digest}')
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open('xb') as f:
            f.write(result)
    print(f'PASS {args.variant}: {digest}\nOutput: {out}')

if __name__ == '__main__':
    main()
