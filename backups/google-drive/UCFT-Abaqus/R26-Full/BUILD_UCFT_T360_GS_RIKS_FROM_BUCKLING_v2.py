# -*- coding: mbcs -*-
"""
Native T360 GS elastoplastic Static-Riks builder for Abaqus/CAE R2019x.

Source Model : UCFT_T360_GS_BUCKLE
Source .fil  : C:\03SCI\abaqus-UCFT test\new temp\Job_UCFT_T360_GS_BUCKLE.fil
Target Model : UCFT_T360_GS_RIKS
Target Job   : Job_UCFT_T360_GS_RIKS

Locked route:
- native Model copy;
- material and geometric nonlinearity;
- Static Riks, NLGEOM=ON;
- Mode 1 imperfection, scale 4.125 mm;
- RP_LOAD_GS U3 reference displacement +15 mm;
- 20 CPUs / 20 domains;
- no save and no submission.

v2 correction:
- UC141 hardening/stiffening are audited through the
  ConcreteDamagedPlasticity child-object hierarchy.
"""
from __future__ import print_function

from abaqus import mdb
from abaqusConstants import *

import datetime
import hashlib
import os
import re
import sys
import traceback

ROOT = r'C:\03SCI\abaqus-UCFT test'
WORK = os.path.join(ROOT, 'new temp')
EXPECTED_CAE = os.path.join(ROOT, 'GS_boundary.cae')

SOURCE_MODEL = 'UCFT_T360_GS_BUCKLE'
SOURCE_JOB = 'Job_UCFT_T360_GS_BUCKLE'
TARGET_MODEL = 'UCFT_T360_GS_RIKS'
TARGET_JOB = 'Job_UCFT_T360_GS_RIKS'
STEP = 'Step-1'

RP_LOAD = 'RP_LOAD_GS'
RP_FIX = 'RP_FIX_GS'
LOAD_BC = 'BC-1'
FIX_BC = 'BC-2'
BODY_BC = 'BC-4'
UNIT_LOAD = 'LOAD_RP_LOAD_GS_UNIT_CF3'

FIL_BASENAME = SOURCE_JOB
FIL_PATH = os.path.join(WORK, FIL_BASENAME + '.fil')
ODB_PATH = os.path.join(WORK, FIL_BASENAME + '.odb')

MODE = 1
IMPERF_SCALE = 4.125
U3_REF = 15.0
INITIAL_ARC = 0.01
MIN_ARC = 1.0e-7
MAX_ARC = 0.05
TOTAL_ARC = 1.0
MAX_LPF = 1.2
MAX_INC = 1000
NUM_CPUS = 20
NUM_DOMAINS = 20
MEMORY = 90

EXPECTED_SOURCE = {
    'parts': 5,
    'instances': 28,
    'zero_instances': 0,
    'constraints': 47,
    'interactions': 12,
    'properties': 2,
    'bcs': 3,
    'loads': 1,
    'steps': 1,
}
EXPECTED_TARGET = dict(EXPECTED_SOURCE)
EXPECTED_TARGET['loads'] = 0

REMOVE_HEADS = [
    '*IMPERFECTION', '*CONFLICTS', '*NODE FILE', '*EL FILE',
    '*ELEMENT FILE', '*CLOAD', '*BUCKLE', '*OUTPUT',
    '*NODE OUTPUT', '*ELEMENT OUTPUT', '*CONTACT OUTPUT',
    '*ENERGY OUTPUT', '*MODAL OUTPUT',
]

OUTPUT_BLOCK = (
    '** T360 GS nonlinear elastoplastic outputs\n'
    '*Output, field, frequency=10\n'
    '*Node Output\n'
    'U, RF\n'
    '*Element Output, directions=YES\n'
    'S, LE, PE, PEEQ, PEMAG, DAMAGEC, DAMAGET, DAMAGESHR\n'
    '*Contact Output\n'
    'CSTRESS, CDISP\n'
    '*Output, history, frequency=1\n'
    '*Energy Output\n'
    'ALLIE, ALLSE, ALLPD, ETOTAL\n'
    '*Node Output, nset=RP_LOAD_GS\n'
    'U3, RF3\n'
    '*Node Output, nset=RP_FIX_GS\n'
    'U3, RF3\n'
)


