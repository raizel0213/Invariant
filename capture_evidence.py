"""Package a fresh, explicitly supplied observation. Never invoke the producer."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

from evidence import VERIFIED, classify, fingerprint, load_json, require
from import_resolver import decode_sources, resolve_imports
from invariant import working_blobs


def package(root, raw, producer, capture_id, source_root=None, captured_at=None):
    data = load_json(raw)
    require(set(data)=={'rows','checks'}, 'supply only fresh rows and checks with stable rule IDs')
    blobs = working_blobs(root)
    files, errors = decode_sources(blobs)
    analysis = resolve_imports(files, source_root, errors)
    require(files and not any(i['category']=='parse error' for i in analysis['imports']),
            'select a project with readable Python sources')
    stamp = captured_at or datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    data.update(schema_version=1, captured_at=stamp, producer=producer, capture_id=capture_id,
                source_root=analysis['source_root'], fingerprint=fingerprint(blobs))
    body = json.dumps(data, allow_nan=False, indent=2)+'\n'
    result = classify(lambda:body, blobs, analysis['source_root'])
    require(result['evidence'] in VERIFIED, result['reason'])
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('observations', type=Path, help='fresh JSON export with rows and checks, never an old capture')
    parser.add_argument('--producer', required=True, help='trusted producer and method')
    parser.add_argument('--capture-id', required=True)
    parser.add_argument('--captured-at', help='UTC YYYY-MM-DDTHH:MM:SSZ, defaults to packaging time')
    parser.add_argument('--source-root')
    args = parser.parse_args()
    dest = args.root/'checks.json'
    try:
        require(not dest.exists() and not dest.is_symlink(), 'checks.json exists. Archive it before capturing again.')
        require(args.observations.name != 'checks.json', 'export new observations first')
        body = package(args.root, args.observations.read_text(encoding='utf8'), args.producer,
                       args.capture_id, args.source_root, args.captured_at)
        with NamedTemporaryFile('w', dir=args.root, encoding='utf8') as stream:
            stream.write(body)
            stream.flush()
            os.link(stream.name, dest)
        print('Created', dest, '· run invariant.py --strict to check outcomes')
    except (OSError, ValueError, TypeError, RecursionError, ArithmeticError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
