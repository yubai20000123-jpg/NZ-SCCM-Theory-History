# -*- coding: ascii -*-
from abaqus import mdb
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_5_MATERIAL_SECTION_TYPE_'
    'INVENTORY_PREFLIGHT_PROBE_REV2.py')
SCRIPT_REVISION = 2

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

MODEL_TARGETS = (
    ('T120_NATIVE', 'Buckle-Test-T120-0707'),
    ('T360_NATIVE', 'Buckle-Test-T120-360-0707'),
    ('T120_ANALYSIS', 'UCFT_T120_GS_EXPLICIT'),
    ('T360_ANALYSIS', 'UCFT_T360_GS_EXPLICIT'),
)

MATERIAL_BOUNDARY_KEYWORDS = (
    '*AMPLITUDE',
    '*ASSEMBLY',
    '*BEAM GENERAL SECTION',
    '*BEAM SECTION',
    '*BOUNDARY',
    '*CONTACT',
    '*CONTACT CONTROLS',
    '*CONTACT INITIALIZATION',
    '*CONTACT PAIR',
    '*CONTACT PROPERTY ASSIGNMENT',
    '*COUPLING',
    '*DASHPOT',
    '*DISTRIBUTING COUPLING',
    '*ELEMENT',
    '*ELSET',
    '*EMBEDDED ELEMENT',
    '*END ASSEMBLY',
    '*END INSTANCE',
    '*END PART',
    '*END STEP',
    '*EQUATION',
    '*FIELD',
    '*GASKET SECTION',
    '*HEADING',
    '*INITIAL CONDITIONS',
    '*INSTANCE',
    '*INTERACTION',
    '*KINEMATIC COUPLING',
    '*MASS',
    '*MEMBRANE SECTION',
    '*MPC',
    '*NODE',
    '*NSET',
    '*ORIENTATION',
    '*OUTPUT',
    '*PART',
    '*PREPRINT',
    '*PROFILE',
    '*RESTART',
    '*RIGID BODY',
    '*ROTARY INERTIA',
    '*SECTION CONTROLS',
    '*SHELL GENERAL SECTION',
    '*SHELL SECTION',
    '*SOLID SECTION',
    '*SPRING',
    '*STEP',
    '*SURFACE',
    '*SURFACE INTERACTION',
    '*TIE',
    '*TRUSS SECTION',
)

KNOWN_MATERIAL_OPTION_KEYWORDS = (
    '*ACOUSTIC MEDIUM',
    '*BRITTLE CRACKING',
    '*CAP CREEP',
    '*CAP HARDENING',
    '*CAP PLASTICITY',
    '*CAST IRON COMPRESSION HARDENING',
    '*CAST IRON PLASTICITY',
    '*CAST IRON TENSION HARDENING',
    '*CLAY HARDENING',
    '*CLAY PLASTICITY',
    '*COMBINED HARDENING',
    '*CONCRETE',
    '*CONCRETE COMPRESSION DAMAGE',
    '*CONCRETE COMPRESSION HARDENING',
    '*CONCRETE DAMAGED PLASTICITY',
    '*CONCRETE TENSION DAMAGE',
    '*CONCRETE TENSION STIFFENING',
    '*CONDUCTIVITY',
    '*CREEP',
    '*CRUSHABLE FOAM',
    '*CRUSHABLE FOAM HARDENING',
    '*CYCLIC HARDENING',
    '*DAMAGE EVOLUTION',
    '*DAMAGE INITIATION',
    '*DAMAGE STABILIZATION',
    '*DAMPING',
    '*DEFORMATION PLASTICITY',
    '*DENSITY',
    '*DEPVAR',
    '*DIELECTRIC',
    '*DIFFUSIVITY',
    '*DRUCKER PRAGER',
    '*DRUCKER PRAGER CREEP',
    '*DRUCKER PRAGER HARDENING',
    '*ELASTIC',
    '*ELECTRICAL CONDUCTIVITY',
    '*EOS',
    '*EXPANSION',
    '*FAIL STRESS',
    '*FAILURE RATIOS',
    '*FLUID LEAKOFF',
    '*GAP FLOW',
    '*GASKET BEHAVIOR',
    '*GASKET MEMBRANE ELASTICITY',
    '*GASKET THICKNESS BEHAVIOR',
    '*GASKET TRANSVERSE SHEAR',
    '*GEL',
    '*HEAT GENERATION',
    '*HYPERELASTIC',
    '*HYPERFOAM',
    '*HYPOELASTIC',
    '*INELASTIC HEAT FRACTION',
    '*JOHNSON COOK',
    '*JOULE HEAT FRACTION',
    '*LATENT HEAT',
    '*LOW DENSITY FOAM',
    '*MAGNETIC PERMEABILITY',
    '*MOHR COULOMB',
    '*MOHR COULOMB HARDENING',
    '*MOISTURE SWELLING',
    '*MULLINS EFFECT',
    '*NO COMPRESSION',
    '*NO TENSION',
    '*PERMEABILITY',
    '*PIEZOELECTRIC',
    '*PLASTIC',
    '*PORE FLUID EXPANSION',
    '*POROUS BULK MODULI',
    '*POROUS ELASTIC',
    '*POROUS FAILURE CRITERIA',
    '*POROUS METAL PLASTICITY',
    '*RATE DEPENDENT',
    '*REGULARIZATION',
    '*SHEAR FAILURE',
    '*SHEAR RETENTION',
    '*SOLUBILITY',
    '*SORPTION',
    '*SPECIFIC HEAT',
    '*SWELLING',
    '*TENSION CUTOFF',
    '*TENSION STIFFENING',
    '*USER DEFINED FIELD',
    '*USER MATERIAL',
    '*USER OUTPUT VARIABLES',
    '*VISCOELASTIC',
    '*VISCOSITY',
    '*VISCOUS',
)