def s(value):
    try:
        return str(value)
    except Exception:
        try:
            return repr(value)
        except Exception:
            return '<unprintable>'


def ga(obj, name, default=None):
    try:
        return getattr(obj, name)
    except Exception:
        return default


def keys(repo):
    try:
        return list(repo.keys())
    except Exception:
        return []


def n(value):
    try:
        return len(value)
    except Exception:
        return 0


def stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def progress(text):
    print('[%s][T360 GS RIKS] %s' % (
        datetime.datetime.now().strftime('%H:%M:%S'), text))


def write_new(path, text):
    if os.path.exists(path):
        raise RuntimeError('Refusing to overwrite: %s' % path)
    with open(path, 'wb') as f:
        if sys.version_info[0] < 3:
            f.write(text)
        else:
            f.write(text.encode('utf-8'))


def read_text(path):
    raw = open(path, 'rb').read()
    for enc in ['utf-8', 'mbcs', 'latin-1']:
        try:
            return raw.decode(enc)
        except Exception:
            pass
    return s(raw)


def sha256(path):
    h = hashlib.sha256()
    f = open(path, 'rb')
    try:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    finally:
        f.close()
    return h.hexdigest().upper()


def model_counts(model):
    a = model.rootAssembly
    active = 0
    zero = 0
    for name in keys(a.instances):
        inst = a.instances[name]
        if n(ga(inst, 'nodes', [])) or n(ga(inst, 'elements', [])):
            active += 1
        else:
            zero += 1
    steps = len([x for x in keys(model.steps) if s(x).upper() != 'INITIAL'])
    return {
        'parts': n(keys(model.parts)),
        'instances': active,
        'zero_instances': zero,
        'constraints': n(keys(model.constraints)),
        'interactions': n(keys(model.interactions)),
        'properties': n(keys(model.interactionProperties)),
        'bcs': n(keys(model.boundaryConditions)),
        'loads': n(keys(model.loads)),
        'steps': steps,
        'materials': n(keys(model.materials)),
        'sections': n(keys(model.sections)),
    }


def cp_ids(model):
    result = []
    for name in keys(model.interactions):
        match = re.search(r'CP-(\d+)', s(name), re.I)
        if match:
            result.append(int(match.group(1)))
    result.sort()
    return result


def find_ci(repo, wanted):
    for name in keys(repo):
        if s(name).upper() == s(wanted).upper():
            return name
    return None


def material_audit(model):
    """
    Audit nonlinear material definitions without changing them.

    Abaqus stores ConcreteCompressionHardening and
    ConcreteTensionStiffening as child objects of the
    ConcreteDamagedPlasticity object, rather than as direct
    Material attributes.
    """
    errors = []
    data = {}

    for wanted in ['Q355', 'Q355-200', 'Q355-355']:
        name = find_ci(model.materials, wanted)

        if name is None:
            errors.append(
                'Missing steel material: %s' % wanted
            )
            continue

        mat = model.materials[name]
        elastic = ga(mat, 'elastic', None) is not None
        plastic = ga(mat, 'plastic', None) is not None

        data[name] = {
            'elastic': elastic,
            'plastic': plastic,
            'material_repr': s(mat),
        }

        if not elastic or not plastic:
            errors.append(
                '%s must contain Elastic and Plastic.'
                % name
            )

    name = find_ci(model.materials, 'UC141')

    if name is None:
        errors.append(
            'Missing UHPC material: UC141'
        )
    else:
        mat = model.materials[name]
        cdp = ga(
            mat,
            'concreteDamagedPlasticity',
            None,
        )

        elastic = ga(mat, 'elastic', None) is not None
        cdp_present = cdp is not None

        compression_hardening = (
            ga(
                cdp,
                'concreteCompressionHardening',
                None,
            )
            if cdp_present
            else None
        )
        tension_stiffening = (
            ga(
                cdp,
                'concreteTensionStiffening',
                None,
            )
            if cdp_present
            else None
        )
        compression_damage = (
            ga(
                cdp,
                'concreteCompressionDamage',
                None,
            )
            if cdp_present
            else None
        )
        tension_damage = (
            ga(
                cdp,
                'concreteTensionDamage',
                None,
            )
            if cdp_present
            else None
        )

        checks = {
            'elastic': elastic,
            'concreteDamagedPlasticity': cdp_present,
            'concreteCompressionHardening': (
                compression_hardening is not None
            ),
            'concreteTensionStiffening': (
                tension_stiffening is not None
            ),
        }

        data[name] = {
            'checks': checks,
            'access_path': (
                'material.concreteDamagedPlasticity.'
                'concreteCompressionHardening / '
                'concreteTensionStiffening'
            ),
            'material_repr': s(mat),
            'cdp_repr': s(cdp),
            'compression_hardening_repr': s(
                compression_hardening
            ),
            'tension_stiffening_repr': s(
                tension_stiffening
            ),
            'compression_damage_present': (
                compression_damage is not None
            ),
            'tension_damage_present': (
                tension_damage is not None
            ),
        }

        for item in checks:
            if not checks[item]:
                errors.append(
                    '%s missing %s through the correct '
                    'ConcreteDamagedPlasticity child-object path.'
                    % (
                        name,
                        item,
                    )
                )

    return {
        'pass': not errors,
        'errors': errors,
        'data': data,
    }


