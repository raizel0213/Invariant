"""Validate supplied observations, match source bytes and compare adjacent verdicts."""
from collections import Counter
from datetime import datetime
from decimal import Decimal, localcontext, Inexact
from hashlib import sha256
import json
from pathlib import PurePosixPath
from import_resolver import included
import re

PASS, FAIL = 'Verified pass', 'Verified failure'
VERIFIED = (PASS, FAIL)


def number(v):
    if type(v) not in (int, float) or not Decimal(str(v)).is_finite():
        raise ValueError("finite number required")
    return Decimal(str(v))


def evaluate(data, versioned=False):
    rows = data['rows']
    if not isinstance(rows, list) or not rows or not data['checks']:
        raise ValueError("empty capture")
    results = []
    for spec in data['checks']:
        rule = spec['rule']
        field = spec.get('field')
        note = []
        if rule == 'filter':
            keys = [r['id'] for r in rows]
            if len(set(keys)) != len(keys) or not all(isinstance(k, str) for k in keys):
                raise ValueError("filter requires unique string IDs")
            def matches(r):
                if not all((not versioned or isinstance(r[k], bool) == isinstance(v, bool)) and r[k] == v for k, v in spec['where'].items()):
                    return False
                if 'below' in spec:
                    a, b = spec['below']
                    return number(r[a]) < number(r[b])
                return True
            expected = [r['id'] for r in rows if matches(r)]
            actual = spec['actual']
            if not isinstance(actual, list) or not all(isinstance(i, str) for i in actual):
                raise ValueError("actual must contain string IDs")
            for title, left, right in [('Unexpected', actual, expected), ('Missing', expected, actual)]:
                delta = list((Counter(left)-Counter(right)).elements())
                if delta:
                    note.append(title + ' · ' + ', '.join(delta))
            x, y = len(expected), len(actual)
        elif rule == 'sum':
            fields = spec['fields']
            if not fields:
                raise ValueError("missing fields")
            total = Decimal(0)
            for row in rows:
                product = Decimal(1)
                for k in fields:
                    product *= number(row[k])
                total += product
            x, y = str(total), str(number(spec['actual']))
            if total != Decimal(y):
                note.append('Captured total differs from the sum of row products.')
        elif rule in ('unique', 'range'):
            if rule == 'unique':
                key = lambda r: (isinstance(r[field], bool), r[field]) if versioned else r[field]
                repeats = {k for k, n in Counter(map(key, rows)).items() if n > 1}
                bad = list(dict.fromkeys(str(r[field]) for r in rows if key(r) in repeats))
                if versioned and repeats:
                    note.append('Repeated key rows · ' + ', '.join(r['id'] for r in rows if key(r) in repeats))
            else:
                if not {'min','max'}.intersection(spec):
                    raise ValueError("range requires min or max")
                bad = [str(r.get('id', i)) for i, r in enumerate(rows)
                       if ('min' in spec and number(r[field]) < number(spec['min']))
                       or ('max' in spec and number(r[field]) > number(spec['max']))]
            x, y = 0, len(repeats) if rule == 'unique' else len(bad)
            if bad:
                note.append('Violations · ' + ', '.join(bad))
        else:
            raise ValueError('unknown rule ' + str(rule))
        results.append(dict(name=spec['name'], module=spec['module'], rule=rule,
                            expected=x, actual=y, notes=note, ok=not note, spec=spec))
    return results


def fingerprint(blobs):
    digest = sha256()
    files = {}
    for path, content in sorted(blobs.items()):
        for part in (path.encode('utf8'), content):
            digest.update(len(part).to_bytes(8, 'big'))
            digest.update(part)
        files[path] = sha256(content).hexdigest()
    return dict(algorithm='sha256', digest=digest.hexdigest(), files=files)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value, label):
    require(isinstance(value, str) and value.strip() and value.isprintable(),
            f'{label} requires nonempty printable text')
    return value


def unique_fields(pairs):
    result = {}
    for k,v in pairs:
        require(k not in result, f'duplicate JSON field {k}')
        result[k] = v
    return result


def decimal_value(raw):
    value = float(raw)
    require(number(value) == Decimal(raw), 'numeric precision loss')
    return value


