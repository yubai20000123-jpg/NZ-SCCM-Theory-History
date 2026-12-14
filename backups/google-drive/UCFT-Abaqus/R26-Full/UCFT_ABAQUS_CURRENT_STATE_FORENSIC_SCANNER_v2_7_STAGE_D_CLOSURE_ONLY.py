# -*- coding: mbcs -*-
"""
UCFT_ABAQUS_CURRENT_STATE_FORENSIC_SCANNER_v2_7_STAGE_D_CLOSURE_ONLY.py
Abaqus/CAE R2019x, Python 2.7 compatible.

Stage B preset for the three geometry baselines selected after Stage A review.
The complete v2.1 implementation is retained; only USER CONFIGURATION is preset.

Stage A: lightweight file/script/CAE inventory and optional selected-model inp export.
Stage B: selected-model direct Part/Instance nodes, elements and native geometry.
Stage C: selected-model Sets, Surfaces, BCs, Loads, Constraints and Interactions.
Stage D: selected-model connected components, coordinate stations, stiffener/PBL/
         GS/KJ/end-device candidates and geometry-hash comparisons.

The script never calls openMdb, save, saveAs or submit. Stage A creates only
uniquely named temporary Jobs for writeInput and deletes them immediately.
"""
from __future__ import print_function
from abaqus import mdb
from abaqusConstants import ANALYSIS, DEFAULT, OFF, PERCENTAGE
import os, re, sys, csv, json, gzip, math, time, zipfile, hashlib
import datetime, traceback
from collections import OrderedDict, deque

# =============================================================================
# USER CONFIGURATION
# =============================================================================
RUN_STAGE = 'D'                    # 'A', 'B', 'C', or 'D'
TARGET_MODELS = [
    'Buckle-Test-T120-0707',
    'Buckle-Test-T120-360-0707',
    'UCFT_T120_GS_EXPLICIT',
]                                  # Exact names selected for Stage D.
ALLOW_ALL_MODELS_FOR_DEEP_STAGES = False
STAGE_A_EXPORT_INPUTS = True
CREATE_STAGE_ZIP = True
ROOT_DIR = r'C:\03SCI\abaqus-UCFT test'
EXPECTED_CAE_PATH = os.path.join(ROOT_DIR, 'GS_boundary.cae')
OUTPUT_ROOT = os.path.join(ROOT_DIR, 'new temp')
LARGE_FILE_HASH_LIMIT_MB = 256
FORCE_HASH_EXTENSIONS = set(['.py', '.inp', '.cae', '.rpy', '.jnl', '.rec', '.md', '.txt', '.json'])
CSV_PROGRESS_INTERVAL = 50000
FILE_PROGRESS_INTERVAL = 100

SCHEMA_VERSION = '2.7'
COORD_PART = 'PART_LOCAL_XYZ'
COORD_ASSEMBLY = 'ASSEMBLY_GLOBAL_XYZ'
UNIT_NOTE = 'NO_UNIT_CONVERSION_APPLIED'
RELATION_REGION_ATTRS = ['region','master','slave','main','secondary','surface','controlPoint','embeddedRegion','hostRegion']
RELATION_VALUE_ATTRS = ['createStepName','suppressed','amplitude','u1','u2','u3','ur1','ur2','ur3','cf1','cf2','cf3','m1','m2','m3','magnitude','directionVector','follower','adjust','thickness','tieRotations','couplingType','interactionProperty','property','sliding','enforcement']
REGION_MEMBER_ATTRS = ['nodes','elements','vertices','edges','faces','cells','referencePoints','side1Elements','side2Elements','side12Elements','end1Elements','end2Elements','circumElements','face1Elements','face2Elements','face3Elements','face4Elements','face5Elements','face6Elements']
PBL_TOKENS = ['PBL','PIN','HOLE','PART-25','PART-27']
KJ_TOKENS = ['KJ','JIAO','DAOJIAO','HINGE','KNIFE','DB-JIAO']

try:
    text_type = unicode
except NameError:
    text_type = str

if sys.version_info[0] < 3:
    binary_type = str
    string_types = (basestring,)
else:
    binary_type = bytes
    string_types = (str, bytes)

try:
    integer_types = (int, long)
except NameError:
    integer_types = (int,)


def decode_bytes(value):
    """Convert a Windows/Abaqus byte string to Unicode explicitly."""
    if isinstance(value, text_type):
        return value

    if not isinstance(value, binary_type):
        try:
            return text_type(value)
        except Exception:
            value = repr(value)

    for encoding in ['utf-8', 'mbcs', 'gbk', 'cp936', 'latin-1']:
        try:
            return value.decode(encoding)
        except Exception:
            pass

    try:
        return value.decode('latin-1', 'replace')
    except Exception:
        return text_type('<undecodable>')


def safe_text(value):
    """Return Unicode without Python 2 implicit ASCII decoding."""
    if value is None:
        return text_type('')

    if isinstance(value, text_type):
        return value

    if isinstance(value, binary_type):
        return decode_bytes(value)

    try:
        return text_type(value)
    except Exception:
        try:
            return decode_bytes(repr(value))
        except Exception:
            return text_type('<unprintable>')


def utf8_bytes(value):
    return safe_text(value).encode('utf-8')


def now_iso():
    return datetime.datetime.now().isoformat()


def now_stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def safe_str(value):
    """
    Return a printable byte string for legacy console/API contexts.

    JSON/CSV serialization uses safe_text()/utf8_bytes().
    """
    if isinstance(value, binary_type):
        return value

    if isinstance(value, text_type):
        try:
            return value.encode('utf-8')
        except Exception:
            return repr(value)

    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<unprintable>'


def safe_getattr(obj, name, default=None):
    try:
        return getattr(obj, name)
    except Exception:
        return default


def repo_keys(repo):
    try:
        return list(repo.keys())
    except Exception:
        return []


def safe_len(value):
    """Return len(value), or zero when an Abaqus repository/sequence rejects len()."""
    try:
        return len(value)
    except Exception:
        return 0


def numeric_total(values):
    """
    Add numeric values explicitly.

    Abaqus/CAE R2019x can expose a non-built-in global named ``sum``. Passing
    a Python generator to that symbol produces:
        TypeError: found 'generator', expected a recognized type
    This helper deliberately avoids the global sum symbol.
    """
    total = 0.0

    for value in values:
        total += value

    return total


def jvalue(value, depth=0):
    """
    Convert nested values to JSON-safe Unicode structures.

    Python 2 must never call unicode(byte_string) without an explicit codec.
    """
    if depth > 10:
        return safe_text(value)

    if value is None or isinstance(value, bool):
        return value

    if isinstance(value, integer_types):
        return int(value)

    if isinstance(value, float):
        return value

    if isinstance(value, text_type):
        return value

    if isinstance(value, binary_type):
        return decode_bytes(value)

    if isinstance(value, dict):
        out = OrderedDict()

        for key in sorted(value.keys(), key=lambda item: safe_text(item)):
            out[safe_text(key)] = jvalue(value[key], depth + 1)

        return out

    if isinstance(value, (list, tuple, set)):
        return [jvalue(item, depth + 1) for item in value]

    return safe_text(value)


def normpath(path):
    return os.path.normcase(os.path.abspath(path))


def same_path(a, b):
    try:
        return normpath(a) == normpath(b)
    except Exception:
        return False


def safe_name(name):
    value = re.sub(
        u'[^A-Za-z0-9_.-]+',
        u'_',
        safe_text(name),
    ).strip(u'._')

    if not value:
        value = u'UNNAMED'

    return value[:180].encode('ascii')


def contains(text, tokens):
    upper = safe_text(text).upper()

    for token in tokens:
        if safe_text(token).upper() in upper:
            return True

    return False


def fnum(value):
    try:
        return '%.15g' % float(value)
    except Exception:
        return ''


def progress(message):
    line = u'[%s][STAGE %s] %s' % (
        datetime.datetime.now().strftime('%H:%M:%S'),
        RUN_STAGE,
        safe_text(message),
    )

    try:
        print(line)
    except Exception:
        try:
            print(line.encode('mbcs', 'replace'))
        except Exception:
            print(line.encode('utf-8', 'replace'))