def preflight():
    errors = []
    data = {
        'current_cae': s(ga(mdb, 'pathName', '')),
        'models': sorted(keys(mdb.models)),
        'jobs': sorted(keys(mdb.jobs)),
    }
    current = os.path.normcase(os.path.abspath(data['current_cae']))
    expected = os.path.normcase(os.path.abspath(EXPECTED_CAE))
    if current != expected:
        errors.append('Current CAE=%s; expected=%s.' % (data['current_cae'], EXPECTED_CAE))
    if SOURCE_MODEL not in keys(mdb.models):
        errors.append('Missing source Model: %s.' % SOURCE_MODEL)
    if SOURCE_JOB not in keys(mdb.jobs):
        errors.append('Missing source Job: %s.' % SOURCE_JOB)
    if TARGET_MODEL in keys(mdb.models):
        errors.append('Target Model already exists: %s.' % TARGET_MODEL)
    if TARGET_JOB in keys(mdb.jobs):
        errors.append('Target Job already exists: %s.' % TARGET_JOB)
    target_inp = os.path.join(WORK, TARGET_JOB + '.inp')
    if os.path.exists(target_inp):
        errors.append('Target input already exists: %s.' % target_inp)
    if not os.path.isfile(FIL_PATH) or os.path.getsize(FIL_PATH) <= 0:
        errors.append('Missing or empty buckling .fil: %s.' % FIL_PATH)
    if errors:
        return {'pass': False, 'errors': errors, 'data': data}

    model = mdb.models[SOURCE_MODEL]
    counts = model_counts(model)
    data['source_counts'] = counts
    for item in EXPECTED_SOURCE:
        if counts.get(item) != EXPECTED_SOURCE[item]:
            errors.append('Source %s=%s; expected=%s.' % (
                item, s(counts.get(item)), s(EXPECTED_SOURCE[item])))
    if sorted(keys(model.boundaryConditions)) != ['BC-1', 'BC-2', 'BC-4']:
        errors.append('Unexpected source BC names: %s.' % s(sorted(keys(model.boundaryConditions))))
    if sorted(keys(model.loads)) != [UNIT_LOAD]:
        errors.append('Unexpected source Load names: %s.' % s(sorted(keys(model.loads))))
    if STEP not in keys(model.steps):
        errors.append('Missing source Step-1.')
    else:
        step = model.steps[STEP]
        if s(ga(step, 'procedureType', '')).upper() != 'BUCKLE':
            errors.append('Source Step is not BUCKLE.')
        try:
            if int(ga(step, 'numEigen', -1)) != 10:
                errors.append('Source numEigen is not 10.')
        except Exception:
            errors.append('Source numEigen is unreadable.')
    if cp_ids(model) != list(range(45, 57)):
        errors.append('Source Contact Pair IDs are not CP45-CP56.')
    source_job = mdb.jobs[SOURCE_JOB]
    data['source_job'] = {
        'model': s(ga(source_job, 'model', '')),
        'status': s(ga(source_job, 'status', '')),
        'numCpus': ga(source_job, 'numCpus', None),
        'numDomains': ga(source_job, 'numDomains', None),
    }
    data['buckling_files'] = {
        FIL_PATH: {'size': os.path.getsize(FIL_PATH), 'sha256': sha256(FIL_PATH)},
        ODB_PATH: {'exists': os.path.isfile(ODB_PATH), 'size': os.path.getsize(ODB_PATH) if os.path.isfile(ODB_PATH) else None},
    }
    return {'pass': not errors, 'errors': errors, 'data': data}