def load_json(raw):
    data = json.loads(raw, object_pairs_hook=unique_fields, parse_float=decimal_value)
    json.dumps(data, allow_nan=False, ensure_ascii=False).encode('utf8')
    require(isinstance(data, dict), 'expected a JSON object')
    return data


def numeric(value):
    d = number(value)
    require(abs(d) <= 9007199254740991 and d.as_tuple().exponent >= -12,
            'number outside safe range or more than 12 decimal places')
    return d


def scalar(v):
    if type(v) not in (bool, str):
        numeric(v)


def validate_rules(data, paths):
    ids = set()
    for row in data['rows']:
        rid = text(row['id'], 'row id')
        require(rid not in ids, f'duplicate row id {rid}')
        ids.add(rid)
        for k,v in row.items():
            text(k, 'column')
            scalar(v)
    rules = set()
    for spec in data['checks']:
        key = text(spec['id'], 'rule id')
        require(key not in rules, f'duplicate rule id {key}')
        rules.add(key)
        text(spec['name'], 'rule name')
        require(text(spec['module'], 'module') in paths, f'{key}: unknown check module {spec["module"]}')
        kind = spec['rule']
        allowed = {'filter': {'where','below','actual'}, 'sum': {'fields','actual'},
                   'range': {'field','min','max'}, 'unique': {'field'}}
        require(kind in allowed, f'{key}: unknown rule')
        extra = spec.keys() - allowed[kind] - {'name','module','id','rule'}
        require(not extra, f'{key}: unexpected fields {sorted(extra)}')

        def column(name, numeric_only=False):
            text(name, 'field')
            for row in data['rows']:
                require(name in row, f'{key}: missing {name} in row {row["id"]}')
                if numeric_only:
                    numeric(row[name])

        if kind == 'filter':
            require(isinstance(spec['where'], dict), f'{key}: where must be an object')
            for k,v in spec['where'].items():
                column(k)
                scalar(v)
            if 'below' in spec:
                pair = spec['below']
                require(isinstance(pair,list) and len(pair)==2, f'{key}: below needs two columns')
                for k in pair:
                    column(k, True)
            require(isinstance(spec['actual'],list), f'{key}: actual must be a list')
            for rid in spec['actual']:
                text(rid,'observed id')
        elif kind == 'sum':
            fields = spec['fields']
            require(isinstance(fields,list) and 1 <= len(fields) <= 32, f'{key}: expected 1–32 fields')
            for k in fields:
                column(k, True)
            numeric(spec['actual'])
        else:
            column(spec['field'], kind == 'range')
            if kind == 'range':
                bounds = {k:numeric(spec[k]) for k in ('min','max') if k in spec}
                require(bounds and (len(bounds)==1 or bounds['min'] <= bounds['max']),
                        f'{key}: missing or inverted range')


def validate_capture(data):
    allowed = {'schema_version','capture_id','producer','captured_at','source_root',
               'fingerprint','checks','rows','revision'}
    require(type(data['schema_version']) is int and data['schema_version']==1, 'unsupported schema_version')
    require(data.keys() <= allowed, 'unknown capture fields')
    for k in ('producer','capture_id','captured_at','source_root'):
        text(data[k], k)
    if 'revision' in data:
        text(data['revision'], 'revision')
    stamp = data['captured_at']
    fmt = '%Y-%m-%dT%H:%M:%SZ'
    require(datetime.strptime(stamp, fmt).strftime(fmt)==stamp, 'expected UTC YYYY-MM-DDTHH:MM:SSZ')
    root = PurePosixPath(data['source_root'])
    require(not root.is_absolute() and '..' not in root.parts and str(root)==data['source_root'],
            'invalid source_root')
    fp = data['fingerprint']
    require(isinstance(fp,dict) and set(fp)=={'algorithm','digest','files'} and
            fp['algorithm']=='sha256', 'expected sha256 fingerprint with digest and files')
    paths = fp['files']
    require(isinstance(paths,dict) and paths, 'expected nonempty file manifest')
    for k in paths:
        path = PurePosixPath(text(k,'path'))
        require(not path.is_absolute() and '..' not in path.parts and path.as_posix()==k and
                included(k), 'invalid source path')
    require(not root.parts or any(k.startswith(str(root)+'/') for k in paths),
            'capture source_root contains no Python modules')
    for digest in [fp['digest'],*paths.values()]:
        require(isinstance(digest,str) and re.fullmatch('[0-9a-f]{64}',digest), 'invalid sha256 digest')
    validate_rules(data,paths)