CURRENT_STAGE = 'INITIALIZE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL_NAME = 'NONE'
CURRENT_MATERIAL_NAME = 'NONE'
CURRENT_SECTION_NAME = 'NONE'
CURRENT_PART_NAME = 'NONE'
CURRENT_KEYWORD_BLOCK_INDEX = -1


class AuditContractError(Exception):
    pass


def set_context(
        stage,
        object_type,
        model_name,
        material_name,
        section_name,
        part_name,
        keyword_block_index):

    global CURRENT_STAGE
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL_NAME
    global CURRENT_MATERIAL_NAME
    global CURRENT_SECTION_NAME
    global CURRENT_PART_NAME
    global CURRENT_KEYWORD_BLOCK_INDEX

    CURRENT_STAGE = stage
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL_NAME = model_name
    CURRENT_MATERIAL_NAME = material_name
    CURRENT_SECTION_NAME = section_name
    CURRENT_PART_NAME = part_name
    CURRENT_KEYWORD_BLOCK_INDEX = keyword_block_index


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def scalar_text(value):
    if value is None:
        return 'None'
    return str(value)


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort()
    return tuple(keys)


def type_name(value):
    return type(value).__name__


def type_qualified_name(value):
    value_type = type(value)
    return '%s.%s' % (
        value_type.__module__,
        value_type.__name__)


def sequence_text(values):
    if not values:
        return 'NONE'
    return ';'.join([
        scalar_text(value) for value in values])


def count_signature_text(counts):
    rendered = []

    for key in sorted(counts.keys()):
        rendered.append(
            '%s=%d' % (
                key,
                counts[key]))

    return sequence_text(rendered)


def keyword_header(block_text):
    for line in block_text.splitlines():
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        if stripped.startswith('*'):
            return stripped.upper()

        return ''

    return ''


def keyword_name(header):
    if not header:
        return ''

    return header.split(',')[0].strip()


def keyword_parameter(
        header,
        parameter_name):

    if not header:
        return None

    fields = header.split(',')
    requested = parameter_name.upper()

    index = 1

    while index < len(fields):
        field = fields[index].strip()

        if '=' in field:
            name_value = field.split('=', 1)
            name = name_value[0].strip().upper()
            value = name_value[1].strip()

            if name == requested:
                if (
                        len(value) >= 2 and
                        value[0] == '"' and
                        value[-1] == '"'):
                    value = value[1:-1]

                return value

        index += 1

    return None


def keyword_data_line_count(block_text):
    header_seen = False
    count = 0

    for line in block_text.splitlines():
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith('**'):
            continue

        if not header_seen:
            if stripped.startswith('*'):
                header_seen = True
            continue

        if stripped.startswith('*'):
            break

        count += 1

    return count


def is_boundary_keyword(keyword_name_value):
    for boundary in MATERIAL_BOUNDARY_KEYWORDS:
        if keyword_name_value == boundary:
            return True

    return False


def is_known_material_option(keyword_name_value):
    for candidate in KNOWN_MATERIAL_OPTION_KEYWORDS:
        if keyword_name_value == candidate:
            return True

    return False


def part_assignment_snapshot(part):
    records = []
    assignment_index = 0

    while assignment_index < len(
            part.sectionAssignments):

        assignment = part.sectionAssignments[
            assignment_index]

        records.append((
            str(assignment.sectionName),
            str(assignment.suppressed),
            float(assignment.offset),
            str(assignment.offsetType),
            str(assignment.offsetField),
            str(assignment.thicknessAssignment),
            str(assignment.region),
        ))

        assignment_index += 1

    return tuple(records)