def delete_outputs(model):
    removed = {'field': sorted(keys(model.fieldOutputRequests)),
               'history': sorted(keys(model.historyOutputRequests))}
    for name in removed['field']:
        del model.fieldOutputRequests[name]
    for name in removed['history']:
        del model.historyOutputRequests[name]
    return removed


def convert_native(model):
    log = {}
    if UNIT_LOAD in keys(model.loads):
        del model.loads[UNIT_LOAD]
    log['removed_unit_load'] = UNIT_LOAD
    log['removed_outputs'] = delete_outputs(model)
    if STEP not in keys(model.steps):
        raise RuntimeError('Copied Buckle Step is missing.')
    del model.steps[STEP]
    a = model.rootAssembly
    if RP_LOAD not in keys(a.sets):
        raise RuntimeError('Missing RP_LOAD_GS Set.')
    model.StaticRiksStep(
        name=STEP,
        previous='Initial',
        nlgeom=ON,
        maxNumInc=MAX_INC,
        initialArcInc=INITIAL_ARC,
        minArcInc=MIN_ARC,
        maxArcInc=MAX_ARC,
        totalArcLength=TOTAL_ARC,
        maxLPF=MAX_LPF,
        nodeOn=ON,
        region=a.sets[RP_LOAD],
        dof=3,
        maximumDisplacement=U3_REF,
        matrixStorage=UNSYMMETRIC,
    )
    model.boundaryConditions[LOAD_BC].setValuesInStep(
        stepName=STEP, u3=U3_REF)
    model.rootAssembly.regenerate()
    log['riks'] = {
        'nlgeom': 'ON', 'maxNumInc': MAX_INC,
        'initialArcInc': INITIAL_ARC, 'minArcInc': MIN_ARC,
        'maxArcInc': MAX_ARC, 'totalArcLength': TOTAL_ARC,
        'maxLPF': MAX_LPF, 'region': RP_LOAD, 'dof': 3,
        'maximumDisplacement': U3_REF,
        'matrixStorage': 'UNSYMMETRIC',
    }
    return log


def native_target_audit(model):
    errors = []
    data = {'counts': model_counts(model),
            'bcs': sorted(keys(model.boundaryConditions)),
            'loads': sorted(keys(model.loads))}
    for item in EXPECTED_TARGET:
        if data['counts'].get(item) != EXPECTED_TARGET[item]:
            errors.append('Target %s=%s; expected=%s.' % (
                item, s(data['counts'].get(item)), s(EXPECTED_TARGET[item])))
    if data['bcs'] != ['BC-1', 'BC-2', 'BC-4']:
        errors.append('Unexpected target BC names.')
    if data['loads']:
        errors.append('Target must contain no Cload objects.')
    step = model.steps[STEP]
    data['step'] = {
        'procedureType': s(ga(step, 'procedureType', '')),
        'nlgeom': s(ga(step, 'nlgeom', '')),
        'maxNumInc': ga(step, 'maxNumInc', None),
        'initialArcInc': ga(step, 'initialArcInc', None),
        'minArcInc': ga(step, 'minArcInc', None),
        'maxArcInc': ga(step, 'maxArcInc', None),
        'totalArcLength': ga(step, 'totalArcLength', None),
        'maxLPF': ga(step, 'maxLPF', None),
        'maximumDisplacement': ga(step, 'maximumDisplacement', None),
        'matrixStorage': s(ga(step, 'matrixStorage', '')),
    }
    if data['step']['procedureType'].upper() != 'STATIC_RIKS':
        errors.append('Target Step is not STATIC_RIKS.')
    return {'pass': not errors, 'errors': errors, 'data': data}


def is_keyword(line):
    text = s(line).lstrip()
    return text.startswith('*') and not text.startswith('**')


def head(line):
    text = s(line).strip()
    if not is_keyword(text):
        return ''
    return text.split(',', 1)[0].strip().upper()


def first(block):
    text = s(block)
    return text.lstrip().splitlines()[0] if text.strip() else ''