def classify(read_capture, blobs, source_root):
    """A malformed capture fails as a unit. Keep unverified comparisons separate."""
    empty = dict(rows=[], results=[], meta={}, evaluated=0)
    try:
        raw = read_capture()
        if raw is None:
            return dict(evidence='Missing',reason='No checks.json at the source root.',**empty)
        data = load_json(raw)
        for key in ('rows','checks'):
            require(isinstance(data[key],list) and data[key] and all(isinstance(v,dict) for v in data[key]),
                    f'{key} must be a nonempty list of objects')
        meta = {}
        legacy = 'schema_version' not in data
        if legacy:
            require(set(data)=={'rows','checks'} and not any('id' in c for c in data['checks']),
                    'missing schema_version for versioned capture')
            for c in data['checks']:
                require(c['module'] in blobs, 'unknown check module '+str(c['module']))
                text(c['name'],'name')
            state = 'Legacy unverified'
            reason = 'Unversioned observations. Source freshness unknown. Capture again with v1.'
        else:
            validate_capture(data)
            saved = data['fingerprint']
            current = fingerprint(blobs)
            a,b = saved['files'],current['files']
            differences = [f"{'Added' if p not in a else 'Removed' if p not in b else 'Modified'} · {p}"
                           for p in sorted(a.keys() | b.keys()) if a.get(p)!=b.get(p)]
            require(bool(differences)==(saved['digest']!=current['digest']),
                    'fingerprint digest and file manifest disagree')
            if data['source_root'] != source_root:
                differences.insert(0, f"Import root {data['source_root']} → {source_root}")
            meta = {k:v for k,v in data.items() if k not in ('rows','checks','fingerprint')}
            meta.update(saved=saved['digest'], current=current['digest'], differences=differences)
            state = 'Stale' if differences else PASS
            reason = ('Source mismatch. Capture again. ' + ', '.join(differences) if differences
                      else 'Source matched. Producer and external inputs are unauthenticated.')
        with localcontext() as ctx:
            ctx.prec = 1024
            ctx.traps[Inexact] = True
            results = evaluate(data, not legacy)
        matched = state == PASS
        if matched and any(not r['ok'] for r in results):
            state = FAIL
        for r in results:
            r.update(id=None if legacy else r['spec']['id'],
                     status=(PASS if r['ok'] else FAIL) if matched else state)
        return dict(evidence=state,reason=reason,rows=data['rows'],results=results,meta=meta,
                    evaluated=len(results) if matched else 0)
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError, OSError, RecursionError) as error:
        detail = f'missing field {error}' if isinstance(error, KeyError) else str(error)
        return dict(evidence='Invalid', reason=f'checks.json — {detail}', **empty)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',',':'))


def definition(result):
    return canonical({k:v for k,v in result['spec'].items() if k not in ('id','name','actual')})


def compare_rules(previous, current):
    if not previous:
        return []
    def index(run):
        return {r['id']:r for r in run['results'] if r['id'] is not None}

    old,new = index(previous),index(current)
    states = {previous['evidence'], current['evidence']}
    gap = None
    if not states.issubset(VERIFIED):
        gap = ('Incompatible evidence' if states & {'Invalid','Legacy unverified'} else
               'Missing observation' if 'Missing' in states else 'Stale observation')
    inputs = [canonical({r['id']:r for r in h['rows']}) for h in (previous,current)] if not gap else []
    changes = []
    for key in dict.fromkeys([*new,*old]):
        a,b = old.get(key),new.get(key)
        flags = []
        if gap:
            kind = gap
        elif not a:
            kind = 'Introduced'
        elif not b:
            kind = 'Removed'
        else:
            if definition(a) != definition(b):
                flags.append('Definition changed')
            if inputs[0] != inputs[1]:
                flags.append('Inputs changed')
            kind = ' + '.join(flags) or {
                (True,False): 'Regression', (False,True): 'Recovered',
                (True,True): 'Continuing pass', (False,False): 'Continuing failure'
            }[a['ok'],b['ok']]
        changes.append(dict(id=key,kind=kind))
    return changes or [dict(id=None,kind=gap)]