def capture_snapshot():
    snapshot = {
        'model_names': sorted_keys(mdb.models),
        'job_names': sorted_keys(mdb.jobs),
        'mdb_path_name': str(mdb.pathName),
        'working_directory': os.getcwd(),
        'models': {},
    }

    for model_label, model_name in MODEL_TARGETS:
        model = mdb.models[model_name]
        material_records = []
        section_records = []
        part_records = []

        for material_name in sorted_keys(
                model.materials):
            material_object = model.materials[
                material_name]

            material_records.append((
                material_name,
                type_qualified_name(
                    material_object),
                str(material_object.name),
                str(material_object.description),
                str(
                    material_object.materialIdentifier),
            ))

        for section_name in sorted_keys(
                model.sections):
            section_object = model.sections[
                section_name]

            section_records.append((
                section_name,
                type_qualified_name(
                    section_object),
                str(section_object.name),
            ))

        for part_name in sorted_keys(
                model.parts):
            part = model.parts[part_name]

            part_records.append((
                part_name,
                len(part.sectionAssignments),
                part_assignment_snapshot(part),
            ))

        keyword_block = model.keywordBlock

        snapshot['models'][model_label] = (
            model_name,
            tuple(material_records),
            tuple(section_records),
            tuple(part_records),
            str(keyword_block.edited),
            float(keyword_block.lastSynchCount),
            tuple(keyword_block.sieBlocks),
        )

    return snapshot


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
        (
            'MODEL_NAMES_UNCHANGED',
            before_snapshot['model_names'] ==
            after_snapshot['model_names'],
        ),
        (
            'JOB_NAMES_UNCHANGED',
            before_snapshot['job_names'] ==
            after_snapshot['job_names'],
        ),
        (
            'MDB_PATH_NAME_UNCHANGED',
            before_snapshot['mdb_path_name'] ==
            after_snapshot['mdb_path_name'],
        ),
        (
            'WORKING_DIRECTORY_UNCHANGED',
            before_snapshot['working_directory'] ==
            after_snapshot['working_directory'],
        ),
        (
            'MATERIAL_SECTION_ASSIGNMENT_'
            'KEYWORDBLOCK_STATE_UNCHANGED',
            before_snapshot['models'] ==
            after_snapshot['models'],
        ),
    )

    all_pass = True

    for check_name, check_value in checks:
        print('%s=%s' % (
            check_name,
            yes_no(check_value)))

        if not check_value:
            all_pass = False

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else 'FAIL'))

    return all_pass


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'MDB',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('EXACT_TARGET_VALIDATION_BEGIN')
    print('EXPECTED_CAE_PATH=%s' % (
        EXPECTED_CAE_PATH))
    print('ACTUAL_CAE_PATH=%s' % (
        str(mdb.pathName)))

    path_match = (
        os.path.normcase(
            os.path.normpath(str(mdb.pathName))) ==
        os.path.normcase(
            os.path.normpath(
                EXPECTED_CAE_PATH)))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))

    all_pass = path_match

    for model_label, model_name in MODEL_TARGETS:
        present = model_name in mdb.models.keys()

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present)))

        if not present:
            all_pass = False

    print('EXACT_TARGET_VALIDATION=%s' % (
        'PASS' if all_pass else 'FAIL'))
    print('EXACT_TARGET_VALIDATION_END')

    if not all_pass:
        raise AuditContractError(
            'EXACT_TARGET_VALIDATION_FAILED')


def inventory_material_repository(
        model_label,
        model_name):

    set_context(
        'INVENTORY_MATERIAL_REPOSITORY',
        'MaterialRepository',
        model_name,
        'NONE',
        'NONE',
        'NONE',
        -1)

    model = mdb.models[model_name]
    material_names = sorted_keys(
        model.materials)
    runtime_type_counts = {}
    records = {}

    print('MATERIAL_REPOSITORY_INVENTORY_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_COUNT=%d' % (
        len(material_names)))
    print('MATERIAL_NAMES=%s' % (
        sequence_text(material_names)))

    for material_name in material_names:
        set_context(
            'READ_MATERIAL_BASE_MEMBERS',
            'Material',
            model_name,
            material_name,
            'NONE',
            'NONE',
            -1)

        material_object = model.materials[
            material_name]
        runtime_type = type_qualified_name(
            material_object)
        short_type = type_name(
            material_object)

        runtime_type_counts[short_type] = (
            runtime_type_counts.get(
                short_type, 0) + 1)

        record = {
            'name': str(material_object.name),
            'repository_key': material_name,
            'runtime_type': runtime_type,
            'description':
                str(material_object.description),
            'materialIdentifier':
                str(
                    material_object.materialIdentifier),
        }

        records[material_name] = record

        print('MATERIAL_BASE_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('MATERIAL_REPOSITORY_KEY=%s' % (
            material_name))
        print('MATERIAL_RUNTIME_TYPE=%s' % (
            runtime_type))
        print('MATERIAL_NAME_MEMBER=%s' % (
            record['name']))
        print('MATERIAL_NAME_MATCHES_REPOSITORY_KEY=%s' % yes_no(
            record['name'] ==
            material_name))
        print('DESCRIPTION=%s' % (
            record['description']))
        print('MATERIAL_IDENTIFIER=%s' % (
            record['materialIdentifier']))
        print('MATERIAL_OPTION_MEMBER_INVENTORY='
              'NOT_AUDITED_IN_THIS_PROBE')
        print('MATERIAL_BASE_RECORD_END')

    print('MATERIAL_RUNTIME_TYPE_COUNTS=%s' % (
        count_signature_text(
            runtime_type_counts)))
    print('MATERIAL_REPOSITORY_INVENTORY_END')

    return {
        'names': material_names,
        'runtime_type_counts':
            runtime_type_counts,
        'records': records,
    }


def section_reference_counts(model):
    counts = {}

    for part_name in sorted_keys(
            model.parts):
        part = model.parts[part_name]

        assignment_index = 0

        while assignment_index < len(
                part.sectionAssignments):

            assignment = part.sectionAssignments[
                assignment_index]
            section_name = str(
                assignment.sectionName)

            counts[section_name] = (
                counts.get(section_name, 0) + 1)

            assignment_index += 1

    return counts