def remove_blocks(kb, wanted):
    removed = []
    blocks = list(kb.sieBlocks)
    for index in range(len(blocks) - 1, -1, -1):
        h = head(first(blocks[index]))
        if h in wanted:
            removed.append({'index': index, 'head': h})
            kb.replace(index, '** Removed during T360 GS Riks finalization: %s\n' % h)
    removed.reverse()
    return removed


def find_index(kb, wanted):
    for index, block in enumerate(list(kb.sieBlocks)):
        if head(first(block)) == wanted:
            return index
    return None


def insert_before(kb, wanted, text):
    index = find_index(kb, wanted)
    if index is None:
        raise RuntimeError('Missing keyword insertion anchor: %s.' % wanted)
    position = max(0, index - 1)
    kb.insert(position, text)
    return {'anchor': wanted, 'anchor_index': index, 'insert_position': position}


def finalize_keywords(model):
    kb = model.keywordBlock
    kb.synchVersions()
    result = {'synchVersions_calls': 1}
    result['removed'] = remove_blocks(kb, REMOVE_HEADS)
    imperf = (
        '** Mode-1 imperfection from solved T360 GS buckling job\n'
        '*Imperfection, file=%s, step=1\n'
        '%d, %.12g\n' % (FIL_BASENAME, MODE, IMPERF_SCALE)
    )
    result['imperfection_insert'] = insert_before(kb, '*STEP', imperf)
    result['output_insert'] = insert_before(kb, '*END STEP', OUTPUT_BLOCK)
    return result


def split_blocks(text):
    result = []
    current = []
    for line in text.splitlines():
        if is_keyword(line) and current:
            result.append(current)
            current = [line]
        else:
            current.append(line)
    if current:
        result.append(current)
    return result


def data_lines(block):
    return [x.strip() for x in block[1:]
            if x.strip() and not x.strip().startswith('**')]


def count_head(blocks, wanted):
    return len([b for b in blocks if b and head(b[0]) == wanted])