def add_error(errors, scope, error):
    errors.append({'time': now_iso(), 'scope': scope, 'error': safe_str(error), 'traceback': traceback.format_exc()})


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        while True:
            chunk = stream.read(4 * 1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest().upper()


def sha256_text(text):
    if isinstance(text, text_type):
        text = text.encode('utf-8')
    digest = hashlib.sha256(); digest.update(text)
    return digest.hexdigest().upper()


def ensure_dir(path):
    if not os.path.isdir(path):
        os.makedirs(path)


def unique_paths():
    stamp = now_stamp(); index = 1
    while True:
        suffix = stamp if index == 1 else stamp + '_v%d' % index
        folder = 'UCFT_FORENSIC_V2_7_STAGE_%s_CLOSURE_ONLY_%s' % (RUN_STAGE, suffix)
        stage_dir = os.path.join(OUTPUT_ROOT, folder)
        zip_path = os.path.join(OUTPUT_ROOT, folder + '.zip')
        if not os.path.exists(stage_dir) and not os.path.exists(zip_path):
            return folder, stage_dir, zip_path
        index += 1


def write_json(path, data):
    converted = jvalue(data)
    text = json.dumps(
        converted,
        ensure_ascii=False,
        indent=2,
    )

    with open(path, 'wb') as stream:
        stream.write(utf8_bytes(text))
        stream.write(b'\n')


def write_text(path, text):
    with open(path, 'wb') as stream:
        stream.write(utf8_bytes(text))


def csv_value(value):
    if value is None:
        return ''

    if isinstance(value, float):
        return fnum(value)

    if isinstance(value, (list, tuple, set, dict)):
        value = json.dumps(
            jvalue(value),
            ensure_ascii=False,
            sort_keys=True,
        )

    return utf8_bytes(value)


def open_csv(path, headers, compressed=False):
    stream = gzip.open(path, 'wb') if compressed else open(path, 'wb')
    writer = csv.writer(stream); writer.writerow([csv_value(x) for x in headers])
    return stream, writer


def write_csv(path, headers, rows, compressed=False):
    stream, writer = open_csv(path, headers, compressed)
    try:
        for row in rows:
            writer.writerow([csv_value(row.get(h)) for h in headers])
    finally:
        stream.close()


def coordinates(obj):
    value = safe_getattr(obj, 'coordinates', None)
    if value is not None:
        try:
            return (float(value[0]), float(value[1]), float(value[2]))
        except Exception:
            pass
    value = safe_getattr(obj, 'pointOn', None)
    if value is not None:
        try:
            if len(value) == 3 and isinstance(value[0], (int, float)):
                return (float(value[0]), float(value[1]), float(value[2]))
        except Exception:
            pass
        try:
            return (float(value[0][0]), float(value[0][1]), float(value[0][2]))
        except Exception:
            pass
    value = safe_getattr(obj, 'point', None)
    if value is not None:
        try:
            return (float(value[0]), float(value[1]), float(value[2]))
        except Exception:
            pass
    return None


def centroid(points):
    if not points:
        return None

    sx = 0.0
    sy = 0.0
    sz = 0.0

    for point in points:
        sx += point[0]
        sy += point[1]
        sz += point[2]

    count = float(len(points))

    return (
        sx / count,
        sy / count,
        sz / count,
    )


def bbox(points):
    if not points:
        return None

    first = points[0]
    xmin = xmax = first[0]
    ymin = ymax = first[1]
    zmin = zmax = first[2]

    for point in points[1:]:
        if point[0] < xmin:
            xmin = point[0]
        if point[0] > xmax:
            xmax = point[0]
        if point[1] < ymin:
            ymin = point[1]
        if point[1] > ymax:
            ymax = point[1]
        if point[2] < zmin:
            zmin = point[2]
        if point[2] > zmax:
            zmax = point[2]

    return {
        'xmin': xmin,
        'xmax': xmax,
        'ymin': ymin,
        'ymax': ymax,
        'zmin': zmin,
        'zmax': zmax,
    }


def bbox_lengths(box):
    if box is None:
        return (0.0, 0.0, 0.0)
    return (box['xmax']-box['xmin'], box['ymax']-box['ymin'], box['zmax']-box['zmin'])


def bbox_center(box):
    if box is None:
        return None
    return ((box['xmin']+box['xmax'])/2.0, (box['ymin']+box['ymax'])/2.0, (box['zmin']+box['zmax'])/2.0)


def dominant_axis(box):
    lengths = bbox_lengths(box); index = lengths.index(max(lengths)) if lengths else 2
    return ('X','Y','Z')[index], lengths


def axis_index(axis):
    return {'X':0,'Y':1,'Z':2}.get(axis, 2)


def build_lookup(nodes):
    out = {}
    for index, node in enumerate(nodes):
        label = safe_getattr(node, 'label', None)
        if label is not None:
            out[label] = node
            try: out[int(label)] = node
            except Exception: pass
        out[index] = node
    return out


def element_nodes(element, lookup):
    method = safe_getattr(element, 'getNodes', None)
    if method is not None:
        try:
            values = list(method())
            if values: return values
        except Exception: pass
    out = []
    for value in safe_getattr(element, 'connectivity', []):
        if value in lookup: out.append(lookup[value])
        else:
            try:
                if int(value) in lookup: out.append(lookup[int(value)])
            except Exception: pass
    return out


def element_geometry(element, lookup):
    nodes = element_nodes(element, lookup)
    points = [coordinates(node) for node in nodes]
    points = [point for point in points if point is not None]
    return nodes, centroid(points), bbox(points)


def element_normal(element, lookup):
    nodes = element_nodes(element, lookup)
    if len(nodes) < 3: return None
    p = [coordinates(node) for node in nodes[:3]]
    if None in p: return None
    a = (p[1][0]-p[0][0], p[1][1]-p[0][1], p[1][2]-p[0][2])
    b = (p[2][0]-p[0][0], p[2][1]-p[0][1], p[2][2]-p[0][2])
    c = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    length = math.sqrt(c[0]*c[0]+c[1]*c[1]+c[2]*c[2])
    return None if length <= 0.0 else (c[0]/length, c[1]/length, c[2]/length)


def is_shell(element):
    value = safe_str(safe_getattr(element, 'type', '')).upper()
    return value.startswith('S') or value.startswith('M3D') or value.startswith('STRI')


def object_bbox(obj):
    points = [coordinates(node) for node in safe_getattr(obj, 'nodes', [])]
    return bbox([p for p in points if p is not None])


def model_bbox(model):
    points = []
    for name in repo_keys(model.rootAssembly.instances):
        for node in model.rootAssembly.instances[name].nodes:
            point = coordinates(node)
            if point is not None: points.append(point)
    for key in repo_keys(model.rootAssembly.referencePoints):
        point = coordinates(model.rootAssembly.referencePoints[key])
        if point is not None: points.append(point)
    return bbox(points)

# =============================================================================
# STATE, SELECTION, AND STAGE A
# =============================================================================

def model_counts(model):
    return OrderedDict([
        ('parts', len(repo_keys(model.parts))),
        ('instances', len(repo_keys(model.rootAssembly.instances))),
        ('steps', len(repo_keys(model.steps))),
        ('interactions', len(repo_keys(model.interactions))),
        ('constraints', len(repo_keys(model.constraints))),
        ('boundary_conditions', len(repo_keys(model.boundaryConditions))),
        ('loads', len(repo_keys(model.loads))),
        ('field_outputs', len(repo_keys(model.fieldOutputRequests))),
        ('history_outputs', len(repo_keys(model.historyOutputRequests))),
    ])


def capture_state():
    models = sorted(repo_keys(mdb.models))
    return OrderedDict([
        ('cae_path', safe_str(safe_getattr(mdb, 'pathName', ''))),
        ('model_keys', models),
        ('job_keys', sorted(repo_keys(mdb.jobs))),
        ('model_counts', OrderedDict((name, model_counts(mdb.models[name])) for name in models)),
    ])


def compare_states(before, after):
    return OrderedDict([
        ('MODEL_KEYS_UNCHANGED', before['model_keys'] == after['model_keys']),
        ('PERMANENT_JOB_KEYS_UNCHANGED', before['job_keys'] == after['job_keys']),
        ('MODEL_REPOSITORY_COUNTS_UNCHANGED', before['model_counts'] == after['model_counts']),
        ('CAE_PATH_UNCHANGED', before['cae_path'] == after['cae_path']),
    ])


def resolve_models(current):
    if RUN_STAGE == 'A' and not TARGET_MODELS:
        return list(current)
    if RUN_STAGE in ['B','C','D'] and not TARGET_MODELS:
        if ALLOW_ALL_MODELS_FOR_DEEP_STAGES:
            return list(current)
        raise RuntimeError('Stages B/C/D require exact TARGET_MODELS.')
    missing = [name for name in TARGET_MODELS if name not in current]
    if missing:
        raise RuntimeError('Missing exact TARGET_MODELS: %s\nCurrent: %s' % (missing, current))
    return list(TARGET_MODELS)


def should_hash(extension, size_bytes):
    if extension in FORCE_HASH_EXTENSIONS:
        return True, 'FORCED_EXTENSION'
    if size_bytes <= LARGE_FILE_HASH_LIMIT_MB * 1024 * 1024:
        return True, 'SIZE_WITHIN_LIMIT'
    return False, 'SKIPPED_LARGE_FILE'


def file_inventory(stage_dir):
    progress('Scanning file metadata and selective hashes...')
    records = []; count = 0
    for current_root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [name for name in dirs if not normpath(os.path.join(current_root, name)).startswith(normpath(stage_dir)+os.sep)]
        for filename in files:
            path = os.path.abspath(os.path.join(current_root, filename))
            if normpath(path).startswith(normpath(stage_dir)+os.sep):
                continue
            extension = os.path.splitext(filename)[1].lower()
            record = OrderedDict([
                ('absolute_path', path), ('relative_path', os.path.relpath(path, ROOT_DIR)),
                ('filename', filename), ('extension', extension), ('size_bytes', None),
                ('created_time', None), ('modified_time', None), ('sha256', None),
                ('hash_status', None), ('readable', False), ('error', None),
            ])
            try:
                size = os.path.getsize(path); record['size_bytes'] = size
                record['created_time'] = datetime.datetime.fromtimestamp(os.path.getctime(path)).isoformat()
                record['modified_time'] = datetime.datetime.fromtimestamp(os.path.getmtime(path)).isoformat()
                do_hash, reason = should_hash(extension, size); record['hash_status'] = reason
                if do_hash: record['sha256'] = sha256_file(path)
                record['readable'] = True
            except Exception as error:
                record['error'] = safe_str(error); record['hash_status'] = 'ERROR'
            records.append(record); count += 1
            if count % FILE_PROGRESS_INTERVAL == 0: progress('File inventory: %d files.' % count)
    records.sort(key=lambda item: normpath(item['absolute_path']))
    groups = {}
    for record in records: groups.setdefault(record['filename'].lower(), []).append(record)
    for record in records:
        group = groups[record['filename'].lower()]
        hashes = sorted(set(item['sha256'] for item in group if item['sha256']))
        record['same_basename_count'] = len(group)
        record['same_basename_hashed_copies_identical'] = len(hashes) <= 1
    return records


def read_script(path):
    data = open(path, 'rb').read()
    for encoding in ['utf-8-sig','mbcs','latin-1']:
        try: return data.decode(encoding)
        except Exception: pass
    return data.decode('latin-1','ignore')


def script_provenance(inventory):
    progress('Static-scanning Python scripts...')
    records = []
    for item in inventory:
        if item['extension'] != '.py': continue
        record = OrderedDict([
            ('path', item['absolute_path']), ('relative_path', item['relative_path']),
            ('sha256', item['sha256']), ('line_count', None), ('functions', []),
            ('constants', []), ('hardcoded_paths', []), ('model_references', []),
            ('inp_references', []), ('api_flags', OrderedDict()),
            ('normalized_sha256', None), ('role_candidates', []), ('error', None),
        ])
        try:
            text = read_script(item['absolute_path']); lower = text.lower()
            record['line_count'] = len(text.splitlines())
            record['functions'] = sorted(set(re.findall(r'^\s*def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(', text, re.M)))
            record['constants'] = sorted(set(re.findall(r'^\s*([A-Z][A-Z0-9_]{2,})\s*=', text, re.M)))
            record['hardcoded_paths'] = sorted(set(re.findall(r'([A-Za-z]:\\[^\'"\r\n]+)', text)))
            record['model_references'] = sorted(set(re.findall(r'(UCFT_[A-Za-z0-9_.-]+)', text, re.I)))
            record['inp_references'] = sorted(set(re.findall(r'([A-Za-z0-9_. -]+\.inp)', text, re.I)))
            patterns = OrderedDict([
                ('calls_openMdb', r'\bopenMdb\s*\('), ('calls_ModelFromInputFile', r'\bModelFromInputFile\s*\('),
                ('calls_mdb_Model', r'\bmdb\.Model\s*\('), ('calls_mdb_Job', r'\bmdb\.Job\s*\('),
                ('calls_JobFromInputFile', r'\bJobFromInputFile\s*\('), ('calls_writeInput', r'\bwriteInput\s*\('),
                ('calls_submit', r'\bsubmit\s*\('), ('calls_save', r'\bmdb\.save\s*\('),
                ('calls_saveAs', r'\bmdb\.saveAs\s*\('), ('calls_keyword_sync', r'\bkeywordBlock\.synchVersions\s*\('),
                ('calls_keyword_edit', r'\bkeywordBlock\.(?:insert|replace)\s*\('),
            ])
            for key, pattern in patterns.items(): record['api_flags'][key] = re.search(pattern, text, re.I) is not None
            roles = []
            if 'writeinput' in lower: roles.append('INP_GENERATOR_OR_EXPORTER')
            if 'modelfrominputfile' in lower or 'mdb.model(' in lower: roles.append('CAE_MODEL_BUILDER')
            if 'submit(' in lower: roles.append('JOB_DRIVER')
            if 'audit' in lower or 'scanner' in lower or 'manifest' in lower: roles.append('AUDIT_TOOL')
            if '*dynamic, explicit' in lower or 'dynamicexplicitstep' in lower: roles.append('EXPLICIT_RELATED')
            if '*static, riks' in lower or 'staticriksstep' in lower: roles.append('RIKS_RELATED')
            if '*buckle' in lower or 'bucklestep' in lower: roles.append('BUCKLE_RELATED')
            record['role_candidates'] = sorted(set(roles or ['UNKNOWN']))
            normalized = '\n'.join(re.sub(r'\s+', ' ', line.strip()) for line in text.splitlines() if line.strip() and not line.strip().startswith('#'))
            record['normalized_sha256'] = sha256_text(normalized)
        except Exception as error:
            record['error'] = safe_str(error)
        records.append(record)
    return records


def current_cae_summary(before):
    models = OrderedDict()
    for name in before['model_keys']:
        model = mdb.models[name]; box = model_bbox(model); axis, lengths = dominant_axis(box)
        models[name] = OrderedDict([
            ('repository_counts', model_counts(model)), ('part_names', sorted(repo_keys(model.parts))),
            ('instance_names', sorted(repo_keys(model.rootAssembly.instances))),
            ('material_names', sorted(repo_keys(model.materials))), ('section_names', sorted(repo_keys(model.sections))),
            ('step_names', sorted(repo_keys(model.steps))), ('interaction_names', sorted(repo_keys(model.interactions))),
            ('constraint_names', sorted(repo_keys(model.constraints))),
            ('boundary_condition_names', sorted(repo_keys(model.boundaryConditions))),
            ('load_names', sorted(repo_keys(model.loads))), ('global_bbox', box),
            ('dominant_axis_candidate', axis), ('model_lengths', lengths),
        ])
    jobs = OrderedDict()
    for name in before['job_keys']:
        job = mdb.jobs[name]
        jobs[name] = {'object_type':job.__class__.__name__, 'attributes':collect_attrs(job,['model','type','status','description','memory','memoryUnits','scratch','numCpus','numDomains','multiprocessingMode','resultsFormat']), 'repr':safe_str(job)}
    return {'schema_version':SCHEMA_VERSION,'cae_path':before['cae_path'],'cae_path_matches_expected':same_path(before['cae_path'],EXPECTED_CAE_PATH),'model_names':before['model_keys'],'job_names':before['job_keys'],'models':models,'jobs':jobs}


def collect_attrs(obj, names):
    out = OrderedDict()
    if obj is None: return out
    for name in names:
        try: out[name] = jvalue(getattr(obj, name))
        except Exception: pass
    return out


def parse_inp(path):
    text = open(path,'rb').read().decode('latin-1','ignore')
    counts = OrderedDict(); parts=[]; instances=[]; procedures=[]; contacts=[]; ties=[]; embedded=[]; couplings=[]; bcs=[]; loads=[]; outputs=[]; imperfections=[]; conflicts=[]; step=None
    for number, line in enumerate(text.splitlines(),1):
        s=line.strip()
        if not s.startswith('*') or s.startswith('**'): continue
        pieces=s.split(','); head=pieces[0].upper(); params={}
        for token in pieces[1:]:
            if '=' in token:
                key,value=token.split('=',1); params[key.strip().upper()]=value.strip().strip('"\'')
        counts[head]=counts.get(head,0)+1
        if head=='*PART': parts.append({'name':params.get('NAME'),'line':number})
        elif head=='*INSTANCE': instances.append({'name':params.get('NAME'),'part':params.get('PART'),'line':number})
        elif head=='*STEP': step=params.get('NAME') or 'UNNAMED_STEP'
        elif head=='*END STEP': step=None
        elif head in ['*BUCKLE','*DYNAMIC','*STATIC','*FREQUENCY']: procedures.append({'keyword':head,'header':s,'step':step,'line':number})
        elif head=='*CONTACT PAIR': contacts.append({'header':s,'interaction':params.get('INTERACTION'),'line':number})
        elif head=='*TIE': ties.append({'header':s,'line':number})
        elif head=='*EMBEDDED ELEMENT': embedded.append({'header':s,'line':number})
        elif head=='*COUPLING': couplings.append({'header':s,'line':number})
        elif head=='*BOUNDARY': bcs.append({'header':s,'step':step,'line':number})
        elif head in ['*CLOAD','*DLOAD','*DSLOAD']: loads.append({'keyword':head,'header':s,'step':step,'line':number})
        elif 'OUTPUT' in head or head in ['*NODE FILE','*EL FILE']: outputs.append({'keyword':head,'header':s,'step':step,'line':number})
        elif head=='*IMPERFECTION': imperfections.append({'header':s,'line':number})
        elif head=='*CONFLICTS': conflicts.append({'header':s,'line':number})
    return {'schema_version':SCHEMA_VERSION,'path':path,'size_bytes':os.path.getsize(path),'sha256':sha256_file(path),'keyword_counts':counts,'parts':parts,'instances':instances,'procedures':procedures,'contact_pairs':contacts,'ties':ties,'embedded_elements':embedded,'couplings':couplings,'boundaries':bcs,'loads':loads,'outputs':outputs,'imperfections':imperfections,'conflicts':conflicts}


def export_inp(model_name, output_dir, stamp, temporary_jobs):
    safe = safe_name(model_name); base='__FORENSIC_EXPORT__%s__%s' % (safe[:80],stamp); job_name=base; index=2
    while job_name in repo_keys(mdb.jobs): job_name=base+'_v%d'%index; index+=1
    result=OrderedDict([('model_name',model_name),('temporary_job_name',job_name),('attempted',True),('success',False),('inp_path',None),('sha256',None),('temporary_job_deleted',False),('error',None)])
    cwd=os.getcwd()
    try:
        os.chdir(output_dir)
        mdb.Job(name=job_name,model=model_name,type=ANALYSIS,memory=90,memoryUnits=PERCENTAGE,getMemoryFromAnalysis=True,numCpus=1,numDomains=1,multiprocessingMode=DEFAULT)
        temporary_jobs.add(job_name); mdb.jobs[job_name].writeInput(consistencyChecking=OFF)
        generated=os.path.join(output_dir,job_name+'.inp'); final=os.path.join(output_dir,safe+'.inp')
        if not os.path.isfile(generated): raise RuntimeError('writeInput produced no file: %s'%generated)
        if os.path.exists(final): raise RuntimeError('Refusing to overwrite: %s'%final)
        os.rename(generated,final); manifest=parse_inp(final); write_json(os.path.join(output_dir,safe+'_inp_manifest.json'),manifest)
        result['success']=True; result['inp_path']=final; result['sha256']=manifest['sha256']
    except Exception as error: result['error']=safe_str(error)
    finally:
        if job_name in repo_keys(mdb.jobs):
            try: del mdb.jobs[job_name]; temporary_jobs.discard(job_name); result['temporary_job_deleted']=True
            except Exception as error: result['cleanup_error']=safe_str(error)
        os.chdir(cwd)
    return result


def run_stage_a(stage_dir, selected, before, temporary_jobs):
    progress('A01.1 Reading file metadata and selective hashes...')
    inventory = file_inventory(stage_dir)

    progress('A01.2 Writing file inventory JSON...')
    write_json(
        os.path.join(stage_dir, 'A01_FILE_INVENTORY.json'),
        inventory,
    )

    progress('A01.3 Writing file inventory CSV...')
    write_csv(
        os.path.join(stage_dir, 'A01_FILE_INVENTORY.csv'),
        [
            'absolute_path',
            'relative_path',
            'filename',
            'extension',
            'size_bytes',
            'created_time',
            'modified_time',
            'sha256',
            'hash_status',
            'readable',
            'same_basename_count',
            'same_basename_hashed_copies_identical',
            'error',
        ],
        inventory,
    )

    progress('A02.1 Static-scanning Python scripts...')
    provenance = script_provenance(inventory)

    progress('A02.2 Writing script provenance JSON...')
    write_json(
        os.path.join(stage_dir, 'A02_SCRIPT_PROVENANCE.json'),
        provenance,
    )

    progress('A03.1 Reading current CAE Model/Job summary...')
    summary = current_cae_summary(before)

    progress('A03.2 Writing current CAE summary JSON...')
    write_json(
        os.path.join(stage_dir, 'A03_CURRENT_CAE_SUMMARY.json'),
        summary,
    )

    exports = OrderedDict()
    inp_dir = os.path.join(stage_dir, 'A04_EXPORTED_INP')
    ensure_dir(inp_dir)

    if STAGE_A_EXPORT_INPUTS:
        progress(
            'A04.1 Starting writeInput for %d selected Models...'
            % len(selected)
        )

        for name in selected:
            progress('A04 writeInput: %s' % safe_text(name))
            exports[name] = export_inp(
                name,
                inp_dir,
                now_stamp(),
                temporary_jobs,
            )

    progress('A04.2 Writing input export summary JSON...')
    write_json(
        os.path.join(stage_dir, 'A04_INPUT_EXPORT_SUMMARY.json'),
        exports,
    )

    progress('Stage A substeps completed.')
    return {
        'file_count': len(inventory),
        'script_count': len(provenance),
        'cae_summary': summary,
        'input_exports': exports,
    }

# =============================================================================
# STAGE B: DIRECT GEOMETRY
# =============================================================================

def native_record(model_name, part_name, kind, entity):
    point = coordinates(entity); size=None; radius=None
    method=safe_getattr(entity,'getSize',None)
    if method is not None:
        for kwargs in [{'printResults':False},{}]:
            try: size=float(method(**kwargs)); break
            except Exception: pass
    method=safe_getattr(entity,'getRadius',None)
    if method is not None:
        try: radius=float(method())
        except Exception: pass
    return {'schema_version':SCHEMA_VERSION,'model':model_name,'part':part_name,'entity_kind':kind,'entity_index':safe_getattr(entity,'index',entity_label(entity)),'point_x':point[0] if point else None,'point_y':point[1] if point else None,'point_z':point[2] if point else None,'size':size,'radius':radius,'coordinate_system':COORD_PART,'unit_assumption':UNIT_NOTE,'extraction_method':'DIRECT_CAE_NATIVE_GEOMETRY'}


def entity_label(entity):
    value=safe_getattr(entity,'label',None)
    return value if value is not None else safe_getattr(entity,'index',None)


def stage_b_model(model_name, model, model_dir):
    progress('Geometry model: %s'%model_name)
    progress('B01 Collecting Part, Instance, and native-geometry summaries...')
    parts=[]; instances=[]; native=[]
    for part_name in sorted(repo_keys(model.parts)):
        part=model.parts[part_name]; box=object_bbox(part); center=bbox_center(box)
        progress('B01 Part summary: %s / %s'%(model_name,part_name))
        native_count = 0

        for attr in ['vertices', 'edges', 'faces', 'cells']:
            native_count += safe_len(
                safe_getattr(part, attr, [])
            )
        parts.append({'schema_version':SCHEMA_VERSION,'model':model_name,'part':part_name,'dimensionality':safe_str(safe_getattr(part,'dimensionality',None)),'type':safe_str(safe_getattr(part,'type',None)),'node_count':safe_len(part.nodes),'element_count':safe_len(part.elements),'vertex_count':safe_len(safe_getattr(part,'vertices',[])),'edge_count':safe_len(safe_getattr(part,'edges',[])),'face_count':safe_len(safe_getattr(part,'faces',[])),'cell_count':safe_len(safe_getattr(part,'cells',[])),'orphan_mesh_candidate':safe_len(part.nodes)>0 and native_count==0,'bbox':box,'centroid':center})
        for kind, entities in [('VERTEX',safe_getattr(part,'vertices',[])),('EDGE',safe_getattr(part,'edges',[])),('FACE',safe_getattr(part,'faces',[])),('CELL',safe_getattr(part,'cells',[]))]:
            for entity in entities: native.append(native_record(model_name,part_name,kind,entity))
    for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
        instance=model.rootAssembly.instances[instance_name]; box=object_bbox(instance)
        instances.append({'schema_version':SCHEMA_VERSION,'model':model_name,'instance':instance_name,'part_name':safe_str(safe_getattr(instance,'partName',None)),'dependent':safe_str(safe_getattr(instance,'dependent',None)),'node_count':safe_len(instance.nodes),'element_count':safe_len(instance.elements),'bbox':box,'centroid':bbox_center(box)})
    progress('B02 Writing Part, Instance, and native-geometry tables...')
    write_csv(os.path.join(model_dir,'parts.csv'),list(parts[0].keys()) if parts else ['model','part'],parts)
    write_csv(os.path.join(model_dir,'instances.csv'),list(instances[0].keys()) if instances else ['model','instance'],instances)
    write_csv(os.path.join(model_dir,'native_geometry.csv.gz'),list(native[0].keys()) if native else ['model','part','entity_kind'],native,True)

    pn_h=['schema_version','model','part','node_label','local_x','local_y','local_z','coordinate_system','unit_assumption','extraction_method']
    pe_h=['schema_version','model','part','element_label','element_type','raw_connectivity','node_labels','centroid','bbox','coordinate_system','unit_assumption','extraction_method']
    in_h=['schema_version','model','instance','part_name','node_label','global_x','global_y','global_z','coordinate_system','unit_assumption','extraction_method']
    ie_h=['schema_version','model','instance','part_name','element_label','element_type','raw_connectivity','node_labels','centroid','bbox','coordinate_system','unit_assumption','extraction_method']
    pn_s,pn_w=open_csv(os.path.join(model_dir,'part_nodes_local.csv.gz'),pn_h,True)
    pe_s,pe_w=open_csv(os.path.join(model_dir,'part_elements_connectivity.csv.gz'),pe_h,True)
    in_s,in_w=open_csv(os.path.join(model_dir,'instance_nodes_global.csv.gz'),in_h,True)
    ie_s,ie_w=open_csv(os.path.join(model_dir,'instance_elements_connectivity.csv.gz'),ie_h,True)
    counts={'part_nodes':0,'part_elements':0,'instance_nodes':0,'instance_elements':0}
    try:
        progress('B03 Exporting all Part nodes and element connectivity...')
        for part_name in sorted(repo_keys(model.parts)):
            part=model.parts[part_name]; lookup=build_lookup(part.nodes)
            for node in part.nodes:
                point=coordinates(node); row={'schema_version':SCHEMA_VERSION,'model':model_name,'part':part_name,'node_label':safe_getattr(node,'label',None),'local_x':point[0] if point else None,'local_y':point[1] if point else None,'local_z':point[2] if point else None,'coordinate_system':COORD_PART,'unit_assumption':UNIT_NOTE,'extraction_method':'DIRECT_CAE_MESH_NODE'}
                pn_w.writerow([csv_value(row.get(h)) for h in pn_h]); counts['part_nodes']+=1
            for element in part.elements:
                nodes,center,box=element_geometry(element,lookup); row={'schema_version':SCHEMA_VERSION,'model':model_name,'part':part_name,'element_label':safe_getattr(element,'label',None),'element_type':safe_str(safe_getattr(element,'type','UNKNOWN')),'raw_connectivity':list(safe_getattr(element,'connectivity',[])),'node_labels':[safe_getattr(node,'label',None) for node in nodes],'centroid':center,'bbox':box,'coordinate_system':COORD_PART,'unit_assumption':UNIT_NOTE,'extraction_method':'DIRECT_CAE_MESH_ELEMENT'}
                pe_w.writerow([csv_value(row.get(h)) for h in pe_h]); counts['part_elements']+=1
        progress('B04 Exporting all Instance global nodes and element connectivity...')
        for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
            instance=model.rootAssembly.instances[instance_name]; part_name=safe_str(safe_getattr(instance,'partName',None)); lookup=build_lookup(instance.nodes)
            for node in instance.nodes:
                point=coordinates(node); row={'schema_version':SCHEMA_VERSION,'model':model_name,'instance':instance_name,'part_name':part_name,'node_label':safe_getattr(node,'label',None),'global_x':point[0] if point else None,'global_y':point[1] if point else None,'global_z':point[2] if point else None,'coordinate_system':COORD_ASSEMBLY,'unit_assumption':UNIT_NOTE,'extraction_method':'DIRECT_CAE_INSTANCE_NODE'}
                in_w.writerow([csv_value(row.get(h)) for h in in_h]); counts['instance_nodes']+=1
            for element in instance.elements:
                nodes,center,box=element_geometry(element,lookup); row={'schema_version':SCHEMA_VERSION,'model':model_name,'instance':instance_name,'part_name':part_name,'element_label':safe_getattr(element,'label',None),'element_type':safe_str(safe_getattr(element,'type','UNKNOWN')),'raw_connectivity':list(safe_getattr(element,'connectivity',[])),'node_labels':[safe_getattr(node,'label',None) for node in nodes],'centroid':center,'bbox':box,'coordinate_system':COORD_ASSEMBLY,'unit_assumption':UNIT_NOTE,'extraction_method':'DIRECT_CAE_INSTANCE_ELEMENT'}
                ie_w.writerow([csv_value(row.get(h)) for h in ie_h]); counts['instance_elements']+=1
                if counts['instance_elements'] % CSV_PROGRESS_INTERVAL == 0: progress('%s instance elements: %d'%(model_name,counts['instance_elements']))
    finally:
        pn_s.close(); pe_s.close(); in_s.close(); ie_s.close()
    box=model_bbox(model); axis,lengths=dominant_axis(box)
    manifest={'schema_version':SCHEMA_VERSION,'stage':'B','model':model_name,'global_bbox':box,'dominant_axis_candidate':axis,'model_lengths':lengths,'counts':counts,'parts':parts,'instances':instances,'reconstruction_rule':'Node tables plus connectivity reconstruct all element-node coordinates without duplicate expansion.'}
    write_json(os.path.join(model_dir,'B_MODEL_GEOMETRY_MANIFEST.json'),manifest)
    progress('B05 Geometry export completed: %s'%model_name)
    return manifest


def run_stage_b(stage_dir, selected):
    out=OrderedDict()
    for name in selected:
        model_dir=os.path.join(stage_dir,safe_name(name)); ensure_dir(model_dir)
        out[name]=stage_b_model(name,mdb.models[name],model_dir)
    return out

# =============================================================================
# STAGE C: REGIONS AND RELATIONS
# =============================================================================

def region_members(region):
    result=[]; seen=set()
    if region is None: return result
    for attr in REGION_MEMBER_ATTRS:
        values=safe_getattr(region,attr,None)
        if values is None: continue
        try:
            for item in values:
                key=(attr,safe_str(safe_getattr(item,'instanceName','')),safe_str(entity_label(item)))
                if key in seen: continue
                seen.add(key); result.append((attr,item))
        except Exception: pass
    return result


def item_points(item):
    point=coordinates(item)
    if point is not None: return [point]
    method=safe_getattr(item,'getNodes',None)
    if method is not None:
        try: return [p for p in [coordinates(node) for node in method()] if p is not None]
        except Exception: pass
    return []


def region_summary(region):
    counts={}; instances=set(); labels=[]; points=[]
    for attr,item in region_members(region):
        counts[attr]=counts.get(attr,0)+1
        instance=safe_str(safe_getattr(item,'instanceName',''))
        if instance: instances.add(instance)
        label=entity_label(item)
        if label is not None: labels.append(label)
        points.extend(item_points(item))
    box=bbox(points)
    return {'member_counts':counts,'instance_names':sorted(instances),'member_labels':labels,'point_count':len(points),'bbox':box,'centroid':bbox_center(box),'repr':safe_str(region)}


def relation_record(name,obj,model):
    regions=OrderedDict()
    for attr in RELATION_REGION_ATTRS:
        value=safe_getattr(obj,attr,None)
        if value is not None: regions[attr]=region_summary(value)
    step_values=OrderedDict(); method=safe_getattr(obj,'getValuesInStep',None)
    if method is not None:
        for step_name in repo_keys(model.steps):
            if safe_str(step_name).upper()=='INITIAL': continue
            try: step_values[step_name]=collect_attrs(method(stepName=step_name),RELATION_VALUE_ATTRS)
            except Exception as error: step_values[step_name]={'status':'UNAVAILABLE','error':safe_str(error)}
    return {'name':name,'object_type':obj.__class__.__name__,'attributes':collect_attrs(obj,RELATION_VALUE_ATTRS),'regions':regions,'step_values':step_values,'repr':safe_str(obj)}


def stage_c_model(model_name,model,model_dir):
    progress('Regions/relations model: %s'%model_name)

    progress('C00 Writing Assembly Instance and Reference Point status...')
    instance_rows = []

    for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
        instance = model.rootAssembly.instances[instance_name]
        ibox = object_bbox(instance)

        instance_rows.append({
            'schema_version': SCHEMA_VERSION,
            'model': model_name,
            'instance': instance_name,
            'part_name': safe_str(safe_getattr(instance, 'partName', None)),
            'dependent': safe_str(safe_getattr(instance, 'dependent', None)),
            'suppressed': safe_str(safe_getattr(instance, 'suppressed', None)),
            'node_count': safe_len(safe_getattr(instance, 'nodes', [])),
            'element_count': safe_len(safe_getattr(instance, 'elements', [])),
            'zero_mesh_in_current_assembly': (
                safe_len(safe_getattr(instance, 'nodes', [])) == 0
                and safe_len(safe_getattr(instance, 'elements', [])) == 0
            ),
            'bbox': ibox,
            'centroid': bbox_center(ibox),
        })

    write_csv(
        os.path.join(model_dir, 'C_INSTANCE_STATUS.csv'),
        [
            'schema_version', 'model', 'instance', 'part_name', 'dependent',
            'suppressed', 'node_count', 'element_count',
            'zero_mesh_in_current_assembly', 'bbox', 'centroid',
        ],
        instance_rows,
    )

    reference_point_rows = []

    for key in sorted(repo_keys(model.rootAssembly.referencePoints)):
        reference_point = model.rootAssembly.referencePoints[key]
        point = coordinates(reference_point)

        reference_point_rows.append({
            'schema_version': SCHEMA_VERSION,
            'model': model_name,
            'repository_key': key,
            'id': safe_getattr(reference_point, 'id', None),
            'x': point[0] if point else None,
            'y': point[1] if point else None,
            'z': point[2] if point else None,
            'repr': safe_str(reference_point),
        })

    write_csv(
        os.path.join(model_dir, 'C_REFERENCE_POINTS.csv'),
        ['schema_version', 'model', 'repository_key', 'id', 'x', 'y', 'z', 'repr'],
        reference_point_rows,
    )

    progress('C01 Exporting Part and Assembly Sets/Surfaces...')
    sh=['schema_version','model','scope','owner_name','region_kind','region_name','member_counts','instance_names','point_count','bbox','centroid','repr']
    mh=['schema_version','model','scope','owner_name','region_kind','region_name','member_attribute','instance_name','member_label','direct_x','direct_y','direct_z']
    ss,sw=open_csv(os.path.join(model_dir,'C_REGION_SUMMARY.csv'),sh,False); ms,mw=open_csv(os.path.join(model_dir,'C_REGION_MEMBERSHIP.csv.gz'),mh,True)
    counts={'regions':0,'membership_rows':0}
    def emit(scope,owner,kind,name,region):
        summary=region_summary(region); row={'schema_version':SCHEMA_VERSION,'model':model_name,'scope':scope,'owner_name':owner,'region_kind':kind,'region_name':name,'member_counts':summary['member_counts'],'instance_names':summary['instance_names'],'point_count':summary['point_count'],'bbox':summary['bbox'],'centroid':summary['centroid'],'repr':summary['repr']}
        sw.writerow([csv_value(row.get(h)) for h in sh]); counts['regions']+=1
        for attr,item in region_members(region):
            point=coordinates(item); member={'schema_version':SCHEMA_VERSION,'model':model_name,'scope':scope,'owner_name':owner,'region_kind':kind,'region_name':name,'member_attribute':attr,'instance_name':safe_str(safe_getattr(item,'instanceName','')),'member_label':entity_label(item),'direct_x':point[0] if point else None,'direct_y':point[1] if point else None,'direct_z':point[2] if point else None}
            mw.writerow([csv_value(member.get(h)) for h in mh]); counts['membership_rows']+=1
    try:
        for part_name in sorted(repo_keys(model.parts)):
            part=model.parts[part_name]
            for name in sorted(repo_keys(part.sets)): emit('PART',part_name,'SET',name,part.sets[name])
            for name in sorted(repo_keys(part.surfaces)): emit('PART',part_name,'SURFACE',name,part.surfaces[name])
        assembly=model.rootAssembly
        for name in sorted(repo_keys(assembly.sets)): emit('ASSEMBLY','ROOT_ASSEMBLY','SET',name,assembly.sets[name])
        for name in sorted(repo_keys(assembly.surfaces)): emit('ASSEMBLY','ROOT_ASSEMBLY','SURFACE',name,assembly.surfaces[name])
    finally:
        ss.close(); ms.close()

    progress('C02 Exporting BCs, Loads, Constraints, and Interactions...')
    relations=OrderedDict()
    for category,repository in [('boundary_conditions',model.boundaryConditions),('loads',model.loads),('constraints',model.constraints),('interactions',model.interactions)]:
        records=OrderedDict((name,relation_record(name,repository[name],model)) for name in sorted(repo_keys(repository)))
        relations[category]=records; write_json(os.path.join(model_dir,'C_%s.json'%category.upper()),records)
    progress('C03 Exporting Interaction Properties...')
    properties=OrderedDict()
    for name in sorted(repo_keys(model.interactionProperties)):
        prop=model.interactionProperties[name]
        properties[name]={'object_type':prop.__class__.__name__,'normal_behavior':collect_attrs(safe_getattr(prop,'normalBehavior',None),['pressureOverclosure','allowSeparation','constraintEnforcementMethod','contactStiffness']),'tangential_behavior':collect_attrs(safe_getattr(prop,'tangentialBehavior',None),['formulation','directionality','table','fraction','maximumElasticSlip']),'repr':safe_str(prop)}
    write_json(os.path.join(model_dir,'C_INTERACTION_PROPERTIES.json'),properties)
    progress('C04 Exporting Steps, Amplitudes, and Output Requests...')
    steps=OrderedDict()
    for name in sorted(repo_keys(model.steps)):
        step=model.steps[name]; steps[name]={'object_type':step.__class__.__name__,'attributes':collect_attrs(step,['procedureType','explicit','nlgeom','previous','description','timePeriod','maxNumInc','initialInc','minInc','maxInc','initialArcInc','minArcInc','maxArcInc','totalArcLength','maxLPF','nodeOn','region','dof','maximumDisplacement','matrixStorage','eigensolver','numEigen','vectors']),'repr':safe_str(step)}
    write_json(os.path.join(model_dir,'C_STEPS.json'),steps)
    amplitudes=OrderedDict((name,{'object_type':model.amplitudes[name].__class__.__name__,'attributes':collect_attrs(model.amplitudes[name],['data','timeSpan','smooth','definition']),'repr':safe_str(model.amplitudes[name])}) for name in sorted(repo_keys(model.amplitudes)))
    write_json(os.path.join(model_dir,'C_AMPLITUDES.json'),amplitudes)
    outputs={'field':OrderedDict((name,collect_attrs(model.fieldOutputRequests[name],['createStepName','variables','frequency','numIntervals','region','position'])) for name in sorted(repo_keys(model.fieldOutputRequests))),'history':OrderedDict((name,collect_attrs(model.historyOutputRequests[name],['createStepName','variables','frequency','numIntervals','region'])) for name in sorted(repo_keys(model.historyOutputRequests)))}
    write_json(os.path.join(model_dir,'C_OUTPUT_REQUESTS.json'),outputs)
    manifest={
        'schema_version':SCHEMA_VERSION,
        'stage':'C',
        'model':model_name,
        'counts':counts,
        'instance_count':len(instance_rows),
        'zero_mesh_instance_count':len([
            row for row in instance_rows
            if row['zero_mesh_in_current_assembly']
        ]),
        'reference_point_count':len(reference_point_rows),
        'relation_names':dict(
            (key,sorted(value.keys()))
            for key,value in relations.items()
        ),
        'interaction_property_names':sorted(properties.keys()),
        'step_names':sorted(steps.keys()),
        'amplitude_names':sorted(amplitudes.keys()),
    }
    write_json(os.path.join(model_dir,'C_MODEL_RELATION_MANIFEST.json'),manifest)
    progress('C05 Relation export completed: %s'%model_name)
    return manifest


def run_stage_c(stage_dir,selected):
    out=OrderedDict()

    for name in selected:
        progress('Stage C selected model: %s'%name)
        model_dir=os.path.join(stage_dir,safe_name(name))
        ensure_dir(model_dir)
        out[name]=stage_c_model(name,mdb.models[name],model_dir)

    return out

# =============================================================================
# STAGE D: INFERENCE AND COMPARISON
# =============================================================================

def connected_components(elements, lookup):
    by_label={}; elem_nodes={}; node_to_elems={}
    for index,element in enumerate(elements):
        label=safe_getattr(element,'label',index); by_label[label]=element; labels=[]
        for node in element_nodes(element,lookup):
            node_label=safe_getattr(node,'label',None)
            if node_label is None: continue
            labels.append(node_label); node_to_elems.setdefault(node_label,[]).append(label)
        elem_nodes[label]=labels
    visited=set(); out=[]; cid=0
    for start in by_label.keys():
        if start in visited: continue
        cid+=1; queue=deque([start]); visited.add(start); e_labels=[]; n_labels=set()
        while queue:
            current=queue.popleft(); e_labels.append(current)
            for nlabel in elem_nodes.get(current,[]):
                n_labels.add(nlabel)
                for neighbor in node_to_elems.get(nlabel,[]):
                    if neighbor not in visited: visited.add(neighbor); queue.append(neighbor)
        points=[]; types={}
        for label in e_labels:
            etype=safe_str(safe_getattr(by_label[label],'type','UNKNOWN')); types[etype]=types.get(etype,0)+1
        for label in n_labels:
            node=lookup.get(label); point=coordinates(node) if node is not None else None
            if point is not None: points.append(point)
        box=bbox(points)
        out.append({'component_id':cid,'node_count':len(n_labels),'element_count':len(e_labels),'element_types':types,'node_labels':sorted(n_labels),'element_labels':sorted(e_labels),'bbox':box,'centroid':bbox_center(box)})
    return out


def shell_plane_groups(model_name,model):
    mbox=model_bbox(model); axis,lengths=dominant_axis(mbox); dominant_length=max(lengths); tolerance=max(1.0e-4,dominant_length*1.0e-7); groups={}
    for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
        instance=model.rootAssembly.instances[instance_name]; part_name=safe_str(safe_getattr(instance,'partName',None)); lookup=build_lookup(instance.nodes)
        for element in instance.elements:
            if not is_shell(element): continue
            nodes,center,ebox=element_geometry(element,lookup); normal=element_normal(element,lookup)
            if center is None or normal is None: continue
            absolute=[abs(normal[0]),abs(normal[1]),abs(normal[2])]; normal_axis=('X','Y','Z')[absolute.index(max(absolute))]; idx=axis_index(normal_axis); coordinate=center[idx]
            key=(instance_name,normal_axis,int(round(coordinate/tolerance)))
            group=groups.setdefault(key,{'model':model_name,'instance':instance_name,'part_name':part_name,'normal_axis':normal_axis,'coordinates':[],'element_labels':[],'node_labels':set(),'points':[],'normal_sum':[0.0,0.0,0.0],'element_types':{}})
            group['coordinates'].append(coordinate); group['element_labels'].append(safe_getattr(element,'label',None)); group['normal_sum'][0]+=normal[0]; group['normal_sum'][1]+=normal[1]; group['normal_sum'][2]+=normal[2]
            etype=safe_str(safe_getattr(element,'type','UNKNOWN')); group['element_types'][etype]=group['element_types'].get(etype,0)+1
            for node in nodes:
                label=safe_getattr(node,'label',None); point=coordinates(node)
                if label is not None: group['node_labels'].add(label)
                if point is not None: group['points'].append(point)
    results=[]; dominant_idx=axis_index(axis); model_min=[mbox['xmin'],mbox['ymin'],mbox['zmin']][dominant_idx]; model_max=[mbox['xmax'],mbox['ymax'],mbox['zmax']][dominant_idx]
    for index,key in enumerate(sorted(groups.keys())):
        group=groups[key]; box=bbox(group['points']); center=bbox_center(box); coordinate=numeric_total(group['coordinates'])/float(len(group['coordinates'])); normal=group['normal_sum']; length=math.sqrt(numeric_total([v*v for v in normal])); normal=None if length<=0 else (normal[0]/length,normal[1]/length,normal[2]/length)
        nidx=axis_index(group['normal_axis']); outer_min=[mbox['xmin'],mbox['ymin'],mbox['zmin']][nidx]; outer_max=[mbox['xmax'],mbox['ymax'],mbox['zmax']][nidx]
        internal=abs(coordinate-outer_min)>5*tolerance and abs(coordinate-outer_max)>5*tolerance
        near_end=nidx==dominant_idx and (abs(coordinate-model_min)<=5*tolerance or abs(coordinate-model_max)<=5*tolerance)
        if nidx==dominant_idx and internal: identity='TRANSVERSE_INTERNAL_PLATE_OR_PBL_CANDIDATE'; confidence='MEDIUM'
        elif nidx!=dominant_idx and internal: identity='LONGITUDINAL_INTERNAL_STIFFENER_CANDIDATE'; confidence='MEDIUM'
        elif near_end: identity='END_PLATE_OR_END_DEVICE_PLANE_CANDIDATE'; confidence='MEDIUM'
        else: identity='OUTER_SHELL_OR_BOUNDARY_PLANE_CANDIDATE'; confidence='LOW'
        results.append({'candidate_id':'PLANE_%05d'%(index+1),'model':model_name,'instance':group['instance'],'part_name':group['part_name'],'normal_axis':group['normal_axis'],'plane_coordinate':coordinate,'normal':normal,'element_count':len(group['element_labels']),'node_count':len(group['node_labels']),'element_types':group['element_types'],'element_labels':sorted(group['element_labels']),'node_labels':sorted(group['node_labels']),'bbox':box,'centroid':center,'identity':identity,'internal_to_model_envelope':internal,'near_axial_end':near_end,'dominant_axis_candidate':axis,'coordinate_tolerance':tolerance,'EVIDENCE_CLASS':'GEOMETRY_INFERRED','CONFIDENCE':confidence})
    return {'model_bbox':mbox,'dominant_axis_candidate':axis,'model_lengths':lengths,'coordinate_tolerance':tolerance,'groups':results}


def spacing_stats(values):
    values=sorted(set(values)); diffs=[values[i]-values[i-1] for i in range(1,len(values))]
    if not diffs: return {'stations':values,'spacing_values':[],'average':None,'minimum':None,'maximum':None,'standard_deviation':None}
    average=numeric_total(diffs)/float(len(diffs)); variance=numeric_total([(v-average)*(v-average) for v in diffs])/float(len(diffs))
    return {'stations':values,'spacing_values':diffs,'average':average,'minimum':min(diffs),'maximum':max(diffs),'standard_deviation':math.sqrt(variance)}


def coord_hash(nodes,tolerance):
    raw=hashlib.sha256(); normalized=hashlib.sha256(); rows=[]
    for node in nodes:
        point=coordinates(node)
        if point is not None: rows.append((safe_str(safe_getattr(node,'label',None)),point))
    rows.sort(key=lambda x:x[0])
    for label,point in rows:
        raw.update(('%s|%.17g|%.17g|%.17g\n'%(label,point[0],point[1],point[2])).encode('utf-8'))
        q=tuple(round(value/tolerance)*tolerance for value in point)
        normalized.update(('%s|%.17g|%.17g|%.17g\n'%(label,q[0],q[1],q[2])).encode('utf-8'))
    return {'raw_coordinate_sha256':raw.hexdigest().upper(),'normalized_coordinate_sha256':normalized.hexdigest().upper(),'coordinate_tolerance':tolerance,'node_count_hashed':len(rows)}


def conn_hash(elements):
    digest=hashlib.sha256(); rows=[]
    for element in elements: rows.append((safe_str(safe_getattr(element,'label',None)),safe_str(safe_getattr(element,'type','UNKNOWN')),list(safe_getattr(element,'connectivity',[]))))
    rows.sort(key=lambda x:x[0])
    for label,etype,conn in rows: digest.update(('%s|%s|%s\n'%(label,etype,','.join(safe_str(v) for v in conn))).encode('utf-8'))
    return {'mesh_connectivity_sha256':digest.hexdigest().upper(),'element_count_hashed':len(rows)}


def stage_d_model(model_name,model,model_dir):
    progress('Inference model: %s'%model_name)
    plane=shell_plane_groups(model_name,model); groups=plane['groups']; write_json(os.path.join(model_dir,'D_SHELL_PLANE_GROUPS.json'),plane)
    headers=['candidate_id','model','instance','part_name','normal_axis','plane_coordinate','normal','element_count','node_count','element_types','element_labels','node_labels','bbox','centroid','identity','internal_to_model_envelope','near_axial_end','dominant_axis_candidate','coordinate_tolerance','EVIDENCE_CLASS','CONFIDENCE']
    write_csv(os.path.join(model_dir,'D_STIFFENER_AND_PLATE_CANDIDATES.csv'),headers,groups)
    pbl=[g for g in groups if g['identity']=='TRANSVERSE_INTERNAL_PLATE_OR_PBL_CANDIDATE']; write_csv(os.path.join(model_dir,'D_PBL_CANDIDATES.csv'),headers,pbl)
    stations=OrderedDict((axis,spacing_stats([g['plane_coordinate'] for g in groups if g['normal_axis']==axis])) for axis in ['X','Y','Z']); write_json(os.path.join(model_dir,'D_COORDINATE_STATIONS.json'),stations)
    components=[]
    for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
        instance=model.rootAssembly.instances[instance_name]; part_name=safe_str(safe_getattr(instance,'partName',None)); lookup=build_lookup(instance.nodes)
        for component in connected_components(instance.elements,lookup):
            combined=instance_name+' '+part_name
            identity='GS_COMPONENT_CANDIDATE' if 'GS' in combined.upper() else 'KJ_OR_KNIFE_HINGE_CANDIDATE' if contains(combined,KJ_TOKENS) else 'PBL_PIN_HOLE_COMPONENT_CANDIDATE' if contains(combined,PBL_TOKENS) else 'UNRESOLVED_COMPONENT'
            component.update({'model':model_name,'instance':instance_name,'part_name':part_name,'identity_candidate':identity,'EVIDENCE_CLASS':'DIRECT_ELEMENT_CONNECTIVITY','CONFIDENCE':'MEDIUM'}); components.append(component)
    write_csv(os.path.join(model_dir,'D_CONNECTED_COMPONENTS.csv.gz'),list(components[0].keys()) if components else ['model','instance','part_name','component_id'],components,True)
    box=plane['model_bbox']; axis=plane['dominant_axis_candidate']; idx=axis_index(axis); model_length=max(plane['model_lengths']); model_min=[box['xmin'],box['ymin'],box['zmin']][idx]; model_max=[box['xmax'],box['ymax'],box['zmax']][idx]; ends=[]
    for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
        instance=model.rootAssembly.instances[instance_name]; part_name=safe_str(safe_getattr(instance,'partName',None)); ibox=object_bbox(instance); center=bbox_center(ibox); near_end=False
        if center is not None:
            axial=center[idx]; near_end=abs(axial-model_min)<=0.15*model_length or abs(axial-model_max)<=0.15*model_length
        combined=instance_name+' '+part_name; identities=[]
        if 'GS' in combined.upper(): identities.append('GS_END_DEVICE_CANDIDATE')
        if contains(combined,KJ_TOKENS): identities.append('KJ_OR_KNIFE_HINGE_CANDIDATE')
        if contains(combined,PBL_TOKENS): identities.append('PBL_PIN_HOLE_INSTANCE_CANDIDATE')
        if near_end: identities.append('GEOMETRY_BASED_END_DEVICE_CANDIDATE')
        if identities: ends.append({'model':model_name,'instance':instance_name,'part_name':part_name,'bbox':ibox,'centroid':center,'near_model_end':near_end,'identity_candidates':identities,'EVIDENCE_CLASS':'NAME_BASED_AND_GEOMETRY_INFERRED','CONFIDENCE':'MEDIUM'})
    write_csv(os.path.join(model_dir,'D_END_DEVICE_CANDIDATES.csv'),list(ends[0].keys()) if ends else ['model','instance','part_name'],ends)
    tolerance=max(1.0e-8,max(plane['model_lengths'])*1.0e-9); hashes={'model':model_name,'tolerance':tolerance,'parts':OrderedDict(),'instances':OrderedDict()}
    for part_name in sorted(repo_keys(model.parts)):
        part=model.parts[part_name]; record={}; record.update(coord_hash(part.nodes,tolerance)); record.update(conn_hash(part.elements)); hashes['parts'][part_name]=record
    for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
        instance=model.rootAssembly.instances[instance_name]; record={}; record.update(coord_hash(instance.nodes,tolerance)); record.update(conn_hash(instance.elements)); record['part_name']=safe_str(safe_getattr(instance,'partName',None)); hashes['instances'][instance_name]=record
    write_json(os.path.join(model_dir,'D_GEOMETRY_HASHES.json'),hashes)
    manifest={'schema_version':SCHEMA_VERSION,'stage':'D','model':model_name,'model_bbox':box,'dominant_axis_candidate':axis,'model_lengths':plane['model_lengths'],'candidate_count':len(groups),'pbl_candidate_count':len(pbl),'connected_component_count':len(components),'end_device_candidate_count':len(ends),'coordinate_station_summary':stations,'geometry_hashes':hashes,'interpretation_boundary':'Candidates are evidence-based inferences, not final identities.'}
    write_json(os.path.join(model_dir,'D_MODEL_INFERENCE_MANIFEST.json'),manifest); return manifest


def canonical_part_key(name):
    """
    Canonicalize historically inconsistent Part names without changing the CAE.

    c-c / C-C               -> CORE_UHPC
    c-s-shell / C-S-SHELL   -> STEEL_SHELL
    Part-25 / PART-25       -> PART_25
    Part-27 / PART-27       -> PART_27
    GS_SHELL_PART_V23       -> GS_END_PLATE
    """
    upper = safe_text(name).upper()
    compact = re.sub(u'[^A-Z0-9]+', u'', upper)

    mapping = {
        u'CC': 'CORE_UHPC',
        u'CSSHELL': 'STEEL_SHELL',
        u'PART25': 'PART_25',
        u'PART27': 'PART_27',
        u'GSSHELLPARTV23': 'GS_END_PLATE',
        u'DB': 'OLD_END_DB',
        u'DBJIAO': 'OLD_END_KJ',
    }

    return mapping.get(compact, 'OTHER:' + safe_str(name))


def canonical_part_map(model):
    result = OrderedDict()

    for part_name in sorted(repo_keys(model.parts)):
        key = canonical_part_key(part_name)
        result.setdefault(key, []).append(part_name)

    return result


def quantized_point(point, tolerance):
    return (
        int(round(point[0] / tolerance)),
        int(round(point[1] / tolerance)),
        int(round(point[2] / tolerance)),
    )


def instance_geometry_signatures(instance, tolerance):
    """
    Label-independent coordinate and element-geometry signatures.

    These signatures allow:
    - T360 shell subset-of-T120 shell tests;
    - old-model versus GS-model equality tests even when labels or Part-name
      capitalization differ.
    """
    lookup = build_lookup(instance.nodes)
    node_signatures = set()
    element_signatures = set()

    for node in instance.nodes:
        point = coordinates(node)

        if point is not None:
            node_signatures.add(quantized_point(point, tolerance))

    for element in instance.elements:
        points = []

        for node in element_nodes(element, lookup):
            point = coordinates(node)

            if point is not None:
                points.append(quantized_point(point, tolerance))

        points.sort()
        signature = (
            safe_str(safe_getattr(element, 'type', 'UNKNOWN')),
            tuple(points),
        )
        element_signatures.add(signature)

    return {
        'node_signatures': node_signatures,
        'element_signatures': element_signatures,
    }


def find_meshed_instances_by_canonical_part(model, canonical_key):
    matches = []

    for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
        instance = model.rootAssembly.instances[instance_name]
        part_name = safe_str(safe_getattr(instance, 'partName', None))

        if canonical_part_key(part_name) != canonical_key:
            continue

        if safe_len(instance.nodes) == 0 and safe_len(instance.elements) == 0:
            continue

        matches.append((instance_name, instance))

    return matches


def canonical_instance_key(name):
    return safe_text(name).upper()


def instance_node_map(instance):
    result = {}

    for node in instance.nodes:
        label = safe_getattr(node, 'label', None)
        point = coordinates(node)

        if label is None or point is None:
            continue

        result[int(label)] = point

    return result


def instance_element_map(instance):
    result = {}

    for element in instance.elements:
        label = safe_getattr(element, 'label', None)

        if label is None:
            continue

        result[int(label)] = (
            safe_str(safe_getattr(element, 'type', 'UNKNOWN')),
            tuple(safe_getattr(element, 'connectivity', [])),
        )

    return result


def direct_instance_comparison(left_matches, right_matches, tolerance):
    """
    Compare corresponding Assembly Instances by case-insensitive Instance name,
    node label, element label, element type, and connectivity.

    This is stronger and more numerically stable than quantized coordinate
    bins when the imported Models preserve labels, as the current T120/T360/GS
    Models do. It directly tolerates only coordinate perturbations whose
    measured magnitude is <= tolerance.
    """
    left_by_name = {}
    right_by_name = {}
    duplicate_left = []
    duplicate_right = []

    for instance_name, instance in left_matches:
        key = canonical_instance_key(instance_name)

        if key in left_by_name:
            duplicate_left.append(instance_name)
        else:
            left_by_name[key] = (instance_name, instance)

    for instance_name, instance in right_matches:
        key = canonical_instance_key(instance_name)

        if key in right_by_name:
            duplicate_right.append(instance_name)
        else:
            right_by_name[key] = (instance_name, instance)

    left_keys = set(left_by_name.keys())
    right_keys = set(right_by_name.keys())
    common_keys = sorted(left_keys & right_keys)

    result = OrderedDict([
        ('comparison_method', 'DIRECT_INSTANCE_NAME_LABEL_TOPOLOGY'),
        ('duplicate_left_instance_keys', duplicate_left),
        ('duplicate_right_instance_keys', duplicate_right),
        ('paired_instance_names', [
            [
                left_by_name[key][0],
                right_by_name[key][0],
            ]
            for key in common_keys
        ]),
        ('unmatched_left_instances', [
            left_by_name[key][0]
            for key in sorted(left_keys - right_keys)
        ]),
        ('unmatched_right_instances', [
            right_by_name[key][0]
            for key in sorted(right_keys - left_keys)
        ]),
        ('instance_name_sets_equal', left_keys == right_keys),
        ('right_instance_names_subset_of_left', right_keys.issubset(left_keys)),
        ('node_label_sets_equal', True),
        ('element_label_sets_equal', True),
        ('right_node_labels_subset_of_left', True),
        ('right_element_labels_subset_of_left', True),
        ('element_type_connectivity_equal_for_common_labels', True),
        ('common_node_count', 0),
        ('common_element_count', 0),
        ('max_abs_coordinate_difference', 0.0),
        ('max_euclidean_coordinate_difference', 0.0),
        ('maximum_difference_location', None),
        ('coordinate_equal_within_tolerance', True),
        ('direct_comparison_applicable', (
            len(duplicate_left) == 0
            and len(duplicate_right) == 0
            and len(common_keys) > 0
        )),
    ])

    for key in common_keys:
        left_instance_name, left_instance = left_by_name[key]
        right_instance_name, right_instance = right_by_name[key]

        left_nodes = instance_node_map(left_instance)
        right_nodes = instance_node_map(right_instance)
        left_node_labels = set(left_nodes.keys())
        right_node_labels = set(right_nodes.keys())

        if left_node_labels != right_node_labels:
            result['node_label_sets_equal'] = False

        if not right_node_labels.issubset(left_node_labels):
            result['right_node_labels_subset_of_left'] = False

        for label in sorted(left_node_labels & right_node_labels):
            left_point = left_nodes[label]
            right_point = right_nodes[label]
            dx = right_point[0] - left_point[0]
            dy = right_point[1] - left_point[1]
            dz = right_point[2] - left_point[2]
            max_abs = max(abs(dx), abs(dy), abs(dz))
            euclidean = math.sqrt(dx * dx + dy * dy + dz * dz)

            result['common_node_count'] += 1

            if max_abs > result['max_abs_coordinate_difference']:
                result['max_abs_coordinate_difference'] = max_abs
                result['maximum_difference_location'] = {
                    'left_instance': left_instance_name,
                    'right_instance': right_instance_name,
                    'node_label': label,
                    'dx': dx,
                    'dy': dy,
                    'dz': dz,
                    'max_abs': max_abs,
                    'euclidean': euclidean,
                }

            if euclidean > result['max_euclidean_coordinate_difference']:
                result['max_euclidean_coordinate_difference'] = euclidean

        left_elements = instance_element_map(left_instance)
        right_elements = instance_element_map(right_instance)
        left_element_labels = set(left_elements.keys())
        right_element_labels = set(right_elements.keys())

        if left_element_labels != right_element_labels:
            result['element_label_sets_equal'] = False

        if not right_element_labels.issubset(left_element_labels):
            result['right_element_labels_subset_of_left'] = False

        for label in sorted(left_element_labels & right_element_labels):
            result['common_element_count'] += 1

            if left_elements[label] != right_elements[label]:
                result[
                    'element_type_connectivity_equal_for_common_labels'
                ] = False

    result['coordinate_equal_within_tolerance'] = (
        result['max_abs_coordinate_difference'] <= tolerance
        and result['max_euclidean_coordinate_difference'] <= tolerance
    )

    return result


def compare_canonical_instances(left_name, left_model, right_name, right_model):
    left_box = model_bbox(left_model)
    right_box = model_bbox(right_model)
    left_length = max(bbox_lengths(left_box))
    right_length = max(bbox_lengths(right_box))
    tolerance = max(
        1.0e-7,
        left_length * 1.0e-9,
        right_length * 1.0e-9,
    )

    rows = []

    for canonical_key in [
        'CORE_UHPC',
        'STEEL_SHELL',
        'PART_25',
        'PART_27',
        'GS_END_PLATE',
        'OLD_END_DB',
        'OLD_END_KJ',
    ]:
        left_matches = find_meshed_instances_by_canonical_part(
            left_model,
            canonical_key,
        )
        right_matches = find_meshed_instances_by_canonical_part(
            right_model,
            canonical_key,
        )

        row = {
            'left_model': left_name,
            'right_model': right_name,
            'canonical_part': canonical_key,
            'left_instance_names': [item[0] for item in left_matches],
            'right_instance_names': [item[0] for item in right_matches],
            'left_instance_count': len(left_matches),
            'right_instance_count': len(right_matches),
            'coordinate_tolerance': tolerance,
            'comparison_method': None,
            'node_geometry_equal': None,
            'element_geometry_equal': None,
            'right_nodes_subset_of_left': None,
            'right_elements_subset_of_left': None,
            'left_node_signature_count': None,
            'right_node_signature_count': None,
            'left_element_signature_count': None,
            'right_element_signature_count': None,
            'removed_node_signature_count_left_minus_right': None,
            'removed_element_signature_count_left_minus_right': None,
            'paired_instance_names': [],
            'unmatched_left_instances': [],
            'unmatched_right_instances': [],
            'node_label_sets_equal': None,
            'element_label_sets_equal': None,
            'right_node_labels_subset_of_left': None,
            'right_element_labels_subset_of_left': None,
            'element_type_connectivity_equal_for_common_labels': None,
            'common_node_count': None,
            'common_element_count': None,
            'max_abs_coordinate_difference': None,
            'max_euclidean_coordinate_difference': None,
            'maximum_difference_location': None,
            'coordinate_equal_within_tolerance': None,
            'label_independent_node_geometry_equal': None,
            'label_independent_element_geometry_equal': None,
            'label_independent_right_nodes_subset_of_left': None,
            'label_independent_right_elements_subset_of_left': None,
            'subset_decision_basis': None,
            'EVIDENCE_CLASS': 'DIRECT_CAE_GEOMETRY',
            'CONFIDENCE': 'HIGH',
        }

        if left_matches and right_matches:
            direct = direct_instance_comparison(
                left_matches,
                right_matches,
                tolerance,
            )

            for key in direct:
                row[key] = direct[key]

            row['comparison_method'] = direct['comparison_method']

            left_nodes = set()
            right_nodes = set()
            left_elements = set()
            right_elements = set()

            for instance_name, instance in left_matches:
                signature = instance_geometry_signatures(
                    instance,
                    tolerance,
                )
                left_nodes.update(signature['node_signatures'])
                left_elements.update(signature['element_signatures'])

            for instance_name, instance in right_matches:
                signature = instance_geometry_signatures(
                    instance,
                    tolerance,
                )
                right_nodes.update(signature['node_signatures'])
                right_elements.update(signature['element_signatures'])

            row['left_node_signature_count'] = len(left_nodes)
            row['right_node_signature_count'] = len(right_nodes)
            row['left_element_signature_count'] = len(left_elements)
            row['right_element_signature_count'] = len(right_elements)
            row['removed_node_signature_count_left_minus_right'] = len(
                left_nodes - right_nodes
            )
            row['removed_element_signature_count_left_minus_right'] = len(
                left_elements - right_elements
            )

            independent_node_equal = left_nodes == right_nodes
            independent_element_equal = left_elements == right_elements
            independent_node_subset = right_nodes.issubset(left_nodes)
            independent_element_subset = right_elements.issubset(left_elements)

            row['label_independent_node_geometry_equal'] = (
                independent_node_equal
            )
            row['label_independent_element_geometry_equal'] = (
                independent_element_equal
            )
            row['label_independent_right_nodes_subset_of_left'] = (
                independent_node_subset
            )
            row['label_independent_right_elements_subset_of_left'] = (
                independent_element_subset
            )

            if direct['direct_comparison_applicable']:
                direct_node_equal = bool(
                    direct['instance_name_sets_equal']
                    and direct['node_label_sets_equal']
                    and direct['coordinate_equal_within_tolerance']
                )
                direct_element_equal = bool(
                    direct['instance_name_sets_equal']
                    and direct['element_label_sets_equal']
                    and direct[
                        'element_type_connectivity_equal_for_common_labels'
                    ]
                    and direct['coordinate_equal_within_tolerance']
                )
                direct_node_subset = bool(
                    direct['right_instance_names_subset_of_left']
                    and direct['right_node_labels_subset_of_left']
                    and direct['coordinate_equal_within_tolerance']
                )
                direct_element_subset = bool(
                    direct['right_instance_names_subset_of_left']
                    and direct['right_element_labels_subset_of_left']
                    and direct[
                        'element_type_connectivity_equal_for_common_labels'
                    ]
                    and direct['coordinate_equal_within_tolerance']
                )

                # Equality uses direct label/topology comparison.
                row['node_geometry_equal'] = direct_node_equal
                row['element_geometry_equal'] = direct_element_equal

                # Subset is geometric, so relabelled surviving mesh is valid.
                row['right_nodes_subset_of_left'] = bool(
                    direct_node_subset or independent_node_subset
                )
                row['right_elements_subset_of_left'] = bool(
                    direct_element_subset or independent_element_subset
                )

                if direct_node_subset and direct_element_subset:
                    row['subset_decision_basis'] = (
                        'DIRECT_INSTANCE_LABEL_COORDINATE_TOPOLOGY'
                    )
                elif independent_node_subset and independent_element_subset:
                    row['subset_decision_basis'] = (
                        'LABEL_INDEPENDENT_GEOMETRY_SIGNATURE'
                    )
                    row['comparison_method'] = (
                        'HYBRID_DIRECT_EQUALITY_LABEL_INDEPENDENT_SUBSET'
                    )
                else:
                    row['subset_decision_basis'] = (
                        'NO_SUBSET_METHOD_PASSED'
                    )

                row['EVIDENCE_CLASS'] = (
                    'HYBRID_DIRECT_EQUALITY_AND_GEOMETRIC_SUBSET'
                )
            else:
                row['comparison_method'] = (
                    'QUANTIZED_LABEL_INDEPENDENT_FALLBACK'
                )
                row['node_geometry_equal'] = independent_node_equal
                row['element_geometry_equal'] = independent_element_equal
                row['right_nodes_subset_of_left'] = independent_node_subset
                row['right_elements_subset_of_left'] = (
                    independent_element_subset
                )
                row['subset_decision_basis'] = (
                    'LABEL_INDEPENDENT_GEOMETRY_SIGNATURE'
                )
                row['EVIDENCE_CLASS'] = (
                    'DIRECT_LABEL_INDEPENDENT_GEOMETRY_FALLBACK'
                )

        rows.append(row)

    return {
        'left_model': left_name,
        'right_model': right_name,
        'coordinate_tolerance': tolerance,
        'canonical_comparisons': rows,
    }


def gs_end_plate_inventory(model_name, model):
    rows = []

    for instance_name in sorted(repo_keys(model.rootAssembly.instances)):
        instance = model.rootAssembly.instances[instance_name]
        part_name = safe_str(safe_getattr(instance, 'partName', None))

        if canonical_part_key(part_name) != 'GS_END_PLATE':
            continue

        ibox = object_bbox(instance)

        rows.append({
            'model': model_name,
            'instance': instance_name,
            'part_name': part_name,
            'node_count': safe_len(instance.nodes),
            'element_count': safe_len(instance.elements),
            'bbox': ibox,
            'centroid': bbox_center(ibox),
            'EVIDENCE_CLASS': 'DIRECT_CAE_INSTANCE_GEOMETRY',
            'CONFIDENCE': 'HIGH',
        })

    return rows


def targeted_stage_d_closure(stage_dir, selected):
    selected_set = set(selected)
    required = set([
        'Buckle-Test-T120-0707',
        'Buckle-Test-T120-360-0707',
        'UCFT_T120_GS_EXPLICIT',
    ])

    closure = OrderedDict([
        ('schema_version', SCHEMA_VERSION),
        ('selected_models', selected),
        ('required_models_present', required.issubset(selected_set)),
        ('canonical_part_maps', OrderedDict()),
        ('comparisons', OrderedDict()),
        ('gs_end_plates', []),
        ('closure_checks', OrderedDict()),
        ('interpretation_boundary',
         'This Stage D closes current-CAE geometry identity only. '
         'It does not authorize a new analysis Model or alter the CAE.'),
    ])

    for model_name in selected:
        closure['canonical_part_maps'][model_name] = canonical_part_map(
            mdb.models[model_name]
        )

    if required.issubset(selected_set):
        t120 = mdb.models['Buckle-Test-T120-0707']
        t360 = mdb.models['Buckle-Test-T120-360-0707']
        gs = mdb.models['UCFT_T120_GS_EXPLICIT']

        comparison_t120_t360 = compare_canonical_instances(
            'Buckle-Test-T120-0707',
            t120,
            'Buckle-Test-T120-360-0707',
            t360,
        )
        comparison_t120_gs = compare_canonical_instances(
            'Buckle-Test-T120-0707',
            t120,
            'UCFT_T120_GS_EXPLICIT',
            gs,
        )

        closure['comparisons']['T120_TO_T360'] = comparison_t120_t360
        closure['comparisons']['T120_OLD_TO_T120_GS'] = comparison_t120_gs
        closure['gs_end_plates'] = gs_end_plate_inventory(
            'UCFT_T120_GS_EXPLICIT',
            gs,
        )

        def comparison_row(comparison, key):
            for row in comparison['canonical_comparisons']:
                if row['canonical_part'] == key:
                    return row
            return None

        shell_row = comparison_row(comparison_t120_t360, 'STEEL_SHELL')
        core_row = comparison_row(comparison_t120_t360, 'CORE_UHPC')
        p25_row = comparison_row(comparison_t120_t360, 'PART_25')
        p27_row = comparison_row(comparison_t120_t360, 'PART_27')

        gs_core_row = comparison_row(comparison_t120_gs, 'CORE_UHPC')
        gs_shell_row = comparison_row(comparison_t120_gs, 'STEEL_SHELL')
        gs_p25_row = comparison_row(comparison_t120_gs, 'PART_25')
        gs_p27_row = comparison_row(comparison_t120_gs, 'PART_27')

        checks = closure['closure_checks']
        checks['T360_CORE_EQUAL_TO_T120'] = bool(
            core_row
            and core_row['node_geometry_equal']
            and core_row['element_geometry_equal']
        )
        checks['T360_PART25_EQUAL_TO_T120'] = bool(
            p25_row
            and p25_row['node_geometry_equal']
            and p25_row['element_geometry_equal']
        )
        checks['T360_PART27_EQUAL_TO_T120'] = bool(
            p27_row
            and p27_row['node_geometry_equal']
            and p27_row['element_geometry_equal']
        )
        checks['T360_STEEL_SHELL_IS_SUBSET_OF_T120'] = bool(
            shell_row
            and shell_row['right_nodes_subset_of_left']
            and shell_row['right_elements_subset_of_left']
        )
        checks['T120_GS_CORE_EQUAL_TO_OLD_T120'] = bool(
            gs_core_row
            and gs_core_row['node_geometry_equal']
            and gs_core_row['element_geometry_equal']
        )
        checks['T120_GS_STEEL_SHELL_EQUAL_TO_OLD_T120'] = bool(
            gs_shell_row
            and gs_shell_row['node_geometry_equal']
            and gs_shell_row['element_geometry_equal']
        )
        checks['T120_GS_PART25_EQUAL_TO_OLD_T120'] = bool(
            gs_p25_row
            and gs_p25_row['node_geometry_equal']
            and gs_p25_row['element_geometry_equal']
        )
        checks['T120_GS_PART27_EQUAL_TO_OLD_T120'] = bool(
            gs_p27_row
            and gs_p27_row['node_geometry_equal']
            and gs_p27_row['element_geometry_equal']
        )
        checks['GS_HAS_TWO_END_PLATE_INSTANCES'] = (
            len(closure['gs_end_plates']) == 2
        )
        checks['TARGET_GEOMETRY_CHAIN_CLOSED'] = all([
            value
            for key, value in checks.items()
            if key != 'TARGET_GEOMETRY_CHAIN_CLOSED'
        ])

    write_json(
        os.path.join(stage_dir, 'D_TARGETED_GEOMETRY_CLOSURE.json'),
        closure,
    )

    comparison_rows = []

    for comparison_name in closure['comparisons']:
        comparison = closure['comparisons'][comparison_name]

        for row in comparison['canonical_comparisons']:
            output_row = dict(row)
            output_row['comparison_name'] = comparison_name
            comparison_rows.append(output_row)

    write_csv(
        os.path.join(stage_dir, 'D_CANONICAL_PART_COMPARISONS.csv'),
        [
            'comparison_name', 'left_model', 'right_model',
            'canonical_part', 'left_instance_names', 'right_instance_names',
            'left_instance_count', 'right_instance_count',
            'coordinate_tolerance', 'comparison_method',
            'node_geometry_equal', 'element_geometry_equal',
            'right_nodes_subset_of_left',
            'right_elements_subset_of_left',
            'paired_instance_names', 'unmatched_left_instances',
            'unmatched_right_instances', 'node_label_sets_equal',
            'element_label_sets_equal',
            'right_node_labels_subset_of_left',
            'right_element_labels_subset_of_left',
            'element_type_connectivity_equal_for_common_labels',
            'common_node_count', 'common_element_count',
            'max_abs_coordinate_difference',
            'max_euclidean_coordinate_difference',
            'maximum_difference_location',
            'coordinate_equal_within_tolerance',
            'label_independent_node_geometry_equal',
            'label_independent_element_geometry_equal',
            'label_independent_right_nodes_subset_of_left',
            'label_independent_right_elements_subset_of_left',
            'subset_decision_basis',
            'left_node_signature_count', 'right_node_signature_count',
            'left_element_signature_count',
            'right_element_signature_count',
            'removed_node_signature_count_left_minus_right',
            'removed_element_signature_count_left_minus_right',
            'EVIDENCE_CLASS', 'CONFIDENCE',
        ],
        comparison_rows,
    )

    write_csv(
        os.path.join(stage_dir, 'D_GS_END_PLATE_INVENTORY.csv'),
        [
            'model', 'instance', 'part_name', 'node_count', 'element_count',
            'bbox', 'centroid', 'EVIDENCE_CLASS', 'CONFIDENCE',
        ],
        closure['gs_end_plates'],
    )

    return closure


def run_stage_d(stage_dir,selected):
    """
    Focused v2.7 recheck.

    Existing v2.5/v2.6 packages preserve the full Stage D inference. This run
    recalculates only the targeted geometry closure.
    """
    progress('D00 Closure-only recheck; full inference is not repeated.')

    models = OrderedDict()

    for name in selected:
        models[name] = {
            'model_resolved': name in repo_keys(mdb.models),
            'closure_input_only': True,
        }

    comparison = {
        'mode': 'TARGETED_GEOMETRY_CLOSURE_ONLY',
        'selected_models': selected,
        'prior_full_stage_d_evidence_required': True,
    }
    write_json(
        os.path.join(stage_dir, 'D_MODEL_COMPARISONS.json'),
        comparison,
    )

    progress('D01 Running hybrid targeted geometry closure...')
    targeted = targeted_stage_d_closure(stage_dir, selected)
    checks = targeted.get('closure_checks', {})

    progress(
        'D02 T360_STEEL_SHELL_IS_SUBSET_OF_T120 = %s'
        % checks.get('T360_STEEL_SHELL_IS_SUBSET_OF_T120', False)
    )
    progress(
        'D03 T120_GS_PART27_EQUAL_TO_OLD_T120 = %s'
        % checks.get('T120_GS_PART27_EQUAL_TO_OLD_T120', False)
    )
    progress(
        'D04 TARGET_GEOMETRY_CHAIN_CLOSED = %s'
        % checks.get('TARGET_GEOMETRY_CHAIN_CLOSED', False)
    )

    return {
        'models': models,
        'comparison': comparison,
        'targeted_geometry_closure': targeted,
        'closure_only_mode': True,
    }


# =============================================================================
# OUTPUT PACKAGE AND MAIN
# =============================================================================

def generated_hashes(stage_dir):
    rows=[]
    for root,dirs,files in os.walk(stage_dir):
        for filename in files:
            if filename=='GENERATED_FILES_SHA256.csv': continue
            path=os.path.join(root,filename); rows.append({'relative_path':os.path.relpath(path,stage_dir),'size_bytes':os.path.getsize(path),'sha256':sha256_file(path)})
    rows.sort(key=lambda x:x['relative_path']); return rows


def create_zip(stage_dir,zip_path):
    progress('Creating Stage ZIP...')
    with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,allowZip64=True) as archive:
        count=0
        for root,dirs,files in os.walk(stage_dir):
            for filename in files:
                path=os.path.join(root,filename); archive.write(path,os.path.relpath(path,os.path.dirname(stage_dir))); count+=1
                if count%100==0: progress('ZIP files: %d'%count)
    return {'path':zip_path,'size_bytes':os.path.getsize(zip_path),'sha256':sha256_file(zip_path)}