def inventory_section_repository(
        model_label,
        model_name):

    set_context(
        'INVENTORY_SECTION_REPOSITORY',
        'SectionRepository',
        model_name,
        'NONE',
        'NONE',
        'NONE',
        -1)

    model = mdb.models[model_name]
    section_names = sorted_keys(
        model.sections)
    runtime_type_counts = {}
    records = {}
    reference_counts = section_reference_counts(
        model)

    print('SECTION_REPOSITORY_INVENTORY_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SECTION_COUNT=%d' % (
        len(section_names)))
    print('SECTION_NAMES=%s' % (
        sequence_text(section_names)))

    for section_name in section_names:
        set_context(
            'READ_SECTION_BASE_MEMBERS',
            'Section',
            model_name,
            'NONE',
            section_name,
            'NONE',
            -1)

        section_object = model.sections[
            section_name]
        runtime_type = type_qualified_name(
            section_object)
        short_type = type_name(
            section_object)

        runtime_type_counts[short_type] = (
            runtime_type_counts.get(
                short_type, 0) + 1)

        reference_count = reference_counts.get(
            section_name, 0)

        record = {
            'repository_key': section_name,
            'name': str(section_object.name),
            'runtime_type': runtime_type,
            'short_type': short_type,
            'reference_count': reference_count,
        }

        records[section_name] = record

        print('SECTION_BASE_RECORD_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('SECTION_REPOSITORY_KEY=%s' % (
            section_name))
        print('SECTION_RUNTIME_TYPE=%s' % (
            runtime_type))
        print('SECTION_NAME_MEMBER=%s' % (
            record['name']))
        print('SECTION_NAME_MATCHES_REPOSITORY_KEY=%s' % yes_no(
            record['name'] ==
            section_name))
        print('SECTION_ASSIGNMENT_REFERENCE_COUNT=%d' % (
            reference_count))
        print('SECTION_TYPE_SPECIFIC_MEMBERS_AUDITED=NO')
        print('SECTION_BASE_RECORD_END')

    print('SECTION_RUNTIME_TYPE_COUNTS=%s' % (
        count_signature_text(
            runtime_type_counts)))
    print('SECTION_REPOSITORY_INVENTORY_END')

    return {
        'names': section_names,
        'runtime_type_counts':
            runtime_type_counts,
        'records': records,
    }


def close_material_context(
        model_label,
        model_name,
        material_name,
        material_record,
        reason):

    if material_name is None:
        return

    material_record['closure_reason'] = reason

    print('MATERIAL_KEYWORD_CONTEXT_END')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('MATERIAL_NAME=%s' % material_name)
    print('CANDIDATE_KEYWORD_COUNT=%d' % (
        len(material_record['candidates'])))
    print('KNOWN_CANDIDATE_COUNT=%d' % (
        material_record['known_count']))
    print('UNCLASSIFIED_CANDIDATE_COUNT=%d' % (
        material_record['unclassified_count']))
    print('MATERIAL_CONTEXT_CLOSURE_REASON=%s' % (
        reason))