def input_audit(path):
    text = read_text(path)
    upper = text.upper()
    blocks = split_blocks(text)
    errors = []
    counts = {}
    for wanted in ['*STEP', '*STATIC', '*BUCKLE', '*IMPERFECTION',
                   '*CLOAD', '*NODE FILE', '*CONFLICTS', '*OUTPUT',
                   '*NODE OUTPUT', '*ELEMENT OUTPUT', '*CONTACT OUTPUT',
                   '*ENERGY OUTPUT']:
        counts[wanted] = count_head(blocks, wanted)
    riks_blocks = [b for b in blocks if b and head(b[0]) == '*STATIC'
                   and 'RIKS' in b[0].upper()]
    imperf_blocks = [b for b in blocks if b and head(b[0]) == '*IMPERFECTION']
    boundary = []
    for b in blocks:
        if b and head(b[0]) == '*BOUNDARY':
            for line in data_lines(b):
                tokens = [x.strip() for x in line.split(',')]
                if len(tokens) >= 2:
                    try:
                        d1 = int(float(tokens[1]))
                        d2 = int(float(tokens[2])) if len(tokens) > 2 and tokens[2] else d1
                        value = float(tokens[3]) if len(tokens) > 3 and tokens[3] else None
                        boundary.append({'region': tokens[0], 'd1': d1, 'd2': d2,
                                         'value': value, 'line': line})
                    except Exception:
                        pass
    if counts['*STEP'] != 1:
        errors.append('*Step count=%d; expected=1.' % counts['*STEP'])
    if len(riks_blocks) != 1:
        errors.append('*Static, Riks count=%d; expected=1.' % len(riks_blocks))
    for unwanted in ['*BUCKLE', '*CLOAD', '*NODE FILE', '*CONFLICTS']:
        if counts[unwanted] != 0:
            errors.append('%s remains in final input.' % unwanted)
    if len(imperf_blocks) != 1:
        errors.append('*Imperfection count=%d; expected=1.' % len(imperf_blocks))
    else:
        header = imperf_blocks[0][0]
        lines = data_lines(imperf_blocks[0])
        if FIL_BASENAME.upper() not in header.upper() or 'STEP=1' not in header.replace(' ', '').upper():
            errors.append('Imperfection header is incorrect: %s.' % header)
        if not lines:
            errors.append('Imperfection data line is missing.')
        else:
            tokens = [x.strip() for x in lines[0].split(',')]
            try:
                if int(float(tokens[0])) != MODE or abs(float(tokens[1]) - IMPERF_SCALE) > 1.0e-12:
                    errors.append('Imperfection mode/scale is incorrect: %s.' % lines[0])
            except Exception:
                errors.append('Imperfection data is unreadable: %s.' % lines[0])
    first_step = next((i for i, line in enumerate(text.splitlines(), 1)
                       if head(line) == '*STEP'), None)
    first_imp = next((i for i, line in enumerate(text.splitlines(), 1)
                      if head(line) == '*IMPERFECTION'), None)
    if first_step is None or first_imp is None or first_imp >= first_step:
        errors.append('*Imperfection is not before first *Step.')
    load_u3 = [r for r in boundary if r['region'].upper() == RP_LOAD
               and r['d1'] <= 3 <= r['d2'] and r['value'] is not None
               and abs(r['value'] - U3_REF) <= 1.0e-12]
    if not load_u3:
        errors.append('RP_LOAD_GS DOF3=+15 mm was not found.')
    required = ['U', 'RF', 'S', 'LE', 'PEEQ', 'DAMAGEC', 'DAMAGET',
                'CSTRESS', 'CDISP', 'ALLIE', 'ALLSE', 'ALLPD', 'ETOTAL']
    output_tokens = {}
    for token in required:
        present = re.search(r'(^|[\s,])' + re.escape(token) + r'([\s,]|$)', upper) is not None
        output_tokens[token] = present
        if not present:
            errors.append('Missing output token: %s.' % token)
    for marker in ['*DYNAMIC', '*FIXED MASS SCALING', '*VARIABLE MASS SCALING',
                   '*MASS SCALING', '*BULK VISCOSITY', 'NFORC']:
        if marker in upper:
            errors.append('Forbidden marker remains: %s.' % marker)
    return {'pass': not errors, 'errors': errors,
            'data': {'path': path, 'size': os.path.getsize(path),
                     'sha256': sha256(path), 'counts': counts,
                     'riks_blocks': riks_blocks,
                     'imperfection_blocks': imperf_blocks,
                     'rp_load_u3': load_u3,
                     'output_tokens': output_tokens}}


def create_job():
    return mdb.Job(
        name=TARGET_JOB,
        model=TARGET_MODEL,
        description=('T360 GS elastoplastic Static-Riks; Mode-1 imperfection '
                     '4.125 mm; RP_LOAD_GS U3=+15 mm; 20 CPUs; not submitted.'),
        type=ANALYSIS,
        memory=MEMORY,
        memoryUnits=PERCENTAGE,
        getMemoryFromAnalysis=True,
        numCpus=NUM_CPUS,
        numDomains=NUM_DOMAINS,
        scratch=WORK,
    )


def map_lines(value, indent=''):
    lines = []
    if value is None:
        return [indent + 'NONE']
    if isinstance(value, dict):
        for key in sorted(value.keys()):
            item = value[key]
            if isinstance(item, dict):
                lines.append(indent + s(key) + ':')
                lines.extend(map_lines(item, indent + '  '))
            else:
                lines.append(indent + s(key) + ': ' + s(item))
    else:
        lines.append(indent + s(value))
    return lines