def make_gate(selected,before,after,outputs,errors,temp_jobs):
    safety=compare_states(before,after); gate=OrderedDict([
        ('RUN_STAGE',RUN_STAGE),('TARGET_MODELS_RESOLVED',selected),('CURRENT_CAE_PATH_MATCH',same_path(before['cae_path'],EXPECTED_CAE_PATH)),('TEMP_JOBS_CLEANED',len(temp_jobs)==0),('MODEL_KEYS_UNCHANGED',safety['MODEL_KEYS_UNCHANGED']),('PERMANENT_JOB_KEYS_UNCHANGED',safety['PERMANENT_JOB_KEYS_UNCHANGED']),('MODEL_REPOSITORY_COUNTS_UNCHANGED',safety['MODEL_REPOSITORY_COUNTS_UNCHANGED']),('CAE_SAVED',False),('ANALYSIS_SUBMITTED',False),('MANUAL_REVIEW_REQUIRED',True),('MODEL_BUILD_AUTHORIZED',False),
    ])
    if RUN_STAGE=='A': gate['STAGE_A_COMPLETE']=bool(outputs.get('cae_summary')); gate['SELECTED_INP_EXPORTS_ATTEMPTED']=(not STAGE_A_EXPORT_INPUTS) or set(outputs.get('input_exports',{}))==set(selected)
    elif RUN_STAGE=='B': gate['SELECTED_MODEL_GEOMETRY_COMPLETE']=set(outputs)==set(selected)
    elif RUN_STAGE=='C': gate['SELECTED_MODEL_REGIONS_COMPLETE']=set(outputs)==set(selected)
    elif RUN_STAGE=='D':
        gate['CLOSURE_ONLY_MODE']=bool(
            outputs.get('closure_only_mode',False)
        )
        gate['SELECTED_MODEL_CLOSURE_INPUTS_RESOLVED']=(
            set(outputs.get('models',{}))==set(selected)
        )
        gate['SELECTED_MODEL_COMPARISON_COMPLETE']=(
            'comparison' in outputs
        )
        targeted=outputs.get('targeted_geometry_closure',{})
        checks=targeted.get('closure_checks',{})
        gate['TARGETED_GEOMETRY_CLOSURE_COMPLETE']=bool(targeted)
        gate['T360_STEEL_SHELL_IS_SUBSET_OF_T120']=bool(
            checks.get('T360_STEEL_SHELL_IS_SUBSET_OF_T120',False)
        )
        gate['T120_GS_PART27_EQUAL_TO_OLD_T120']=bool(
            checks.get('T120_GS_PART27_EQUAL_TO_OLD_T120',False)
        )
        gate['TARGET_GEOMETRY_CHAIN_CLOSED']=bool(
            checks.get('TARGET_GEOMETRY_CHAIN_CLOSED',False)
        )
    bools=[value for key,value in gate.items() if isinstance(value,bool) and key not in ['CAE_SAVED','ANALYSIS_SUBMITTED','MANUAL_REVIEW_REQUIRED','MODEL_BUILD_AUTHORIZED']]
    gate['FORENSIC_STAGE_PASS']=all(bools) and not errors
    return gate