def inventory_keyword_material_candidates(
        model_label,
        model_name,
        material_repository_names):

    set_context(
        'INVENTORY_KEYWORD_MATERIAL_CANDIDATES',
        'KeywordBlock',
        model_name,
        'NONE',
        'NONE',
        'NONE',
        -1)

    model = mdb.models[model_name]
    keyword_block = model.keywordBlock
    sie_blocks = keyword_block.sieBlocks

    container_valid = (
        isinstance(sie_blocks, tuple) or
        isinstance(sie_blocks, list))
    initialized = (
        container_valid and
        len(sie_blocks) > 0)

    parsed_materials = {}
    parsed_order = []
    current_material_name = None
    current_material_record = None
    unscoped_keyword_headers = []

    print('KEYWORD_MATERIAL_INVENTORY_BEGIN')
    print('MODEL_LABEL=%s' % model_label)
    print('MODEL_NAME=%s' % model_name)
    print('SIEBLOCKS_RUNTIME_TYPE=%s' % (
        type_qualified_name(sie_blocks)))
    print('SIEBLOCKS_CONTAINER_CONTRACT=%s' % yes_no(
        container_valid))
    print('KEYWORDBLOCK_EDITED=%s' % (
        keyword_block.edited))
    print('KEYWORDBLOCK_LAST_SYNCH_COUNT=%s' % (
        keyword_block.lastSynchCount))
    print('SIEBLOCK_COUNT=%d' % (
        len(sie_blocks)
        if container_valid else -1))
    print('KEYWORDBLOCK_INITIALIZED=%s' % yes_no(
        initialized))
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')

    if container_valid:
        block_index = 0

        while block_index < len(sie_blocks):
            set_context(
                'READ_KEYWORD_BLOCK_ENTRY',
                'KeywordBlock.sieBlocks',
                model_name,
                current_material_name
                if current_material_name is not None
                else 'NONE',
                'NONE',
                'NONE',
                block_index)

            block_text = sie_blocks[block_index]

            if type_name(block_text) != 'str':
                raise AuditContractError(
                    'SIEBLOCK_ENTRY_NOT_STRING')

            header = keyword_header(block_text)
            name_value = keyword_name(header)

            if not name_value:
                block_index += 1
                continue

            if name_value == '*MATERIAL':
                close_material_context(
                    model_label,
                    model_name,
                    current_material_name,
                    current_material_record,
                    'NEXT_MATERIAL')

                material_name = keyword_parameter(
                    header,
                    'NAME')

                if material_name is None:
                    raise AuditContractError(
                        'MATERIAL_KEYWORD_NAME_NOT_RESOLVED')

                if material_name in parsed_materials:
                    raise AuditContractError(
                        'DUPLICATE_MATERIAL_KEYWORD_CONTEXT')

                current_material_name = material_name
                current_material_record = {
                    'start_block_index': block_index,
                    'candidates': [],
                    'known_count': 0,
                    'unclassified_count': 0,
                    'closure_reason': 'NOT_CLOSED',
                }

                parsed_materials[
                    current_material_name] = (
                        current_material_record)
                parsed_order.append(
                    current_material_name)

                print('MATERIAL_KEYWORD_CONTEXT_BEGIN')
                print('MODEL_LABEL=%s' % model_label)
                print('MODEL_NAME=%s' % model_name)
                print('MATERIAL_NAME=%s' % (
                    current_material_name))
                print('MATERIAL_START_BLOCK_INDEX=%d' % (
                    block_index))
                print('MATERIAL_NAME_PRESENT_IN_REPOSITORY=%s' % yes_no(
                    current_material_name in
                    material_repository_names))

            elif current_material_name is not None:
                if is_boundary_keyword(name_value):
                    close_material_context(
                        model_label,
                        model_name,
                        current_material_name,
                        current_material_record,
                        'BOUNDARY:%s' % name_value)

                    current_material_name = None
                    current_material_record = None
                    unscoped_keyword_headers.append((
                        block_index,
                        name_value,
                    ))

                else:
                    known_candidate = (
                        is_known_material_option(
                            name_value))

                    candidate_record = {
                        'block_index': block_index,
                        'header': header,
                        'keyword_name': name_value,
                        'data_line_count':
                            keyword_data_line_count(
                                block_text),
                        'known_candidate':
                            known_candidate,
                    }

                    current_material_record[
                        'candidates'].append(
                            candidate_record)

                    if known_candidate:
                        current_material_record[
                            'known_count'] += 1
                    else:
                        current_material_record[
                            'unclassified_count'] += 1

                    print('MATERIAL_KEYWORD_CANDIDATE='
                          'MATERIAL=%s|BLOCK_INDEX=%d|'
                          'KEYWORD_NAME=%s|DATA_LINE_COUNT=%d|'
                          'CLASSIFICATION=%s|HEADER=%s' %
                          (
                              current_material_name,
                              block_index,
                              name_value,
                              candidate_record[
                                  'data_line_count'],
                              'KNOWN_MATERIAL_OPTION_OR_SUBOPTION'
                              if known_candidate
                              else 'UNCLASSIFIED_WITHIN_MATERIAL_CONTEXT',
                              header,
                          ))

            else:
                unscoped_keyword_headers.append((
                    block_index,
                    name_value,
                ))

            block_index += 1

    close_material_context(
        model_label,
        model_name,
        current_material_name,
        current_material_record,
        'END_OF_SIEBLOCKS')

    parsed_names = tuple(parsed_order)
    parsed_name_set = set(parsed_names)
    repository_name_set = set(
        material_repository_names)

    repository_coverage = (
        parsed_name_set ==
        repository_name_set)

    repository_only_material_names = tuple(sorted(
        repository_name_set -
        parsed_name_set))
    keyword_only_material_names = tuple(sorted(
        parsed_name_set -
        repository_name_set))
    parsed_material_subset_contract = (
        len(keyword_only_material_names) == 0)

    unclassified_count = 0
    candidate_keyword_names = {}

    for material_name in parsed_order:
        material_record = parsed_materials[
            material_name]

        unclassified_count += (
            material_record[
                'unclassified_count'])

        for candidate in material_record[
                'candidates']:

            keyword_value = candidate[
                'keyword_name']

            candidate_keyword_names[
                keyword_value] = (
                    candidate_keyword_names.get(
                        keyword_value, 0) + 1)

    print('PARSED_MATERIAL_COUNT=%d' % (
        len(parsed_names)))
    print('PARSED_MATERIAL_NAMES=%s' % (
        sequence_text(parsed_names)))
    print('MATERIAL_REPOSITORY_KEYWORD_NAME_COVERAGE=%s' % yes_no(
        repository_coverage))
    print('REPOSITORY_ONLY_MATERIAL_NAMES=%s' % (
        sequence_text(
            repository_only_material_names)))
    print('KEYWORD_ONLY_MATERIAL_NAMES=%s' % (
        sequence_text(
            keyword_only_material_names)))
    print('PARSED_MATERIALS_SUBSET_OF_REPOSITORY=%s' % yes_no(
        parsed_material_subset_contract))
    print('REPOSITORY_ONLY_MATERIAL_CLASSIFICATION='
          'PENDING_SECTION_MATERIAL_LINK_AUDIT')
    print('MATERIAL_KEYWORD_CANDIDATE_TYPE_COUNTS=%s' % (
        count_signature_text(
            candidate_keyword_names)))
    print('UNCLASSIFIED_MATERIAL_CONTEXT_KEYWORD_COUNT=%d' % (
        unclassified_count))
    print('UNSCOPED_KEYWORD_HEADER_COUNT=%d' % (
        len(unscoped_keyword_headers)))

    if initialized:
        print('MATERIAL_BEHAVIOR_KEYWORD_INVENTORY_STATUS='
              'AVAILABLE_FROM_EXISTING_SIEBLOCKS')
    else:
        print('MATERIAL_BEHAVIOR_KEYWORD_INVENTORY_STATUS='
              'UNAVAILABLE_UNINITIALIZED_SIEBLOCKS')

    print('MATERIAL_BEHAVIOR_DIRECT_MDB_MEMBER_'
          'INVENTORY_AUDITED=NO')
    print('KEYWORD_MATERIAL_INVENTORY_END')

    initialized_contract = True

    if initialized:
        initialized_contract = (
            parsed_material_subset_contract and
            unclassified_count == 0)

    return {
        'container_valid': container_valid,
        'initialized': initialized,
        'parsed_material_names':
            parsed_names,
        'repository_coverage':
            repository_coverage,
        'repository_only_material_names':
            repository_only_material_names,
        'keyword_only_material_names':
            keyword_only_material_names,
        'parsed_material_subset_contract':
            parsed_material_subset_contract,
        'candidate_keyword_names':
            candidate_keyword_names,
        'unclassified_count':
            unclassified_count,
        'initialized_contract':
            initialized_contract,
    }


