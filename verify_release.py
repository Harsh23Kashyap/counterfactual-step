"""Verify sealed science, every independent integral, fresh execution and the site."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from compare_science import compare

ROOT = Path(__file__).resolve().parent
SOURCE_NAMES = ('study.py', 'local_update.py', 'gaussian_risk.py', 'reference_quadrature.py')


def run(command, cwd=ROOT, **kwargs):
    return subprocess.run(command, cwd=cwd, check=True, **kwargs)


def main():
    for manifest_name in ('SCIENTIFIC_SEAL.json', 'WEBSITE_RELEASE.json'):
        for name, digest in json.loads((ROOT / manifest_name).read_text()).items():
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, (manifest_name, name)
    execution = json.loads((ROOT / 'results/execution.json').read_text())
    for name, digest in execution['source_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    retained = json.loads((ROOT / 'independent-check.json').read_text())
    assert retained['state'] == 'passed' and retained['cases'] == 4614
    assert retained['population_groups'] == 90 and retained['whole_line_reference_pairs'] == 12424
    # This reruns the whole-line oracle, not just a hash check or selected sample.
    with tempfile.TemporaryFile(mode='w+') as output:
        run([sys.executable, '-u', 'check_results.py'], stdout=output)
        output.seek(0)
        current = json.load(output)
    assert current['state'] == 'passed' and current['whole_line_reference_pairs'] == 12424
    assert current['cases'] == 4614 and current['population_groups'] == 90
    assert not current['guard_threshold_near_cases'], 'Unresolved guard thresholds need explicit review'
    run([sys.executable, 'build_site_data.py', '--check', '--release'])
    run(['node', 'check_browser_math.mjs'])
    with tempfile.TemporaryDirectory(prefix='counterfactual-step-fresh-') as directory:
        target = Path(directory)
        for name in SOURCE_NAMES + ('noiseless_control.py',):
            shutil.copyfile(ROOT / name, target / name)
        # The study records a Git identity. This temporary input attestation is
        # distinct from the preserved original execution commit.
        for command in (['git', 'init', '-q'], ['git', 'add', '.'],
                        ['git', '-c', 'user.name=Reproduction', '-c', 'user.email=reproduction@example.invalid',
                         'commit', '-qm', 'Attest fresh scientific inputs']):
            run(command, cwd=target, stdout=subprocess.DEVNULL)
        run([sys.executable, 'study.py'], cwd=target)
        report = compare(ROOT / 'results', target / 'results')
        assert report['state'] == 'passed'
        run([sys.executable, 'noiseless_control.py'], cwd=target)
        original = json.loads((ROOT / 'analysis/noiseless-control.json').read_text())
        fresh = json.loads((target / 'analysis/noiseless-control.json').read_text())
        # Archive container timestamps may differ; each audit binds its own archive.
        for result, archive in ((original, ROOT / 'results/cases.json.gz'),
                                (fresh, target / 'results/cases.json.gz')):
            assert result.pop('source_cases_archive_sha256') == hashlib.sha256(archive.read_bytes()).hexdigest()
        def numeric(a, b):
            import math
            if isinstance(a, float):
                assert isinstance(b, (float, int)) and not isinstance(b, bool)
                assert math.isfinite(a) and math.isfinite(b) and math.isclose(a, b, rel_tol=1e-10, abs_tol=2e-9)
            elif isinstance(a, dict):
                assert isinstance(b, dict) and a.keys() == b.keys()
                for key in a: numeric(a[key], b[key])
            elif isinstance(a, list):
                assert isinstance(b, list) and len(a) == len(b)
                for left, right in zip(a, b): numeric(left, right)
            else:
                assert type(a) is type(b) and a == b
        numeric(original, fresh)
        print(json.dumps({'fresh_complete_scientific_comparison': report}, indent=2))
    runtime = {str(p.relative_to(ROOT)) for p in (ROOT / 'site').rglob('*') if p.is_file()}
    assert runtime == set(json.loads((ROOT / 'WEBSITE_RELEASE.json').read_text()))
    print('PASS: complete scientific seals, all12424 independent integrals, fresh whole-cohort numeric reproduction, post-run control and complete site projection.')


if __name__ == '__main__':
    main()