def render_summary(summary):
    lines = [
        u'=' * 110,
        u'UCFT FORENSIC SCANNER v2.7 - STAGE %s CLOSURE ONLY' % RUN_STAGE,
        u'=' * 110,
    ]

    for key, value in summary.items():
        lines.extend([
            u'',
            safe_text(key).upper(),
            u'-' * 110,
            safe_text(value),
        ])

    return u'\n'.join(lines) + u'\n'


def main():
    if RUN_STAGE not in ['A','B','C','D']: raise RuntimeError('RUN_STAGE must be A, B, C or D.')
    if not os.path.isdir(ROOT_DIR): raise RuntimeError('ROOT_DIR does not exist: %s'%ROOT_DIR)
    if not os.path.isdir(OUTPUT_ROOT): raise RuntimeError('OUTPUT_ROOT does not exist: %s'%OUTPUT_ROOT)
    before=capture_state()
    if not same_path(before['cae_path'],EXPECTED_CAE_PATH): raise RuntimeError('Wrong current CAE.\nExpected: %s\nActual: %s'%(EXPECTED_CAE_PATH,before['cae_path']))
    selected=resolve_models(before['model_keys']); folder,stage_dir,zip_path=unique_paths(); ensure_dir(stage_dir); progress('Output: %s'%stage_dir); progress('Selected: %s'%selected)
    temp_jobs=set(); errors=[]; warnings=[]; outputs=OrderedDict(); cwd=os.getcwd(); start=time.time(); zip_record=None
    try:
        if RUN_STAGE=='A': outputs=run_stage_a(stage_dir,selected,before,temp_jobs)
        elif RUN_STAGE=='B': outputs=run_stage_b(stage_dir,selected)
        elif RUN_STAGE=='C': outputs=run_stage_c(stage_dir,selected)
        elif RUN_STAGE=='D': outputs=run_stage_d(stage_dir,selected)
    except Exception as error:
        add_error(errors,'STAGE_%s'%RUN_STAGE,error)
        progress('STAGE ERROR: %s'%safe_text(error))
        progress(traceback.format_exc())
    finally:
        progress('Cleaning temporary Jobs...')
        for job_name in list(temp_jobs):
            if job_name in repo_keys(mdb.jobs):
                try: del mdb.jobs[job_name]; temp_jobs.discard(job_name)
                except Exception as error: add_error(errors,'TEMP_JOB_CLEANUP:%s'%job_name,error)
        try: os.chdir(cwd)
        except Exception as error: add_error(errors,'RESTORE_CWD',error)
        after=capture_state(); gate=make_gate(selected,before,after,outputs,errors,temp_jobs)
        summary={'scanner_name':'UCFT_ABAQUS_CURRENT_STATE_FORENSIC_SCANNER','scanner_version':'2.7','schema_version':SCHEMA_VERSION,'run_stage':RUN_STAGE,'selected_models':selected,'stage_directory':stage_dir,'planned_zip_path':zip_path,'start_state':before,'end_state':after,'stage_outputs':outputs,'warnings':warnings,'errors':errors,'elapsed_seconds_before_hash_and_zip':time.time()-start,'fixed_boundaries':{'CAE_SAVED':False,'ANALYSIS_SUBMITTED':False,'MANUAL_REVIEW_REQUIRED':True,'MODEL_BUILD_AUTHORIZED':False}}
        write_json(os.path.join(stage_dir,'00_STAGE_GATE.json'),gate); write_json(os.path.join(stage_dir,'00_STAGE_SUMMARY.json'),summary); write_text(os.path.join(stage_dir,'00_STAGE_SUMMARY.txt'),render_summary(summary))
        write_csv(os.path.join(stage_dir,'GENERATED_FILES_SHA256.csv'),['relative_path','size_bytes','sha256'],generated_hashes(stage_dir))
        if CREATE_STAGE_ZIP:
            try:
                zip_record=create_zip(stage_dir,zip_path); write_text(zip_path+'.sha256.txt','path=%s\nsize_bytes=%s\nsha256=%s\n'%(zip_record['path'],zip_record['size_bytes'],zip_record['sha256']))
            except Exception as error: add_error(errors,'ZIP_CREATION',error)
        progress('='*90); progress('STAGE %s FINISHED'%RUN_STAGE); progress('FORENSIC_STAGE_PASS = %s'%gate['FORENSIC_STAGE_PASS']); progress('MANUAL_REVIEW_REQUIRED = TRUE'); progress('MODEL_BUILD_AUTHORIZED = FALSE'); progress('CAE_SAVED = FALSE'); progress('ANALYSIS_SUBMITTED = FALSE'); progress('Stage directory: %s'%stage_dir)
        if zip_record is not None: progress('Stage ZIP: %s'%zip_record['path']); progress('ZIP SHA-256: %s'%zip_record['sha256'])
        progress('='*90)


try:
    main()
except Exception as fatal_error:
    print('='*110); print('FORENSIC SCANNER v2.1 FATAL ERROR'); print(safe_str(fatal_error)); print(traceback.format_exc()); print('No CAE save/saveAs was called.'); print('No Data Check or analysis was submitted.'); print('MODEL_BUILD_AUTHORIZED = FALSE'); print('='*110)