def repository_name_type_map(
        records,
        names):

    result = {}

    for name in names:
        result[name] = records[name][
            'runtime_type']

    return result


def compare_name_type_maps(
        left_map,
        right_map):

    left_names = set(left_map.keys())
    right_names = set(right_map.keys())
    shared_names = tuple(sorted(
        left_names & right_names))
    left_only_names = tuple(sorted(
        left_names - right_names))
    right_only_names = tuple(sorted(
        right_names - left_names))

    shared_type_match = True

    for name in shared_names:
        if left_map[name] != right_map[name]:
            shared_type_match = False

    exact_match = (
        shared_type_match and
        len(left_only_names) == 0 and
        len(right_only_names) == 0)

    return {
        'exact_match': exact_match,
        'shared_type_match': shared_type_match,
        'shared_names': shared_names,
        'left_only_names': left_only_names,
        'right_only_names': right_only_names,
    }


def compare_model_inventories(
        model_results):

    print('CROSS_MODEL_INVENTORY_COMPARISON_BEGIN')

    material_maps = {}
    section_maps = {}

    for model_label in model_results:
        material_result = model_results[
            model_label]['materials']
        section_result = model_results[
            model_label]['sections']

        material_maps[model_label] = (
            repository_name_type_map(
                material_result['records'],
                material_result['names']))

        section_maps[model_label] = (
            repository_name_type_map(
                section_result['records'],
                section_result['names']))

    native_material = compare_name_type_maps(
        material_maps['T120_NATIVE'],
        material_maps['T360_NATIVE'])
    analysis_material = compare_name_type_maps(
        material_maps['T120_ANALYSIS'],
        material_maps['T360_ANALYSIS'])
    native_section = compare_name_type_maps(
        section_maps['T120_NATIVE'],
        section_maps['T360_NATIVE'])
    analysis_section = compare_name_type_maps(
        section_maps['T120_ANALYSIS'],
        section_maps['T360_ANALYSIS'])
    t120_material = compare_name_type_maps(
        material_maps['T120_NATIVE'],
        material_maps['T120_ANALYSIS'])
    t360_material = compare_name_type_maps(
        material_maps['T360_NATIVE'],
        material_maps['T360_ANALYSIS'])

    comparison_records = (
        ('T120_T360_NATIVE_MATERIAL', native_material),
        ('T120_T360_ANALYSIS_MATERIAL', analysis_material),
        ('T120_T360_NATIVE_SECTION', native_section),
        ('T120_T360_ANALYSIS_SECTION', analysis_section),
        ('T120_NATIVE_ANALYSIS_MATERIAL', t120_material),
        ('T360_NATIVE_ANALYSIS_MATERIAL', t360_material),
    )

    for comparison_label, result in comparison_records:
        print('INVENTORY_NAME_TYPE_COMPARISON_BEGIN')
        print('COMPARISON_LABEL=%s' % comparison_label)
        print('EXACT_NAME_TYPE_SIGNATURE_MATCH=%s' % yes_no(
            result['exact_match']))
        print('SHARED_NAME_TYPE_SIGNATURE_MATCH=%s' % yes_no(
            result['shared_type_match']))
        print('SHARED_NAMES=%s' % sequence_text(
            result['shared_names']))
        print('LEFT_ONLY_NAMES=%s' % sequence_text(
            result['left_only_names']))
        print('RIGHT_ONLY_NAMES=%s' % sequence_text(
            result['right_only_names']))
        print('INVENTORY_NAME_TYPE_COMPARISON_END')

    print('REPOSITORY_NAME_DIFFERENCE_IS_INVENTORY_FINDING='
          'YES_NOT_AUTOMATIC_FAILURE')
    print('CROSS_MODEL_INVENTORY_COMPARISON_END')

    return {
        'native_material': native_material,
        'analysis_material': analysis_material,
        'native_section': native_section,
        'analysis_section': analysis_section,
        't120_material': t120_material,
        't360_material': t360_material,
    }



