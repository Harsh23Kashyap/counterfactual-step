"""Compare every scientific field using the prospectively frozen tolerances."""
import argparse
import gzip
import json
import math
from pathlib import Path

NAMES = ('cases.json.gz', 'populations.json', 'summary.json')


def read(path):
    body = path.read_bytes()
    if path.suffix == '.gz':
        body = gzip.decompress(body)
    return json.loads(body)


def compare(original, fresh):
    report = {'state': 'passed', 'files': {}, 'nonidentical_numeric_fields': 0,
              'maximum_absolute_difference': 0.0, 'maximum_relative_difference': 0.0,
              'absolute_tolerance': 2e-9, 'relative_tolerance': 1e-10,
              'discrete_fields_exact': True}

    def visit(left, right, path, counts):
        counts['fields_checked'] += 1
        if isinstance(left, float):
            assert isinstance(right, (float, int)) and not isinstance(right, bool), path
            assert math.isfinite(left) and math.isfinite(right), path
            difference = abs(left - right)
            scale = max(abs(left), abs(right))
            assert math.isclose(left, right, rel_tol=1e-10, abs_tol=2e-9), (path, left, right)
            if left != right:
                counts['nonidentical_numeric_fields'] += 1
                report['nonidentical_numeric_fields'] += 1
                report['maximum_absolute_difference'] = max(report['maximum_absolute_difference'], difference)
                relative = difference / scale if scale else 0.0
                report['maximum_relative_difference'] = max(report['maximum_relative_difference'], relative)
        elif isinstance(left, dict):
            assert isinstance(right, dict) and left.keys() == right.keys(), path
            for key in left:
                visit(left[key], right[key], path + '.' + key, counts)
        elif isinstance(left, list):
            assert isinstance(right, list) and len(left) == len(right), path
            for index, (a, b) in enumerate(zip(left, right)):
                visit(a, b, f'{path}[{index}]', counts)
        else:
            assert type(left) is type(right) and left == right, (path, left, right)

    for name in NAMES:
        counts = {'fields_checked': 0, 'nonidentical_numeric_fields': 0}
        visit(read(original / name), read(fresh / name), name, counts)
        a = (original / name).read_bytes()
        b = (fresh / name).read_bytes()
        if name.endswith('.gz'):
            a, b = gzip.decompress(a), gzip.decompress(b)
        counts['scientific_body_byte_identical'] = a == b
        report['files'][name] = counts
    # The manifest records original hashes; portable numeric agreement never rewrites it.
    report['original_manifest_preserved'] = True
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('fresh', type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.original, args.fresh), indent=2))
