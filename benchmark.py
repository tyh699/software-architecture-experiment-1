"""Reproduce KWIC performance measurements on Windows (not a unit test)."""
import csv
import hashlib
import json
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sha256(path):
    result = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            result.update(chunk)
    return result.hexdigest()


def worker(arch, source, output):
    import psutil
    from kwic import pipe, shared
    start = time.perf_counter()
    with open(source, encoding='utf-8') as stream:
        with open(output, 'w', encoding='utf-8', newline='\n') as sink:
            {'pipe': pipe.run, 'shared': shared.run}[arch](stream, sink)
    seconds = time.perf_counter() - start
    memory = psutil.Process().memory_info()
    if not hasattr(memory, 'peak_wset'):
        raise RuntimeError('This measurement requires Windows peak_wset')
    print(json.dumps({'seconds': seconds, 'peak_mib': memory.peak_wset / 1024**2}))


def main():
    import psutil
    million = '--million' in sys.argv
    sizes = (1000000,) if million else (100, 1000, 10000, 100000)
    repeats = 3 if million else 5
    folder = ROOT / 'evidence' / 'performance'
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix='kwic-bench-') as temp:
        temp = Path(temp)
        for count in sizes:
            source = temp / 'input.txt'
            with source.open('w', encoding='utf-8', newline='\n') as stream:
                for i in range(count):
                    stream.write(f'The architecture of system {i:06d} evolves\n')
            input_hash = sha256(source)
            for trial in range(1, repeats + 1):
                hashes = []
                order = ('pipe', 'shared') if trial % 2 else ('shared', 'pipe')
                for arch in order:
                    output = temp / f'{arch}.txt'
                    raw = subprocess.check_output(
                        [sys.executable, __file__, '--worker', arch, str(source), str(output)],
                        cwd=ROOT, text=True)
                    output_hash = sha256(output)
                    row = {'lines': count, 'arch': arch, 'trial': trial,
                           **json.loads(raw), 'input_sha256': input_hash,
                           'output_sha256': output_hash}
                    rows.append(row)
                    hashes.append(output_hash)
                    print(count, arch, trial, row['seconds'], row['peak_mib'], flush=True)
                assert hashes[0] == hashes[1], 'Architecture outputs differ'
    prefix = 'million' if million else 'four-sizes'
    with (folder / f'{prefix}-raw.csv').open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    summary = []
    for count in sizes:
        for arch in ('pipe', 'shared'):
            group = [r for r in rows if r['lines'] == count and r['arch'] == arch]
            summary.append({'lines': count, 'arch': arch, **{
                key: statistics.median(r[key] for r in group)
                for key in ('seconds', 'peak_mib')}})
    (folder / f'{prefix}-summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    environment = {
        'recorded_at': time.strftime('%Y-%m-%d %H:%M:%S %z'),
        'python': sys.version, 'system': platform.platform(), 'cpu': platform.processor(),
        'psutil': psutil.__version__, 'repeats': repeats,
        'mode': 'changed working tree, unique=False; file input',
        'timer': 'opening/closing files and processing; excludes process startup/imports',
        'memory': 'Windows process lifetime peak_wset; includes interpreter/imports',
        'input': '6 words per line: The architecture of system {i:06d} evolves; i=0..N-1',
        'source_sha256': {str(p.relative_to(ROOT)): sha256(p) for p in sorted((ROOT / 'kwic').glob('*.py'))},
    }
    (folder / f'{prefix}-environment.json').write_text(json.dumps(environment, indent=2), encoding='utf-8')
    if not million:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        for arch in ('pipe', 'shared'):
            group = [r for r in summary if r['arch'] == arch]
            for ax, key, label in zip(axes, ('seconds', 'peak_mib'), ('Elapsed seconds', 'Peak working set (MiB)')):
                ax.plot([r['lines'] for r in group], [r[key] for r in group], 'o-', label=arch)
                ax.set(xscale='log', yscale='log', xlabel='Input lines', ylabel=label)
                ax.legend()
                ax.grid(True, alpha=.25)
        fig.tight_layout()
        fig.savefig(folder / 'comparison.png', dpi=180)
        plt.close(fig)


if __name__ == '__main__':
    if '--worker' in sys.argv:
        worker(*sys.argv[2:])
    else:
        main()