def evaluate_inventory_contracts(
        model_results,
        comparison_result):

    set_context(
        'EVALUATE_MODULE_5_INVENTORY_CONTRACTS',
        'AuditContract',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    repository_inventory_complete = True
    keyword_runtime_contract = True
    initialized_keyword_contract = True
    initialized_model_count = 0
    uninitialized_model_count = 0
    repository_only_findings = []

    for model_label in sorted(
            model_results.keys()):

        result = model_results[model_label]

        if len(result['materials']['names']) == 0:
            repository_inventory_complete = False

        if len(result['sections']['names']) == 0:
            repository_inventory_complete = False

        keyword_result = result['keywords']

        if not keyword_result['container_valid']:
            keyword_runtime_contract = False

        if keyword_result['initialized']:
            initialized_model_count += 1

            if not keyword_result['initialized_contract']:
                initialized_keyword_contract = False

            for material_name in keyword_result[
                    'repository_only_material_names']:
                repository_only_findings.append((
                    model_label,
                    material_name,
                ))
        else:
            uninitialized_model_count += 1

    native_shared_material_types_match = comparison_result[
        'native_material']['shared_type_match']
    analysis_material_exact_match = comparison_result[
        'analysis_material']['exact_match']
    native_section_exact_match = comparison_result[
        'native_section']['exact_match']
    analysis_section_exact_match = comparison_result[
        'analysis_section']['exact_match']

    required_runtime_contracts_pass = (
        repository_inventory_complete and
        keyword_runtime_contract and
        initialized_keyword_contract and
        native_shared_material_types_match and
        analysis_material_exact_match and
        native_section_exact_match and
        analysis_section_exact_match)

    behavior_inventory_complete_across_all_models = (
        uninitialized_model_count == 0)

    type_specific_probe_authorized = (
        required_runtime_contracts_pass and
        initialized_model_count >= 1)

    rendered_repository_only_findings = []

    for model_label, material_name in repository_only_findings:
        rendered_repository_only_findings.append(
            '%s:%s' % (model_label, material_name))

    print('MODULE_5_INVENTORY_CONTRACT_SUMMARY_BEGIN')
    print('REPOSITORY_INVENTORY_COMPLETE=%s' % yes_no(
        repository_inventory_complete))
    print('KEYWORDBLOCK_RUNTIME_CONTRACT=%s' % yes_no(
        keyword_runtime_contract))
    print('INITIALIZED_KEYWORD_INVENTORY_CONTRACT=%s' % yes_no(
        initialized_keyword_contract))
    print('INITIALIZED_MODEL_COUNT=%d' % initialized_model_count)
    print('UNINITIALIZED_MODEL_COUNT=%d' % uninitialized_model_count)
    print('REPOSITORY_ONLY_MATERIAL_FINDINGS=%s' % sequence_text(
        rendered_repository_only_findings))
    print('REPOSITORY_ONLY_MATERIALS_ARE_AUTOMATIC_FAILURE=NO')
    print('REPOSITORY_ONLY_MATERIAL_SECTION_LINK_AUDITED=NO')
    print('T120_T360_NATIVE_SHARED_MATERIAL_TYPES_MATCH=%s' % yes_no(
        native_shared_material_types_match))
    print('T120_T360_ANALYSIS_MATERIAL_EXACT_MATCH=%s' % yes_no(
        analysis_material_exact_match))
    print('T120_T360_NATIVE_SECTION_EXACT_MATCH=%s' % yes_no(
        native_section_exact_match))
    print('T120_T360_ANALYSIS_SECTION_EXACT_MATCH=%s' % yes_no(
        analysis_section_exact_match))
    print('MATERIAL_BEHAVIOR_KEYWORD_INVENTORY_'
          'COMPLETE_ACROSS_ALL_MODELS=%s' % yes_no(
              behavior_inventory_complete_across_all_models))
    print('MODULE_5_INVENTORY_REQUIRED_RUNTIME_'
          'CONTRACTS_PASS=%s' % yes_no(
              required_runtime_contracts_pass))
    print('TYPE_SPECIFIC_MEMBER_PREFLIGHT_AUTHORIZED=%s' % yes_no(
        type_specific_probe_authorized))
    print('MODULE_5_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_5_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('OPEN_EVIDENCE_BOUNDARY_1='
          'T360_ANALYSIS_KEYWORDBLOCK_UNINITIALIZED')
    print('OPEN_EVIDENCE_BOUNDARY_2='
          'REPOSITORY_ONLY_MATERIAL_SECTION_LINK_PENDING')
    print('NEXT_STEP='
          'GENERATE_MODULE_5_TYPE_SPECIFIC_MEMBER_'
          'PREFLIGHT_PROBE_AFTER_REV2_PASS')
    print('MODULE_5_INVENTORY_CONTRACT_SUMMARY_END')

    return {
        'required_runtime_contracts_pass':
            required_runtime_contracts_pass,
        'type_specific_probe_authorized':
            type_specific_probe_authorized,
        'behavior_inventory_complete_across_all_models':
            behavior_inventory_complete_across_all_models,
    }



def print_header():
    print('MODULE_5_MATERIAL_SECTION_TYPE_'
          'INVENTORY_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % SCRIPT_NAME)
    print('SCRIPT_REVISION=%d' % SCRIPT_REVISION)
    print('MODULE_NAME='
          'MATERIAL_SECTION_AND_CONSTITUTIVE_CONTRACT')
    print('PROBE_SCOPE='
          'MATERIAL_REPOSITORY_SECTION_REPOSITORY_'
          'RUNTIME_TYPES_AND_KEYWORD_BEHAVIOR_CANDIDATES')
    print('PREVIOUS_MODULE_STATE='
          'MODULE_1_MODULE_2_MODULE_3_MODULE_4_PASS')
    print('READ_ONLY_AUDIT=YES')
    print('MATERIAL_OPTION_GENERIC_CONTAINER_EXPECTED=NO')
    print('MATERIAL_OPTION_DISCOVERY_METHOD='
          'EXISTING_KEYWORDBLOCK_CANDIDATE_HEADERS')
    print('REVISION_1_STRICT_REPOSITORY_KEYWORD_'
          'EQUALITY_GATE=SUPERSEDED')
    print('REVISION_2_KEYWORD_MATERIAL_GATE='
          'PARSED_NAMES_SUBSET_OF_REPOSITORY')
    print('REPOSITORY_ONLY_MATERIAL_POLICY='
          'RECORD_AND_DEFER_SECTION_LINK_CLASSIFICATION')
    print('CROSS_MODEL_REPOSITORY_DIFFERENCE_POLICY='
          'INVENTORY_FINDING_NOT_AUTOMATIC_FAILURE')
    print('SECTION_TYPE_DISCOVERY_METHOD='
          'SECTION_REPOSITORY_RUNTIME_OBJECT_TYPES')
    print('DIRECT_TYPE_SPECIFIC_MEMBER_ACCESS_ATTEMPTED=NO')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('MATERIAL_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_MODIFICATION_ATTEMPTED=NO')
    print('SECTION_ASSIGNMENT_MODIFICATION_ATTEMPTED=NO')
    print('FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('MODULE_5_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_5_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_success_footer(
        decision_result,
        read_only_pass):

    print('MODULE_5_MATERIAL_SECTION_TYPE_'
          'INVENTORY_PREFLIGHT_COMPLETED_SUCCESSFULLY')
    print('MODULE_5_INVENTORY_REQUIRED_RUNTIME_'
          'CONTRACTS_PASS=%s' % yes_no(
              decision_result[
                  'required_runtime_contracts_pass']))
    print('TYPE_SPECIFIC_MEMBER_PREFLIGHT_AUTHORIZED=%s' % yes_no(
        decision_result[
            'type_specific_probe_authorized']))
    print('MATERIAL_BEHAVIOR_KEYWORD_INVENTORY_'
          'COMPLETE_ACROSS_ALL_MODELS=%s' % yes_no(
              decision_result[
                  'behavior_inventory_complete_across_all_models']))
    print('READ_ONLY_INVARIANTS_FINAL=%s' % (
        'PASS' if read_only_pass else 'FAIL'))
    print('MODULE_5_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')
    print('MODULE_5_MATERIAL_SECTION_TYPE_'
          'INVENTORY_PREFLIGHT_END')
    print('SCRIPT_END=NORMAL')


def print_failure_context():
    print('MODULE_5_MATERIAL_SECTION_TYPE_'
          'INVENTORY_PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL_NAME))
    print('FAILED_MATERIAL_NAME=%s' % (
        CURRENT_MATERIAL_NAME))
    print('FAILED_SECTION_NAME=%s' % (
        CURRENT_SECTION_NAME))
    print('FAILED_PART_NAME=%s' % (
        CURRENT_PART_NAME))
    print('FAILED_KEYWORD_BLOCK_INDEX=%d' % (
        CURRENT_KEYWORD_BLOCK_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = capture_snapshot()

    try:
        validate_exact_targets()

        model_results = {}

        for model_label, model_name in MODEL_TARGETS:
            materials_result = (
                inventory_material_repository(
                    model_label,
                    model_name))

            sections_result = (
                inventory_section_repository(
                    model_label,
                    model_name))

            keywords_result = (
                inventory_keyword_material_candidates(
                    model_label,
                    model_name,
                    materials_result['names']))

            model_results[model_label] = {
                'materials': materials_result,
                'sections': sections_result,
                'keywords': keywords_result,
            }

        comparison_result = (
            compare_model_inventories(
                model_results))

        decision_result = (
            evaluate_inventory_contracts(
                model_results,
                comparison_result))

        after_snapshot = capture_snapshot()
        read_only_pass = compare_snapshots(
            before_snapshot,
            after_snapshot)

        if not read_only_pass:
            print('MODULE_5_INVENTORY_PREFLIGHT_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')
            return

        if not decision_result[
                'required_runtime_contracts_pass']:

            raise AuditContractError(
                'MODULE_5_INVENTORY_REQUIRED_'
                'RUNTIME_CONTRACT_FAILED')

        if not decision_result[
                'type_specific_probe_authorized']:

            raise AuditContractError(
                'TYPE_SPECIFIC_MEMBER_PREFLIGHT_'
                'NOT_AUTHORIZED')

        print_success_footer(
            decision_result,
            read_only_pass)

    except Exception:
        print_failure_context()

        after_failure_snapshot = (
            capture_snapshot())

        read_only_pass = compare_snapshots(
            before_snapshot,
            after_failure_snapshot)

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
            'PASS' if read_only_pass else 'FAIL'))
        print('MODULE_5_INVENTORY_PREFLIGHT_'
              'FINAL_STATUS=FAILED')
        print('TYPE_SPECIFIC_MEMBER_PREFLIGHT_AUTHORIZED=NO')
        print('MODULE_5_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if read_only_pass:
            print('SCRIPT_END='
                  'NORMAL_AFTER_READ_FAILURE')
        else:
            print('SCRIPT_END='
                  'ABORTED_SAFETY_VIOLATION')


main()