def report_text(status, pre, materials, conversion, native_audit,
                keyword_audit, inp_audit, job_data, operations,
                rollback, failure, initial_models, initial_jobs):
    sep = '=' * 118
    lines = [sep, 'UCFT T360 GS ELASTOPLASTIC STATIC-RIKS BUILD AUDIT v1',
             'Status: %s' % status, 'Time: %s' % s(datetime.datetime.now()), sep, '']
    lines += ['ROUTE', '-' * 118,
              'Source Model: %s' % SOURCE_MODEL,
              'Target Model: %s' % TARGET_MODEL,
              'Target Job: %s' % TARGET_JOB,
              'Static Riks; NLGEOM=ON; Mode 1 x 4.125 mm; U3=+15 mm;',
              '20 CPUs / 20 domains.', '']
    lines += ['SAFETY', '-' * 118,
              'Source Model/Job edited: FALSE', 'openMdb: FALSE',
              'ModelFromInputFile: FALSE', 'JobFromInputFile: FALSE',
              'CAE save/saveAs: FALSE', 'Data Check submitted: FALSE',
              'Full analysis submitted: FALSE', '']
    for title, value in [
        ('SOURCE PREFLIGHT', pre), ('MATERIAL NONLINEARITY', materials),
        ('NATIVE CONVERSION', conversion), ('TARGET AUDIT BEFORE SYNC', native_audit),
        ('KEYWORDBLOCK FINALIZATION', keyword_audit),
        ('WRITTEN INPUT AUDIT', inp_audit), ('MODEL-BASED JOB', job_data)]:
        lines += [title, '-' * 118]
        lines += map_lines(value, '  ')
        lines.append('')
    lines += ['OPERATIONS', '-' * 118]
    lines += ['- ' + s(x) for x in operations] if operations else ['NONE']
    lines += ['', 'REPOSITORIES', '-' * 118,
              'Initial Models: %s' % s(initial_models),
              'Final Models: %s' % s(sorted(keys(mdb.models))),
              'Initial Jobs: %s' % s(initial_jobs),
              'Final Jobs: %s' % s(sorted(keys(mdb.jobs))), '',
              'ROLLBACK', '-' * 118]
    lines += ['- ' + s(x) for x in rollback] if rollback else ['NONE']
    lines += ['', 'FAILURE', '-' * 118, failure if failure else 'NONE', '',
              'FINAL DECISION', '-' * 118]
    if status == 'PASS':
        lines += ['T360_GS_ELASTOPLASTIC_RIKS_BUILD_PASS = TRUE',
                  'TARGET_MODEL_CREATED = TRUE', 'MODEL_BASED_JOB_CREATED = TRUE',
                  'KEYWORDBLOCK_SYNCHVERSIONS_COUNT = 1',
                  'DATACHECK_AUTHORIZED = TRUE', 'FULL_ANALYSIS_AUTHORIZED = FALSE',
                  'NEXT_ACTION = SAVE_CAE_MANUALLY_THEN_RUN_RIKS_DATACHECK']
    else:
        lines += ['T360_GS_ELASTOPLASTIC_RIKS_BUILD_PASS = FALSE',
                  'DATACHECK_AUTHORIZED = FALSE', 'FULL_ANALYSIS_AUTHORIZED = FALSE',
                  'NEXT_ACTION = DIAGNOSE_BUILD_FAILURE']
    lines += ['CAE_SAVED_BY_SCRIPT = FALSE', 'ANALYSIS_SUBMITTED = FALSE', sep]
    return '\n'.join(lines) + '\n'


def main():
    if not os.path.isdir(WORK):
        os.makedirs(WORK)
    audit_path = os.path.join(WORK, 'UCFT_T360_GS_ELASTOPLASTIC_RIKS_BUILD_AUDIT_v2_%s.txt' % stamp())
    inp_path = os.path.join(WORK, TARGET_JOB + '.inp')
    initial_models = sorted(keys(mdb.models))
    initial_jobs = sorted(keys(mdb.jobs))
    created_model = False
    created_job = False
    operations = []
    rollback = []
    pre = materials = conversion = native_audit = keyword_audit = inp_audit = job_data = None
    failure = None
    cwd = os.getcwd()
    try:
        progress('Validating solved buckling source...')
        pre = preflight()
        if not pre['pass']:
            raise RuntimeError('Source preflight failed:\n' + '\n'.join(pre['errors']))
        progress('Auditing Q355 plasticity and UC141 CDP...')
        materials = material_audit(mdb.models[SOURCE_MODEL])
        if not materials['pass']:
            raise RuntimeError('Material audit failed:\n' + '\n'.join(materials['errors']))
        progress('Copying native buckling Model...')
        mdb.Model(name=TARGET_MODEL, objectToCopy=mdb.models[SOURCE_MODEL])
        created_model = True
        operations.append('Copied %s -> %s.' % (SOURCE_MODEL, TARGET_MODEL))
        target = mdb.models[TARGET_MODEL]
        progress('Replacing Buckle Step with elastoplastic Static Riks...')
        conversion = convert_native(target)
        operations.append('Removed unit Cload and created Riks reference displacement.')
        native_audit = native_target_audit(target)
        if not native_audit['pass']:
            raise RuntimeError('Native target audit failed:\n' + '\n'.join(native_audit['errors']))
        progress('Synchronizing KeywordBlock once and inserting imperfection...')
        keyword_audit = finalize_keywords(target)
        operations.append('Inserted *Imperfection and clean nonlinear outputs.')
        progress('Creating 20-CPU model-based Job...')
        job = create_job()
        created_job = True
        job_data = {'model': s(ga(job, 'model', '')),
                    'numCpus': ga(job, 'numCpus', None),
                    'numDomains': ga(job, 'numDomains', None),
                    'scratch': s(ga(job, 'scratch', ''))}
        if job_data['model'] != TARGET_MODEL:
            raise RuntimeError('Target Job is not bound to target Model.')
        if job_data['numCpus'] != NUM_CPUS or job_data['numDomains'] != NUM_DOMAINS:
            raise RuntimeError('Job processor settings are not 20 CPUs / 20 domains.')
        os.chdir(WORK)
        progress('Writing input for audit only; no submission...')
        job.writeInput(consistencyChecking=OFF)
        os.chdir(cwd)
        if not os.path.isfile(inp_path):
            raise RuntimeError('Written input missing: %s.' % inp_path)
        inp_audit = input_audit(inp_path)
        if not inp_audit['pass']:
            raise RuntimeError('Written input audit failed:\n' + '\n'.join(inp_audit['errors']))
        if sorted(keys(mdb.models)) != sorted(initial_models + [TARGET_MODEL]):
            raise RuntimeError('Unexpected Model repository mutation.')
        if sorted(keys(mdb.jobs)) != sorted(initial_jobs + [TARGET_JOB]):
            raise RuntimeError('Unexpected Job repository mutation.')
        write_new(audit_path, report_text(
            'PASS', pre, materials, conversion, native_audit, keyword_audit,
            inp_audit, job_data, operations, rollback, failure,
            initial_models, initial_jobs))
        print('=' * 118)
        print('UCFT T360 GS ELASTOPLASTIC STATIC-RIKS MODEL BUILD: PASS')
        print('Target Model: %s' % TARGET_MODEL)
        print('Model-based Job: %s' % TARGET_JOB)
        print('Imperfection: Mode 1, scale=4.125 mm, file=%s.fil' % FIL_BASENAME)
        print('Reference displacement: RP_LOAD_GS U3=+15 mm')
        print('Processors: 20 CPUs / 20 domains')
        print('Written input: %s' % inp_path)
        print('Audit: %s' % audit_path)
        print('DATACHECK_AUTHORIZED = TRUE')
        print('FULL_ANALYSIS_AUTHORIZED = FALSE')
        print('CAE_SAVED_BY_SCRIPT = FALSE')
        print('ANALYSIS_SUBMITTED = FALSE')
        print('=' * 118)
    except Exception:
        failure = traceback.format_exc()
        try:
            os.chdir(cwd)
        except Exception:
            pass
        if created_job and TARGET_JOB in keys(mdb.jobs):
            try:
                del mdb.jobs[TARGET_JOB]
                rollback.append('Deleted current-run target Job.')
            except Exception as exc:
                rollback.append('Could not delete target Job: %s' % s(exc))
        if created_model and TARGET_MODEL in keys(mdb.models):
            try:
                del mdb.models[TARGET_MODEL]
                rollback.append('Deleted current-run target Model.')
            except Exception as exc:
                rollback.append('Could not delete target Model: %s' % s(exc))
        try:
            write_new(audit_path, report_text(
                'FAIL', pre, materials, conversion, native_audit, keyword_audit,
                inp_audit, job_data, operations, rollback, failure,
                initial_models, initial_jobs))
        except Exception:
            pass
        print('=' * 118)
        print('UCFT T360 GS ELASTOPLASTIC STATIC-RIKS MODEL BUILD: FAIL')
        print(failure)
        print('Audit: %s' % audit_path)
        print('Source buckling Model/Job were not modified.')
        print('DATACHECK_AUTHORIZED = FALSE')
        print('FULL_ANALYSIS_AUTHORIZED = FALSE')
        print('CAE_SAVED_BY_SCRIPT = FALSE')
        print('ANALYSIS_SUBMITTED = FALSE')
        print('=' * 118)


main()
