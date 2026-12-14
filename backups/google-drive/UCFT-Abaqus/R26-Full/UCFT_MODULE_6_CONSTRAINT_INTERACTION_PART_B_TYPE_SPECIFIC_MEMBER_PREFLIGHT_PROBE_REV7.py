# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = (
    'UCFT_MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
    'TYPE_SPECIFIC_MEMBER_PREFLIGHT_PROBE_REV7.py')
SCRIPT_REVISION = 7

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')

CANONICAL_T360_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\Job_UCFT_T360_GS_EXPLICIT.inp')
CANONICAL_T360_INPUT_SHA256 = (
    '3468bc298654d681b94485ed0e9367e95a72825d98aaa3c3292cbdc8d78ce7d4')

MODEL_TARGETS = (
    (
        'T120_NATIVE',
        'Buckle-Test-T120-0707',
        {
            'Coupling': 2,
            'EmbeddedRegion': 1,
            'ShellSolidCoupling': 2,
            'Tie': 36,
        },
        {
            'SurfaceToSurfaceStd': 20,
        },
        {
            'ContactProperty': 2,
        },
        'KEYWORDBLOCK',
        703,
    ),
    (
        'T360_NATIVE',
        'Buckle-Test-T120-360-0707',
        {
            'Coupling': 2,
            'EmbeddedRegion': 1,
            'ShellSolidCoupling': 2,
            'Tie': 40,
        },
        {
            'SurfaceToSurfaceStd': 16,
        },
        {
            'ContactProperty': 2,
        },
        'KEYWORDBLOCK',
        703,
    ),
    (
        'T120_ANALYSIS',
        'UCFT_T120_GS_EXPLICIT',
        {
            'Coupling': 2,
            'EmbeddedRegion': 1,
            'Tie': 40,
        },
        {
            'SurfaceToSurfaceExp': 16,
        },
        {
            'ContactProperty': 2,
        },
        'KEYWORDBLOCK',
        762,
    ),
    (
        'T360_ANALYSIS',
        'UCFT_T360_GS_EXPLICIT',
        {
            'Coupling': 2,
            'EmbeddedRegion': 1,
            'Tie': 40,
        },
        {
            'SurfaceToSurfaceExp': 16,
        },
        {
            'ContactProperty': 2,
        },
        'CANONICAL_EXTERNAL_INPUT',
        0,
    ),
)

SOURCE_RELATION_KEYWORDS = (
    'CONTACT PAIR',
    'COUPLING',
    'EMBEDDED ELEMENT',
    'FRICTION',
    'KINEMATIC',
    'SHELL TO SOLID COUPLING',
    'SURFACE BEHAVIOR',
    'SURFACE INTERACTION',
    'TIE',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_MEMBER = 'NONE'
CURRENT_OBJECT_TYPE = 'NONE'
CURRENT_MODEL = 'NONE'
CURRENT_REPOSITORY = 'NONE'
CURRENT_OBJECT_KEY = 'NONE'
CURRENT_SOURCE_ROUTE = 'NONE'
CURRENT_SOURCE_INDEX = -1


class AuditContractError(Exception):
    pass


try:
    TEXT_TYPE = unicode
    BINARY_TYPE = str
except NameError:
    TEXT_TYPE = str
    BINARY_TYPE = bytes


def set_context(
        stage,
        member,
        object_type,
        model_name,
        repository_name,
        object_key,
        source_route,
        source_index):

    global CURRENT_STAGE
    global CURRENT_MEMBER
    global CURRENT_OBJECT_TYPE
    global CURRENT_MODEL
    global CURRENT_REPOSITORY
    global CURRENT_OBJECT_KEY
    global CURRENT_SOURCE_ROUTE
    global CURRENT_SOURCE_INDEX

    CURRENT_STAGE = stage
    CURRENT_MEMBER = member
    CURRENT_OBJECT_TYPE = object_type
    CURRENT_MODEL = model_name
    CURRENT_REPOSITORY = repository_name
    CURRENT_OBJECT_KEY = object_key
    CURRENT_SOURCE_ROUTE = source_route
    CURRENT_SOURCE_INDEX = source_index


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def type_name(value):
    return type(value).__name__


def type_qualified_name(value):
    return '%s.%s' % (
        type(value).__module__,
        type(value).__name__,
    )


def value_bytes(value):
    if isinstance(value, BINARY_TYPE):
        return value

    if isinstance(value, TEXT_TYPE):
        return value.encode('utf-8')

    return TEXT_TYPE(value).encode(
        'utf-8')


def ascii_safe(value):
    if isinstance(value, TEXT_TYPE):
        return value.encode(
            'ascii',
            'backslashreplace')

    if isinstance(value, BINARY_TYPE):
        try:
            text = value.decode('utf-8')
        except UnicodeDecodeError:
            text = value.decode('latin-1')

        return text.encode(
            'ascii',
            'backslashreplace')

    return TEXT_TYPE(value).encode(
        'ascii',
        'backslashreplace')


def sha256_bytes(data):
    return hashlib.sha256(
        data).hexdigest()


def normalize_path(value):
    return os.path.normcase(
        os.path.normpath(
            str(value)))


def sorted_keys(repository):
    keys = list(repository.keys())
    keys.sort(
        key=str)
    return tuple(keys)


def type_count_map(repository):
    counts = {}
    keys = sorted_keys(repository)
    index = 0

    while index < len(keys):
        runtime_type = type_name(
            repository[keys[index]])
        counts[runtime_type] = (
            counts.get(
                runtime_type,
                0) + 1)
        index += 1

    return counts


def count_text(counts):
    if not counts:
        return 'NONE'

    names = list(counts.keys())
    names.sort()
    values = []
    index = 0

    while index < len(names):
        name = names[index]
        values.append(
            '%s=%d' % (
                name,
                counts[name],
            ))
        index += 1

    return ';'.join(values)


def repository_signature(repository):
    keys = sorted_keys(repository)
    records = []
    index = 0

    while index < len(keys):
        key = keys[index]
        records.append(
            (
                str(key),
                type_qualified_name(
                    repository[key]),
            ))
        index += 1

    return tuple(records)


def keyword_block_signature(keyword_block):
    blocks = keyword_block.sieBlocks
    hashes = []
    index = 0

    while index < len(blocks):
        hashes.append(
            sha256_bytes(
                value_bytes(
                    blocks[index])))
        index += 1

    return (
        str(keyword_block.edited),
        str(keyword_block.lastSynchCount),
        len(blocks),
        tuple(hashes),
    )


def file_signature(file_path):
    stream = open(
        file_path,
        'rb')

    try:
        data = stream.read()
    finally:
        stream.close()

    return (
        os.path.getsize(file_path),
        os.path.getmtime(file_path),
        sha256_bytes(data),
    )


def capture_snapshot():
    model_names = list(
        mdb.models.keys())
    model_names.sort()

    job_names = list(
        mdb.jobs.keys())
    job_names.sort()

    model_records = []
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        model = mdb.models[
            model_name]
        assembly = model.rootAssembly

        model_records.append(
            (
                model_label,
                model_name,
                repository_signature(
                    model.constraints),
                repository_signature(
                    model.interactions),
                repository_signature(
                    model.interactionProperties),
                repository_signature(
                    assembly.allSets),
                repository_signature(
                    assembly.allSurfaces),
                repository_signature(
                    assembly.allInternalSets),
                repository_signature(
                    assembly.allInternalSurfaces),
                keyword_block_signature(
                    model.keywordBlock),
            ))

        target_index += 1

    return {
        'model_names':
            tuple(model_names),
        'job_names':
            tuple(job_names),
        'job_repository':
            repository_signature(
                mdb.jobs),
        'mdb_path':
            str(mdb.pathName),
        'working_directory':
            str(os.getcwd()),
        'model_records':
            tuple(model_records),
        'canonical_input':
            file_signature(
                CANONICAL_T360_INPUT_PATH),
    }


def compare_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
        (
            'MODEL_NAMES_UNCHANGED',
            before_snapshot[
                'model_names'] ==
            after_snapshot[
                'model_names'],
        ),
        (
            'JOB_NAMES_UNCHANGED',
            before_snapshot[
                'job_names'] ==
            after_snapshot[
                'job_names'],
        ),
        (
            'JOB_REPOSITORY_UNCHANGED',
            before_snapshot[
                'job_repository'] ==
            after_snapshot[
                'job_repository'],
        ),
        (
            'MDB_PATH_NAME_UNCHANGED',
            before_snapshot[
                'mdb_path'] ==
            after_snapshot[
                'mdb_path'],
        ),
        (
            'WORKING_DIRECTORY_UNCHANGED',
            before_snapshot[
                'working_directory'] ==
            after_snapshot[
                'working_directory'],
        ),
        (
            'AUDITED_MODEL_AND_ASSEMBLY_'
            'REPOSITORIES_UNCHANGED',
            before_snapshot[
                'model_records'] ==
            after_snapshot[
                'model_records'],
        ),
        (
            'CANONICAL_T360_INPUT_FILE_UNCHANGED',
            before_snapshot[
                'canonical_input'] ==
            after_snapshot[
                'canonical_input'],
        ),
    )

    all_pass = True
    index = 0

    while index < len(checks):
        name = checks[index][0]
        value = checks[index][1]

        print('%s=%s' % (
            name,
            yes_no(value),
        ))

        if not value:
            all_pass = False

        index += 1

    print('READ_ONLY_INVARIANTS=%s' % (
        'PASS' if all_pass else
        'FAIL'))

    return all_pass


def validate_exact_targets():
    set_context(
        'VALIDATE_EXACT_TARGETS',
        'NONE',
        'Mdb',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('EXACT_TARGET_VALIDATION_BEGIN')

    path_match = (
        normalize_path(
            EXPECTED_CAE_PATH) ==
        normalize_path(
            mdb.pathName))
    canonical_file_present = (
        os.path.isfile(
            CANONICAL_T360_INPUT_PATH))

    print('EXACT_CAE_PATH_MATCH=%s' % yes_no(
        path_match))
    print('CANONICAL_T360_INPUT_FILE_PRESENT=%s' % yes_no(
        canonical_file_present))

    if not path_match:
        raise AuditContractError(
            'EXACT_CAE_PATH_MISMATCH')

    if not canonical_file_present:
        raise AuditContractError(
            'CANONICAL_T360_INPUT_FILE_MISSING')

    model_names = set(
        mdb.models.keys())
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        present = (
            model_name in model_names)

        print('MODEL_TARGET=%s|%s|PRESENT=%s' % (
            model_label,
            model_name,
            yes_no(present),
        ))

        if not present:
            raise AuditContractError(
                'REQUIRED_MODEL_MISSING')

        target_index += 1

    canonical_hash = (
        file_signature(
            CANONICAL_T360_INPUT_PATH)[2])
    canonical_hash_match = (
        canonical_hash ==
        CANONICAL_T360_INPUT_SHA256)

    print('CANONICAL_T360_INPUT_SHA256=%s' % (
        canonical_hash))
    print('CANONICAL_T360_INPUT_SHA256_MATCH=%s' % yes_no(
        canonical_hash_match))

    if not canonical_hash_match:
        raise AuditContractError(
            'CANONICAL_T360_INPUT_HASH_MISMATCH')

    print('EXACT_TARGET_VALIDATION=PASS')
    print('EXACT_TARGET_VALIDATION_END')


def validate_inventory_lock():
    set_context(
        'VALIDATE_INVENTORY_LOCK',
        'NONE',
        'Repository',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('PART_B_INVENTORY_LOCK_BEGIN')

    all_match = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        expected_constraints = target[2]
        expected_interactions = target[3]
        expected_properties = target[4]
        expected_route = target[5]
        expected_blocks = target[6]
        model = mdb.models[
            model_name]

        actual_constraints = (
            type_count_map(
                model.constraints))
        actual_interactions = (
            type_count_map(
                model.interactions))
        actual_properties = (
            type_count_map(
                model.interactionProperties))
        block_count = len(
            model.keywordBlock.sieBlocks)

        constraints_match = (
            actual_constraints ==
            expected_constraints)
        interactions_match = (
            actual_interactions ==
            expected_interactions)
        properties_match = (
            actual_properties ==
            expected_properties)
        block_match = (
            block_count ==
            expected_blocks)

        print('MODEL_PART_B_INVENTORY_BEGIN')
        print('MODEL_LABEL=%s' % (
            model_label))
        print('MODEL_NAME=%s' % (
            model_name))
        print('EXPECTED_CONSTRAINT_TYPES=%s' % (
            count_text(
                expected_constraints)))
        print('ACTUAL_CONSTRAINT_TYPES=%s' % (
            count_text(
                actual_constraints)))
        print('CONSTRAINT_TYPES_MATCH=%s' % yes_no(
            constraints_match))
        print('EXPECTED_INTERACTION_TYPES=%s' % (
            count_text(
                expected_interactions)))
        print('ACTUAL_INTERACTION_TYPES=%s' % (
            count_text(
                actual_interactions)))
        print('INTERACTION_TYPES_MATCH=%s' % yes_no(
            interactions_match))
        print('EXPECTED_INTERACTION_PROPERTY_TYPES=%s' % (
            count_text(
                expected_properties)))
        print('ACTUAL_INTERACTION_PROPERTY_TYPES=%s' % (
            count_text(
                actual_properties)))
        print('INTERACTION_PROPERTY_TYPES_MATCH=%s' % yes_no(
            properties_match))
        print('EXPECTED_SOURCE_ROUTE=%s' % (
            expected_route))
        print('EXPECTED_SIEBLOCK_COUNT=%d' % (
            expected_blocks))
        print('ACTUAL_SIEBLOCK_COUNT=%d' % (
            block_count))
        print('SOURCE_ROUTE_BLOCK_COUNT_MATCH=%s' % yes_no(
            block_match))
        print('MODEL_PART_B_INVENTORY_END')

        if not (
            constraints_match and
            interactions_match and
            properties_match and
            block_match
        ):
            all_match = False

        target_index += 1

    print('PART_B_INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        all_match))
    print('PART_B_INVENTORY_LOCK_END')

    return all_match


def region_tuple_signature(region_value):
    runtime_type = type_name(
        region_value)
    is_tuple = (
        runtime_type == 'tuple')
    tuple_length = (
        len(region_value)
        if is_tuple else
        -1)
    first_item = (
        region_value[0]
        if (
            is_tuple and
            tuple_length > 0
        ) else
        'NONE')

    return (
        runtime_type,
        is_tuple,
        tuple_length,
        ascii_safe(first_item),
        ascii_safe(region_value),
    )


def print_region_record(
        role_name,
        region_value):

    signature = (
        region_tuple_signature(
            region_value))

    print('REGION_ROLE=%s' % (
        role_name))
    print('REGION_RUNTIME_TYPE=%s' % (
        signature[0]))
    print('REGION_IS_TUPLE=%s' % yes_no(
        signature[1]))
    print('REGION_TUPLE_LENGTH=%d' % (
        signature[2]))
    print('REGION_FIRST_ITEM=%s' % (
        signature[3]))
    print('REGION_REPR=%s' % (
        signature[4]))

    return (
        signature[1] and
        signature[2] == 5)


def read_common_constraint_members(
        object_key,
        object_value,
        model_name):

    runtime_type = type_name(
        object_value)

    set_context(
        'READ_COMMON_CONSTRAINT_MEMBERS',
        'name;suppressed',
        runtime_type,
        model_name,
        'constraints',
        object_key,
        'MODEL_REPOSITORY',
        -1)

    name = object_value.name
    suppressed = object_value.suppressed

    print('OBJECT_NAME=%s' % (
        ascii_safe(name)))
    print('OBJECT_SUPPRESSED=%s' % (
        str(suppressed)))

    return (
        str(name),
        str(suppressed),
    )


def audit_tie(
        object_key,
        object_value,
        model_name):

    set_context(
        'READ_TIE_TYPE_SPECIFIC_MEMBERS',
        'master;slave;adjust;positionToleranceMethod;'
        'positionTolerance;tieRotations;constraintRatioMethod;'
        'constraintRatio;constraintEnforcement;thickness',
        'Tie',
        model_name,
        'constraints',
        object_key,
        'MODEL_REPOSITORY',
        -1)

    master = object_value.master
    slave = object_value.slave
    values = (
        str(object_value.adjust),
        str(object_value.positionToleranceMethod),
        str(object_value.positionTolerance),
        str(object_value.tieRotations),
        str(object_value.constraintRatioMethod),
        str(object_value.constraintRatio),
        str(object_value.constraintEnforcement),
        str(object_value.thickness),
    )

    master_valid = print_region_record(
        'MASTER',
        master)
    slave_valid = print_region_record(
        'SLAVE',
        slave)

    print('ADJUST=%s' % values[0])
    print('POSITION_TOLERANCE_METHOD=%s' % values[1])
    print('POSITION_TOLERANCE=%s' % values[2])
    print('TIE_ROTATIONS=%s' % values[3])
    print('CONSTRAINT_RATIO_METHOD=%s' % values[4])
    print('CONSTRAINT_RATIO=%s' % values[5])
    print('CONSTRAINT_ENFORCEMENT=%s' % values[6])
    print('THICKNESS=%s' % values[7])

    return (
        master_valid and
        slave_valid,
        (
            region_tuple_signature(
                master),
            region_tuple_signature(
                slave),
            values,
        ),
    )


def audit_coupling(
        object_key,
        object_value,
        model_name):

    set_context(
        'READ_COUPLING_TYPE_SPECIFIC_MEMBERS',
        'surface;controlPoint;influenceRadius;couplingType;'
        'adjust;localCsys;u1;u2;u3;ur1;ur2;ur3;'
        'weightingMethod',
        'Coupling',
        model_name,
        'constraints',
        object_key,
        'MODEL_REPOSITORY',
        -1)

    surface = object_value.surface
    control_point = object_value.controlPoint
    values = (
        str(object_value.influenceRadius),
        str(object_value.couplingType),
        str(object_value.adjust),
        ascii_safe(
            object_value.localCsys),
        str(object_value.u1),
        str(object_value.u2),
        str(object_value.u3),
        str(object_value.ur1),
        str(object_value.ur2),
        str(object_value.ur3),
        str(object_value.weightingMethod),
    )

    surface_valid = print_region_record(
        'SURFACE',
        surface)
    control_valid = print_region_record(
        'CONTROL_POINT',
        control_point)

    labels = (
        'INFLUENCE_RADIUS',
        'COUPLING_TYPE',
        'ADJUST',
        'LOCAL_CSYS',
        'U1',
        'U2',
        'U3',
        'UR1',
        'UR2',
        'UR3',
        'WEIGHTING_METHOD',
    )
    index = 0

    while index < len(labels):
        print('%s=%s' % (
            labels[index],
            values[index],
        ))
        index += 1

    return (
        surface_valid and
        control_valid,
        (
            region_tuple_signature(
                surface),
            region_tuple_signature(
                control_point),
            values,
        ),
    )


def audit_embedded_region(
        object_key,
        object_value,
        model_name):

    set_context(
        'READ_EMBEDDED_REGION_TYPE_SPECIFIC_MEMBERS',
        'embeddedRegion;hostRegion;weightFactorTolerance;'
        'toleranceMethod;absoluteTolerance;fractionalTolerance',
        'EmbeddedRegion',
        model_name,
        'constraints',
        object_key,
        'MODEL_REPOSITORY',
        -1)

    embedded_region = (
        object_value.embeddedRegion)
    host_region = (
        object_value.hostRegion)
    values = (
        str(
            object_value.weightFactorTolerance),
        str(
            object_value.toleranceMethod),
        str(
            object_value.absoluteTolerance),
        str(
            object_value.fractionalTolerance),
    )

    embedded_valid = print_region_record(
        'EMBEDDED_REGION',
        embedded_region)
    host_valid = print_region_record(
        'HOST_REGION',
        host_region)

    print('WEIGHT_FACTOR_TOLERANCE=%s' % (
        values[0]))
    print('TOLERANCE_METHOD=%s' % (
        values[1]))
    print('ABSOLUTE_TOLERANCE=%s' % (
        values[2]))
    print('FRACTIONAL_TOLERANCE=%s' % (
        values[3]))

    return (
        embedded_valid and
        host_valid,
        (
            region_tuple_signature(
                embedded_region),
            region_tuple_signature(
                host_region),
            values,
        ),
    )


def audit_shell_solid_coupling(
        object_key,
        object_value,
        model_name):

    set_context(
        'READ_SHELL_SOLID_COUPLING_TYPE_SPECIFIC_MEMBERS',
        'shellEdge;solidFace;positionToleranceMethod;'
        'positionTolerance;influenceDistanceMethod;'
        'influenceDistance',
        'ShellSolidCoupling',
        model_name,
        'constraints',
        object_key,
        'MODEL_REPOSITORY',
        -1)

    shell_edge = (
        object_value.shellEdge)
    solid_face = (
        object_value.solidFace)
    values = (
        str(
            object_value.positionToleranceMethod),
        str(
            object_value.positionTolerance),
        str(
            object_value.influenceDistanceMethod),
        str(
            object_value.influenceDistance),
    )

    shell_valid = print_region_record(
        'SHELL_EDGE',
        shell_edge)
    solid_valid = print_region_record(
        'SOLID_FACE',
        solid_face)

    print('POSITION_TOLERANCE_METHOD=%s' % (
        values[0]))
    print('POSITION_TOLERANCE=%s' % (
        values[1]))
    print('INFLUENCE_DISTANCE_METHOD=%s' % (
        values[2]))
    print('INFLUENCE_DISTANCE=%s' % (
        values[3]))

    return (
        shell_valid and
        solid_valid,
        (
            region_tuple_signature(
                shell_edge),
            region_tuple_signature(
                solid_face),
            values,
        ),
    )


def audit_constraints():
    set_context(
        'AUDIT_CONSTRAINTS',
        'NONE',
        'Constraint',
        'NONE',
        'constraints',
        'NONE',
        'MODEL_REPOSITORY',
        -1)

    print('CONSTRAINT_TYPE_SPECIFIC_MEMBER_AUDIT_BEGIN')

    all_types_supported = True
    all_regions_valid = True
    all_names_match = True
    signatures = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        repository = (
            mdb.models[
                model_name].
            constraints)
        keys = sorted_keys(
            repository)
        model_signatures = []
        object_index = 0

        print('MODEL_CONSTRAINT_AUDIT_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('CONSTRAINT_COUNT=%d' % len(keys))

        while object_index < len(keys):
            object_key = keys[
                object_index]
            object_value = repository[
                object_key]
            runtime_type = type_name(
                object_value)

            print('CONSTRAINT_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('OBJECT_KEY=%s' % (
                ascii_safe(
                    object_key)))
            print('RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    object_value)))

            common_signature = (
                read_common_constraint_members(
                    str(object_key),
                    object_value,
                    model_name))
            name_match = (
                common_signature[0] ==
                str(object_key))
            print('OBJECT_NAME_MATCHES_KEY=%s' % yes_no(
                name_match))

            if not name_match:
                all_names_match = False

            if runtime_type == 'Tie':
                region_valid, type_signature = (
                    audit_tie(
                        str(object_key),
                        object_value,
                        model_name))
            elif runtime_type == 'Coupling':
                region_valid, type_signature = (
                    audit_coupling(
                        str(object_key),
                        object_value,
                        model_name))
            elif runtime_type == 'EmbeddedRegion':
                region_valid, type_signature = (
                    audit_embedded_region(
                        str(object_key),
                        object_value,
                        model_name))
            elif runtime_type == 'ShellSolidCoupling':
                region_valid, type_signature = (
                    audit_shell_solid_coupling(
                        str(object_key),
                        object_value,
                        model_name))
            else:
                all_types_supported = False
                raise AuditContractError(
                    'UNSUPPORTED_CONSTRAINT_RUNTIME_TYPE')

            print('REGION_TUPLE_CONTRACT=%s' % yes_no(
                region_valid))
            print('CONSTRAINT_RECORD_END')

            if not region_valid:
                all_regions_valid = False

            model_signatures.append(
                (
                    str(object_key),
                    runtime_type,
                    common_signature,
                    type_signature,
                ))
            object_index += 1

        signatures[model_label] = tuple(
            model_signatures)

        print('MODEL_CONSTRAINT_AUDIT_END')
        target_index += 1

    required_contract = (
        all_types_supported and
        all_regions_valid and
        all_names_match)

    print('ALL_CONSTRAINT_RUNTIME_TYPES_SUPPORTED=%s' % yes_no(
        all_types_supported))
    print('ALL_CONSTRAINT_REGION_TUPLES_VALID=%s' % yes_no(
        all_regions_valid))
    print('ALL_CONSTRAINT_NAMES_MATCH_KEYS=%s' % yes_no(
        all_names_match))
    print('CONSTRAINT_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('CONSTRAINT_TYPE_SPECIFIC_MEMBER_AUDIT_END')

    return {
        'signatures':
            signatures,
        'required_contract':
            required_contract,
    }


def read_common_interaction_members(
        object_key,
        object_value,
        model_name):

    runtime_type = type_name(
        object_value)

    set_context(
        'READ_COMMON_INTERACTION_MEMBERS',
        'name;master;slave;sliding;suppressed',
        runtime_type,
        model_name,
        'interactions',
        object_key,
        'MODEL_REPOSITORY',
        -1)

    name = object_value.name
    master = object_value.master
    slave = object_value.slave
    sliding = object_value.sliding
    suppressed = (
        object_value.suppressed)

    master_valid = print_region_record(
        'MASTER',
        master)
    slave_valid = print_region_record(
        'SLAVE',
        slave)

    print('OBJECT_NAME=%s' % (
        ascii_safe(name)))
    print('CREATE_STEP_NAME_DIRECT_MEMBER_AVAILABLE=NO')
    print('CREATE_STEP_NAME_ACCESS_ATTEMPTED=NO')
    print('CREATE_STEP_NAME_SOURCE_ROUTE='
          'DEFERRED_TO_KEYWORDBLOCK_OR_CANONICAL_INPUT')
    print('SLIDING=%s' % (
        str(sliding)))
    print('INTERACTION_PROPERTY_DIRECT_MEMBER_AVAILABLE=NO')
    print('INTERACTION_PROPERTY_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_PROPERTY_SOURCE_ROUTE='
          'CONTACT_PAIR_KEYWORD_INTERACTION_PARAMETER')
    print('SUPPRESSED=%s' % (
        str(suppressed)))

    return (
        master_valid and
        slave_valid,
        (
            str(name),
            region_tuple_signature(
                master),
            region_tuple_signature(
                slave),
            str(sliding),
            str(suppressed),
        ),
    )


def audit_std_interaction(
        object_value):

    values = (
        str(
            object_value.enforcement),
        str(
            object_value.thickness),
        str(
            object_value.tied),
        str(
            object_value.adjustMethod),
        str(
            object_value.adjustTolerance),
        str(
            object_value.initialClearance),
    )
    labels = (
        'ENFORCEMENT',
        'THICKNESS',
        'TIED',
        'ADJUST_METHOD',
        'ADJUST_TOLERANCE',
        'INITIAL_CLEARANCE',
    )

    print('CONTACT_CONTROLS_DIRECT_MEMBER_AVAILABLE=NO')
    print('CONTACT_CONTROLS_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('CONTACT_CONTROLS_SOURCE_ROUTE='
          'DEFERRED_TO_KEYWORDBLOCK_OR_CANONICAL_INPUT')

    index = 0

    while index < len(labels):
        print('%s=%s' % (
            labels[index],
            values[index],
        ))
        index += 1

    return values


def audit_exp_interaction(
        object_value):

    values = (
        str(
            object_value.mechanicalConstraint),
        str(
            object_value.weightingFactorType),
        str(
            object_value.weightingFactor),
        str(
            object_value.initialClearance),
    )
    labels = (
        'MECHANICAL_CONSTRAINT',
        'WEIGHTING_FACTOR_TYPE',
        'WEIGHTING_FACTOR',
        'INITIAL_CLEARANCE',
    )

    print('CONTACT_CONTROLS_DIRECT_MEMBER_AVAILABLE=NO')
    print('CONTACT_CONTROLS_DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('CONTACT_CONTROLS_SOURCE_ROUTE='
          'DEFERRED_TO_KEYWORDBLOCK_OR_CANONICAL_INPUT')

    index = 0

    while index < len(labels):
        print('%s=%s' % (
            labels[index],
            values[index],
        ))
        index += 1

    return values


def audit_interactions():
    set_context(
        'AUDIT_INTERACTIONS',
        'NONE',
        'Interaction',
        'NONE',
        'interactions',
        'NONE',
        'MODEL_REPOSITORY',
        -1)

    print('INTERACTION_TYPE_SPECIFIC_MEMBER_AUDIT_BEGIN')

    all_types_supported = True
    all_regions_valid = True
    all_names_match = True
    signatures = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        model = mdb.models[
            model_name]
        repository = (
            model.interactions)
        keys = sorted_keys(
            repository)
        model_signatures = []
        object_index = 0

        print('MODEL_INTERACTION_AUDIT_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('INTERACTION_COUNT=%d' % len(keys))

        while object_index < len(keys):
            object_key = keys[
                object_index]
            object_value = repository[
                object_key]
            runtime_type = type_name(
                object_value)

            print('INTERACTION_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('OBJECT_KEY=%s' % (
                ascii_safe(
                    object_key)))
            print('RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    object_value)))

            region_valid, common_signature = (
                read_common_interaction_members(
                    str(object_key),
                    object_value,
                    model_name))
            name_match = (
                common_signature[0] ==
                str(object_key))
            print('OBJECT_NAME_MATCHES_KEY=%s' % yes_no(
                name_match))
            print('INTERACTION_PROPERTY_LINK_DIRECT_MEMBER_CONTRACT='
                  'DEFERRED_TO_SOURCE_RELATION_AUDIT')

            if runtime_type == 'SurfaceToSurfaceStd':
                set_context(
                    'READ_SURFACE_TO_SURFACE_STD_MEMBERS',
                    'enforcement;thickness;tied;'
                    'adjustMethod;adjustTolerance;initialClearance',
                    runtime_type,
                    model_name,
                    'interactions',
                    str(object_key),
                    'MODEL_REPOSITORY',
                    -1)
                type_signature = (
                    audit_std_interaction(
                        object_value))
            elif runtime_type == 'SurfaceToSurfaceExp':
                set_context(
                    'READ_SURFACE_TO_SURFACE_EXP_MEMBERS',
                    'mechanicalConstraint;weightingFactorType;'
                    'weightingFactor;initialClearance',
                    runtime_type,
                    model_name,
                    'interactions',
                    str(object_key),
                    'MODEL_REPOSITORY',
                    -1)
                type_signature = (
                    audit_exp_interaction(
                        object_value))
            else:
                all_types_supported = False
                raise AuditContractError(
                    'UNSUPPORTED_INTERACTION_RUNTIME_TYPE')

            print('REGION_TUPLE_CONTRACT=%s' % yes_no(
                region_valid))
            print('INTERACTION_RECORD_END')

            if not region_valid:
                all_regions_valid = False

            if not name_match:
                all_names_match = False

            model_signatures.append(
                (
                    str(object_key),
                    runtime_type,
                    common_signature,
                    type_signature,
                ))
            object_index += 1

        signatures[model_label] = tuple(
            model_signatures)

        print('MODEL_INTERACTION_AUDIT_END')
        target_index += 1

    required_contract = (
        all_types_supported and
        all_regions_valid and
        all_names_match)

    print('ALL_INTERACTION_RUNTIME_TYPES_SUPPORTED=%s' % yes_no(
        all_types_supported))
    print('ALL_INTERACTION_REGION_TUPLES_VALID=%s' % yes_no(
        all_regions_valid))
    print('ALL_INTERACTION_NAMES_MATCH_KEYS=%s' % yes_no(
        all_names_match))
    print('ALL_INTERACTION_PROPERTY_LINKS_RESOLVE='
          'DEFERRED_TO_SOURCE_RELATION_AUDIT')
    print('INTERACTION_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('INTERACTION_TYPE_SPECIFIC_MEMBER_AUDIT_END')

    return {
        'signatures':
            signatures,
        'required_contract':
            required_contract,
    }


def audit_contact_properties():
    set_context(
        'AUDIT_CONTACT_PROPERTIES',
        'normalBehavior;'
        'tangentialBehavior->SOURCE_RELATION_AUDIT',
        'ContactProperty',
        'NONE',
        'interactionProperties',
        'NONE',
        'MODEL_REPOSITORY',
        -1)

    print('CONTACT_PROPERTY_SUBOPTION_AUDIT_BEGIN')

    all_property_types_supported = True
    all_normal_suboption_types_supported = True
    signatures = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        model_label = (
            MODEL_TARGETS[
                target_index][0])
        model_name = (
            MODEL_TARGETS[
                target_index][1])
        repository = (
            mdb.models[
                model_name].
            interactionProperties)
        keys = sorted_keys(
            repository)
        model_signatures = []
        object_index = 0

        print('MODEL_CONTACT_PROPERTY_AUDIT_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)

        while object_index < len(keys):
            object_key = keys[
                object_index]
            property_object = repository[
                object_key]
            runtime_type = type_name(
                property_object)

            if runtime_type != (
                    'ContactProperty'):

                all_property_types_supported = False
                raise AuditContractError(
                    'UNSUPPORTED_INTERACTION_PROPERTY_TYPE')

            set_context(
                'READ_CONTACT_PROPERTY_NORMAL_SUBOPTION',
                'normalBehavior',
                runtime_type,
                model_name,
                'interactionProperties',
                str(object_key),
                'MODEL_REPOSITORY',
                -1)

            normal_behavior = (
                property_object.normalBehavior)
            normal_type = type_name(
                normal_behavior)

            if normal_type != (
                    'NormalBehavior'):

                all_normal_suboption_types_supported = False
                raise AuditContractError(
                    'UNEXPECTED_NORMAL_BEHAVIOR_TYPE')

            set_context(
                'READ_NORMAL_BEHAVIOR_MEMBERS',
                'pressureOverclosure;allowSeparation;'
                'constraintEnforcementMethod;contactStiffness;'
                'maxStiffness;table',
                normal_type,
                model_name,
                'interactionProperties',
                str(object_key),
                'MODEL_REPOSITORY',
                -1)

            normal_signature = (
                str(
                    normal_behavior.pressureOverclosure),
                str(
                    normal_behavior.allowSeparation),
                str(
                    normal_behavior.constraintEnforcementMethod),
                str(
                    normal_behavior.contactStiffness),
                str(
                    normal_behavior.maxStiffness),
                ascii_safe(
                    normal_behavior.table),
            )

            tangential_signature = (
                'DEFERRED_TO_SOURCE_RELATION_AUDIT',
            )

            print('CONTACT_PROPERTY_RECORD_BEGIN')
            print('MODEL_LABEL=%s' % model_label)
            print('MODEL_NAME=%s' % model_name)
            print('PROPERTY_KEY=%s' % (
                ascii_safe(
                    object_key)))
            print('PROPERTY_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    property_object)))
            print('NORMAL_BEHAVIOR_RUNTIME_TYPE=%s' % (
                type_qualified_name(
                    normal_behavior)))
            print('PRESSURE_OVERCLOSURE=%s' % (
                normal_signature[0]))
            print('ALLOW_SEPARATION=%s' % (
                normal_signature[1]))
            print('CONSTRAINT_ENFORCEMENT_METHOD=%s' % (
                normal_signature[2]))
            print('CONTACT_STIFFNESS=%s' % (
                normal_signature[3]))
            print('MAX_STIFFNESS=%s' % (
                normal_signature[4]))
            print('NORMAL_TABLE=%s' % (
                normal_signature[5]))
            print('TANGENTIAL_BEHAVIOR_DIRECT_MEMBER_AVAILABLE='
                  'NOT_RELIABLE_FOR_CURRENT_R2019X_OBJECTS')
            print('TANGENTIAL_BEHAVIOR_DIRECT_MEMBER_'
                  'ACCESS_ATTEMPTED=NO')
            print('TANGENTIAL_BEHAVIOR_SOURCE_ROUTE='
                  'DEFERRED_TO_KEYWORDBLOCK_OR_CANONICAL_INPUT')
            print('TANGENTIAL_BEHAVIOR_ABSENCE_IN_SOURCE_'
                  'INFERRED=NO')
            print('FRICTION_FORMULATION='
                  'DEFERRED_TO_SOURCE_RELATION_AUDIT')
            print('FRICTION_DIRECTIONALITY='
                  'DEFERRED_TO_SOURCE_RELATION_AUDIT')
            print('FRICTION_TABLE='
                  'DEFERRED_TO_SOURCE_RELATION_AUDIT')
            print('CONTACT_PROPERTY_RECORD_END')

            model_signatures.append(
                (
                    str(object_key),
                    normal_signature,
                    tangential_signature,
                ))
            object_index += 1

        signatures[model_label] = tuple(
            model_signatures)

        print('MODEL_CONTACT_PROPERTY_AUDIT_END')
        target_index += 1

    required_contract = (
        all_property_types_supported and
        all_normal_suboption_types_supported)

    print('ALL_CONTACT_PROPERTY_RUNTIME_TYPES_SUPPORTED=%s' % yes_no(
        all_property_types_supported))
    print('ALL_CONTACT_NORMAL_SUBOPTION_RUNTIME_TYPES_SUPPORTED=%s' % yes_no(
        all_normal_suboption_types_supported))
    print('CONTACT_PROPERTY_TANGENTIAL_DIRECT_MEMBER_CONTRACT='
          'DEFERRED_TO_SOURCE_RELATION_AUDIT')
    print('CONTACT_PROPERTY_SUBOPTION_PREFLIGHT_ROUTE_CONTRACT=%s' % yes_no(
        required_contract))
    print('CONTACT_PROPERTY_SUBOPTION_MEMBER_CONTRACT=%s' % yes_no(
        required_contract))
    print('CONTACT_PROPERTY_SUBOPTION_AUDIT_END')

    return {
        'signatures':
            signatures,
        'required_contract':
            required_contract,
    }


def keyword_name_from_line(line):
    value = line.strip()

    if not value.startswith('*'):
        return ''

    if value.startswith('**'):
        return ''

    value = value[1:]
    comma_index = value.find(',')

    if comma_index >= 0:
        value = value[
            :comma_index]

    return value.strip().upper()






def read_source_text(
        model_label,
        model_name,
        source_route):

    if source_route == (
            'CANONICAL_EXTERNAL_INPUT'):

        set_context(
            'READ_CANONICAL_T360_SOURCE',
            'binary_content',
            'InputFile',
            model_name,
            'NONE',
            'NONE',
            source_route,
            -1)

        stream = open(
            CANONICAL_T360_INPUT_PATH,
            'rb')

        try:
            data = stream.read()
        finally:
            stream.close()

        try:
            text = data.decode('utf-8')
        except UnicodeDecodeError:
            text = data.decode(
                'latin-1')

        return (
            text,
            'CANONICAL_EXTERNAL_INPUT')
    else:
        blocks = (
            mdb.models[
                model_name].
            keywordBlock.sieBlocks)
        text_blocks = []
        index = 0

        while index < len(blocks):
            block = blocks[index]

            if isinstance(
                    block,
                    TEXT_TYPE):

                text_blocks.append(
                    block)
            elif isinstance(
                    block,
                    BINARY_TYPE):

                try:
                    text_blocks.append(
                        block.decode(
                            'utf-8'))
                except UnicodeDecodeError:
                    text_blocks.append(
                        block.decode(
                            'latin-1'))
            else:
                text_blocks.append(
                    TEXT_TYPE(
                        block))

            index += 1

        return (
            '\n'.join(
                text_blocks),
            'KEYWORDBLOCK')


def contact_pair_interaction_property(
        keyword_line):

    parts = keyword_line.split(',')
    part_index = 1

    while part_index < len(parts):
        option = parts[
            part_index].strip()
        pair = option.split(
            '=',
            1)

        if (
            len(pair) == 2 and
            pair[0].strip().upper() ==
            'INTERACTION'
        ):
            return pair[1].strip()

        part_index += 1

    return 'NONE'


def source_relation_inventory():
    set_context(
        'AUDIT_SOURCE_RELATION_INVENTORY',
        'keyword_text',
        'SourceText',
        'NONE',
        'NONE',
        'NONE',
        'NONE',
        -1)

    print('SOURCE_RELATION_INVENTORY_AUDIT_BEGIN')

    records = {}
    all_contact_pair_property_links_resolve = True
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        model_name = target[1]
        source_route = target[5]
        text, actual_route = (
            read_source_text(
                model_label,
                model_name,
                source_route))
        lines = text.splitlines()
        counts = {}
        relation_records = []
        contact_pair_property_records = []
        property_keys = set(
            mdb.models[
                model_name].
            interactionProperties.keys())
        line_index = 0

        while line_index < len(lines):
            keyword_name = (
                keyword_name_from_line(
                    lines[line_index]))

            if keyword_name:
                counts[keyword_name] = (
                    counts.get(
                        keyword_name,
                        0) + 1)

                if keyword_name in (
                        SOURCE_RELATION_KEYWORDS):

                    comment_start = line_index

                    while (
                        comment_start > 0 and
                        lines[
                            comment_start - 1].
                        lstrip().startswith('**')
                    ):
                        comment_start -= 1

                    first_data_line = 'NONE'
                    next_index = (
                        line_index + 1)

                    while next_index < len(lines):
                        next_value = (
                            lines[
                                next_index].
                            strip())

                        if next_value.startswith('*'):
                            break

                        if (
                            next_value and
                            not next_value.startswith('**')
                        ):
                            first_data_line = (
                                next_value)
                            break

                        next_index += 1

                    relation_records.append(
                        (
                            line_index + 1,
                            keyword_name,
                            ascii_safe(
                                lines[
                                    line_index]),
                            ascii_safe(
                                '\n'.join(
                                    lines[
                                        comment_start:
                                        line_index])),
                            ascii_safe(
                                first_data_line),
                        ))

                    if keyword_name == 'CONTACT PAIR':
                        property_name = (
                            contact_pair_interaction_property(
                                lines[
                                    line_index]))
                        property_resolves = (
                            property_name in
                            property_keys)

                        contact_pair_property_records.append(
                            (
                                line_index + 1,
                                ascii_safe(
                                    property_name),
                                property_resolves,
                            ))

                        if not property_resolves:
                            all_contact_pair_property_links_resolve = False

            line_index += 1

        print('MODEL_SOURCE_RELATION_INVENTORY_BEGIN')
        print('MODEL_LABEL=%s' % model_label)
        print('MODEL_NAME=%s' % model_name)
        print('SOURCE_ROUTE=%s' % (
            actual_route))
        print('TIE_KEYWORD_COUNT=%d' % (
            counts.get(
                'TIE',
                0)))
        print('CONTACT_PAIR_KEYWORD_COUNT=%d' % (
            counts.get(
                'CONTACT PAIR',
                0)))
        print('COUPLING_KEYWORD_COUNT=%d' % (
            counts.get(
                'COUPLING',
                0)))
        print('KINEMATIC_KEYWORD_COUNT=%d' % (
            counts.get(
                'KINEMATIC',
                0)))
        print('EMBEDDED_ELEMENT_KEYWORD_COUNT=%d' % (
            counts.get(
                'EMBEDDED ELEMENT',
                0)))
        print('SHELL_TO_SOLID_COUPLING_KEYWORD_COUNT=%d' % (
            counts.get(
                'SHELL TO SOLID COUPLING',
                0)))
        print('SURFACE_INTERACTION_KEYWORD_COUNT=%d' % (
            counts.get(
                'SURFACE INTERACTION',
                0)))
        print('FRICTION_KEYWORD_COUNT=%d' % (
            counts.get(
                'FRICTION',
                0)))
        print('SURFACE_BEHAVIOR_KEYWORD_COUNT=%d' % (
            counts.get(
                'SURFACE BEHAVIOR',
                0)))
        print('SOURCE_RELATION_RECORD_COUNT=%d' % (
            len(
                relation_records)))
        print('CONTACT_PAIR_PROPERTY_REFERENCE_COUNT=%d' % (
            len(
                contact_pair_property_records)))

        unresolved_property_count = 0
        property_record_index = 0

        while property_record_index < len(
                contact_pair_property_records):

            property_record = (
                contact_pair_property_records[
                    property_record_index])

            print('CONTACT_PAIR_PROPERTY_RECORD_BEGIN')
            print('SOURCE_LINE_NUMBER=%d' % (
                property_record[0]))
            print('INTERACTION_PROPERTY_NAME=%s' % (
                property_record[1]))
            print('INTERACTION_PROPERTY_LINK_RESOLVES=%s' % yes_no(
                property_record[2]))
            print('CONTACT_PAIR_PROPERTY_RECORD_END')

            if not property_record[2]:
                unresolved_property_count += 1

            property_record_index += 1

        print('UNRESOLVED_CONTACT_PAIR_PROPERTY_REFERENCE_COUNT=%d' % (
            unresolved_property_count))
        print('MODEL_CONTACT_PAIR_PROPERTY_LINK_CONTRACT=%s' % yes_no(
            unresolved_property_count == 0))

        record_index = 0

        while record_index < len(
                relation_records):

            relation = (
                relation_records[
                    record_index])

            print('SOURCE_RELATION_RECORD_BEGIN')
            print('SOURCE_RELATION_INDEX=%d' % (
                record_index))
            print('SOURCE_LINE_NUMBER=%d' % (
                relation[0]))
            print('KEYWORD_NAME=%s' % (
                relation[1]))
            print('KEYWORD_LINE=%s' % (
                relation[2]))

            if relation[3]:
                print('PRECEDING_COMMENTS_BEGIN')
                print(relation[3])
                print('PRECEDING_COMMENTS_END')
            else:
                print('PRECEDING_COMMENTS=NONE')

            print('FIRST_DATA_LINE=%s' % (
                relation[4]))
            print('SOURCE_RELATION_RECORD_END')

            record_index += 1

        print('MODEL_SOURCE_RELATION_INVENTORY_END')

        records[model_label] = {
            'counts':
                counts,
            'relation_records':
                tuple(
                    relation_records),
            'contact_pair_property_records':
                tuple(
                    contact_pair_property_records),
        }

        target_index += 1

    print('SOURCE_RELATION_INVENTORY_COMPLETED=YES')
    print('SOURCE_CONTACT_PAIR_PROPERTY_LINK_CONTRACT=%s' % yes_no(
        all_contact_pair_property_links_resolve))
    print('SOURCE_RELATION_INVENTORY_AUDIT_END')

    return {
        'records':
            records,
        'property_link_contract':
            all_contact_pair_property_links_resolve,
        'required_contract':
            all_contact_pair_property_links_resolve,
    }


def evaluate_source_repository_closure(
        source_result):

    print('SOURCE_REPOSITORY_COUNT_CLOSURE_BEGIN')

    all_contact_pairs_close = True
    tie_count_differences = {}
    target_index = 0

    while target_index < len(
            MODEL_TARGETS):

        target = MODEL_TARGETS[
            target_index]
        model_label = target[0]
        expected_constraints = target[2]
        expected_interactions = target[3]
        source_counts = (
            source_result[
                'records'][
                    model_label][
                        'counts'])

        repository_ties = (
            expected_constraints.get(
                'Tie',
                0))
        source_ties = (
            source_counts.get(
                'TIE',
                0))
        repository_contacts = (
            expected_interactions.get(
                'SurfaceToSurfaceStd',
                0) +
            expected_interactions.get(
                'SurfaceToSurfaceExp',
                0))
        source_contacts = (
            source_counts.get(
                'CONTACT PAIR',
                0))
        contact_close = (
            repository_contacts ==
            source_contacts)
        tie_difference = (
            source_ties -
            repository_ties)

        print('MODEL_SOURCE_REPOSITORY_CLOSURE='
              '%s|REPOSITORY_TIE=%d|SOURCE_TIE=%d|'
              'SOURCE_MINUS_REPOSITORY_TIE=%d|'
              'REPOSITORY_CONTACT=%d|SOURCE_CONTACT=%d|'
              'CONTACT_COUNT_MATCH=%s' % (
                  model_label,
                  repository_ties,
                  source_ties,
                  tie_difference,
                  repository_contacts,
                  source_contacts,
                  yes_no(
                      contact_close),
              ))

        if not contact_close:
            all_contact_pairs_close = False

        tie_count_differences[
            model_label] = (
                tie_difference)

        target_index += 1

    t360_analysis_extra_ties = (
        tie_count_differences[
            'T360_ANALYSIS'] == 2)

    print('ALL_CONTACT_PAIR_COUNTS_CLOSE_TO_'
          'INTERACTION_REPOSITORIES=%s' % yes_no(
              all_contact_pairs_close))
    print('T360_ANALYSIS_SOURCE_TIE_MINUS_'
          'REPOSITORY_TIE_EQUALS_2=%s' % yes_no(
              t360_analysis_extra_ties))
    print('T360_ANALYSIS_EXTRA_SOURCE_TIES_'
          'CLASSIFICATION=OPEN_SOURCE_ONLY_CONSTRAINT_FINDING')
    print('SOURCE_REPOSITORY_COUNT_DIFFERENCES_ARE_'
          'FINDINGS_NOT_AUTOMATIC_FAILURE=YES')
    print('SOURCE_REPOSITORY_COUNT_CLOSURE_END')

    return {
        'required_contract':
            all_contact_pairs_close,
        'tie_count_differences':
            tie_count_differences,
        't360_analysis_extra_ties':
            t360_analysis_extra_ties,
    }


def compare_model_groups(
        constraint_result,
        interaction_result,
        property_result):

    print('PART_B_CROSS_MODEL_COMPARISON_BEGIN')

    native_constraint_match = (
        constraint_result[
            'signatures'][
                'T120_NATIVE'] ==
        constraint_result[
            'signatures'][
                'T360_NATIVE'])
    analysis_constraint_match = (
        constraint_result[
            'signatures'][
                'T120_ANALYSIS'] ==
        constraint_result[
            'signatures'][
                'T360_ANALYSIS'])
    native_interaction_match = (
        interaction_result[
            'signatures'][
                'T120_NATIVE'] ==
        interaction_result[
            'signatures'][
                'T360_NATIVE'])
    analysis_interaction_match = (
        interaction_result[
            'signatures'][
                'T120_ANALYSIS'] ==
        interaction_result[
            'signatures'][
                'T360_ANALYSIS'])
    native_property_match = (
        property_result[
            'signatures'][
                'T120_NATIVE'] ==
        property_result[
            'signatures'][
                'T360_NATIVE'])
    analysis_property_match = (
        property_result[
            'signatures'][
                'T120_ANALYSIS'] ==
        property_result[
            'signatures'][
                'T360_ANALYSIS'])

    print('T120_T360_NATIVE_CONSTRAINT_'
          'DIRECT_SIGNATURE_EXACT_MATCH=%s' % yes_no(
              native_constraint_match))
    print('T120_T360_ANALYSIS_CONSTRAINT_'
          'DIRECT_SIGNATURE_EXACT_MATCH=%s' % yes_no(
              analysis_constraint_match))
    print('T120_T360_NATIVE_INTERACTION_'
          'DIRECT_SIGNATURE_EXACT_MATCH=%s' % yes_no(
              native_interaction_match))
    print('T120_T360_ANALYSIS_INTERACTION_'
          'DIRECT_SIGNATURE_EXACT_MATCH=%s' % yes_no(
              analysis_interaction_match))
    print('T120_T360_NATIVE_CONTACT_PROPERTY_'
          'DIRECT_SIGNATURE_EXACT_MATCH=%s' % yes_no(
              native_property_match))
    print('T120_T360_ANALYSIS_CONTACT_PROPERTY_'
          'DIRECT_SIGNATURE_EXACT_MATCH=%s' % yes_no(
              analysis_property_match))
    print('CROSS_MODEL_DIFFERENCES_ARE_FINDINGS_'
          'NOT_AUTOMATIC_FAILURE=YES')
    print('PART_B_CROSS_MODEL_COMPARISON_END')

    return {
        'required_contract':
            True,
    }


def evaluate_contracts(
        inventory_contract,
        constraint_result,
        interaction_result,
        property_result,
        source_result,
        source_closure_result,
        comparison_result):

    required_contract = (
        inventory_contract and
        constraint_result[
            'required_contract'] and
        interaction_result[
            'required_contract'] and
        property_result[
            'required_contract'] and
        source_result[
            'required_contract'] and
        source_closure_result[
            'required_contract'] and
        comparison_result[
            'required_contract'])

    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'PREFLIGHT_CONTRACT_SUMMARY_BEGIN')
    print('PART_B_INVENTORY_LOCK_CONTRACT=%s' % yes_no(
        inventory_contract))
    print('CONSTRAINT_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        constraint_result[
            'required_contract']))
    print('INTERACTION_TYPE_SPECIFIC_MEMBER_CONTRACT=%s' % yes_no(
        interaction_result[
            'required_contract']))
    print('CONTACT_PROPERTY_SUBOPTION_MEMBER_CONTRACT=%s' % yes_no(
        property_result[
            'required_contract']))
    print('SOURCE_RELATION_INVENTORY_CONTRACT=%s' % yes_no(
        source_result[
            'required_contract']))
    print('SOURCE_CONTACT_PAIR_PROPERTY_LINK_CONTRACT=%s' % yes_no(
        source_result[
            'property_link_contract']))
    print('SOURCE_CONTACT_PAIR_COUNT_CLOSURE_CONTRACT=%s' % yes_no(
        source_closure_result[
            'required_contract']))
    print('T360_ANALYSIS_EXTRA_SOURCE_TIE_COUNT=%d' % (
        source_closure_result[
            'tie_count_differences'][
                'T360_ANALYSIS']))
    print('T360_ANALYSIS_EXTRA_SOURCE_TIES_RESOLVED=NO')
    print('PART_B_CROSS_MODEL_COMPARISON_COMPLETED=%s' % yes_no(
        comparison_result[
            'required_contract']))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'PREFLIGHT_REQUIRED_CONTRACTS_PASS=%s' % yes_no(
              required_contract))
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'MAIN_AUDIT_GENERATION_AUTHORIZED=%s' % yes_no(
              required_contract))
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
    print('SOURCE_FREEZE_PASS=False')
    print('OPEN_EVIDENCE_BOUNDARY_1='
          'T360_ANALYSIS_TWO_SOURCE_ONLY_TIES_'
          'REQUIRE_EXACT_NAME_AND_REGION_CLOSURE')
    print('OPEN_EVIDENCE_BOUNDARY_2='
          'INTERACTION_STATE_PROPAGATED_VALUES_NOT_AUDITED')
    print('OPEN_EVIDENCE_BOUNDARY_3='
          'PHYSICAL_CORRECTNESS_OF_CONTACT_VERSUS_TIE_'
          'NOT_ADJUDICATED')
    print('OPEN_EVIDENCE_BOUNDARY_4='
          'CONTACTPROPERTY_TANGENTIAL_BEHAVIOR_EXACT_'
          'SOURCE_MAPPING_REQUIRES_PART_B_MAIN_AUDIT')
    print('NEXT_STEP='
          'GENERATE_PART_B_MAIN_AUDIT_AFTER_THIS_'
          'PREFLIGHT_PASS_AND_SOURCE_ONLY_TIE_IDENTIFICATION')
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'PREFLIGHT_CONTRACT_SUMMARY_END')

    return required_contract


def print_header():
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'TYPE_SPECIFIC_MEMBER_PREFLIGHT_BEGIN')
    print('SCRIPT_NAME=%s' % (
        SCRIPT_NAME))
    print('SCRIPT_REVISION=%d' % (
        SCRIPT_REVISION))
    print('MODULE_NAME='
          'ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
          'LOAD_OUTPUT_CONTRACT')
    print('PREFLIGHT_PART='
          'PART_B_CONSTRAINT_INTERACTION_PROPERTY')
    print('PREVIOUS_AUDIT_STATE='
          'PART_B_TYPE_SPECIFIC_MEMBER_PREFLIGHT_REVISION_6_'
          'FAILED_SAFE_AT_CONTACTPROPERTY_TANGENTIALBEHAVIOR')
    print('REVISION_5_CORRECTION_RETAINED='
          'REMOVE_UNAVAILABLE_R2019X_SURFACETOSURFACESTD_'
          'CONTACTCONTROLS_DIRECT_MEMBER_ONLY')
    print('REVISION_6_CORRECTION_RETAINED='
          'REMOVE_UNAVAILABLE_R2019X_SURFACETOSURFACEEXP_'
          'CONTACTCONTROLS_DIRECT_MEMBER_ONLY')
    print('REVISION_7_CORRECTION='
          'DEFER_CONTACTPROPERTY_TANGENTIALBEHAVIOR_'
          'TO_SOURCE_RELATION_AUDIT_ONLY')
    print('SCRIPT_BUILD_MARKER='
          'UCFT_M6_PART_B_PREFLIGHT_REV7_TANGENTIAL_SOURCE_DEFER')
    print('EXACT_RUNTIME_FAILURE_ONLY_CORRECTED=YES')
    print('CONTACTPROPERTY_NORMALBEHAVIOR_DIRECT_AUDIT_RETAINED=YES')
    print('CONTACTPROPERTY_TANGENTIALBEHAVIOR_ABSENCE_IN_SOURCE_'
          'INFERRED=NO')
    print('DIRECT_MEMBER_CONTRACT_SOURCE='
          'ABAQUS_2016_SCRIPTING_REFERENCE_'
          'PLUS_CURRENT_OFFICIAL_TIE_COUPLING_CONTACTPROPERTY')
    print('R2019X_LEGACY_REGION_MEMBER_NAMES='
          'MASTER_SLAVE')
    print('R2019X_COUPLING_ALPHA_DIRECT_MEMBER_AVAILABLE=NO')
    print('R2019X_COUPLING_ALPHA_ACCESS_ATTEMPTED=NO')
    print('R2019X_INTERACTION_CREATE_STEP_NAME_'
          'DIRECT_MEMBER_AVAILABLE=NO')
    print('R2019X_INTERACTION_CREATE_STEP_NAME_'
          'ACCESS_ATTEMPTED=NO')
    print('R2019X_INTERACTION_INTERACTION_PROPERTY_'
          'DIRECT_MEMBER_AVAILABLE=NO')
    print('R2019X_INTERACTION_INTERACTION_PROPERTY_'
          'DIRECT_MEMBER_ACCESS_ATTEMPTED=NO')
    print('INTERACTION_PROPERTY_LINK_SOURCE_ROUTE='
          'CONTACT_PAIR_KEYWORD_INTERACTION_PARAMETER')
    print('R2019X_SURFACETOSURFACESTD_CONTACT_CONTROLS_'
          'DIRECT_MEMBER_AVAILABLE=NO')
    print('R2019X_SURFACETOSURFACESTD_CONTACT_CONTROLS_'
          'ACCESS_ATTEMPTED=NO')
    print('R2019X_SURFACETOSURFACEEXP_CONTACT_CONTROLS_'
          'DIRECT_MEMBER_AVAILABLE=NO')
    print('R2019X_SURFACETOSURFACEEXP_CONTACT_CONTROLS_'
          'ACCESS_ATTEMPTED=NO')
    print('R2019X_CURRENT_CONTACTPROPERTY_TANGENTIALBEHAVIOR_'
          'DIRECT_MEMBER_CONTRACT='
          'NOT_RELIABLE_FOR_CURRENT_MODEL_OBJECTS')
    print('R2019X_CONTACTPROPERTY_TANGENTIALBEHAVIOR_'
          'DIRECT_MEMBER_ACCESS_ATTEMPTED_IN_REV7=NO')
    print('CONTACTPROPERTY_TANGENTIALBEHAVIOR_SOURCE_ROUTE='
          'KEYWORDBLOCK_OR_CANONICAL_INPUT')
    print('SOURCE_ROUTES='
          'THREE_KEYWORDBLOCKS_PLUS_'
          'T360_CANONICAL_EXTERNAL_INPUT')
    print('SOURCE_RELATION_TEXT_INVENTORY=YES')
    print('T360_ANALYSIS_EXPECTED_MODEL_TIE_COUNT=40')
    print('T360_ANALYSIS_EXPECTED_CANONICAL_SOURCE_TIE_COUNT=42')
    print('SOURCE_COUNT_DIFFERENCES_ARE_FINDINGS_'
          'NOT_AUTOMATIC_FAILURE=YES')
    print('INTERACTION_STATE_VALUE_MEMBER_ACCESS_ATTEMPTED=NO')
    print('KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
    print('MODEL_MODIFICATION_ATTEMPTED=NO')
    print('CONSTRAINT_MODIFICATION_ATTEMPTED=NO')
    print('INTERACTION_MODIFICATION_ATTEMPTED=NO')
    print('CONTACT_PROPERTY_MODIFICATION_ATTEMPTED=NO')
    print('INPUT_FILE_WRITE_ATTEMPTED=NO')
    print('MDB_SAVE_ATTEMPTED=NO')
    print('JOB_ACTION_ATTEMPTED=NO')
    print('READ_ONLY_AUDIT=YES')
    print('REFLECTION_API_USED=NO')
    print('EXCEPTION_STYLE_API_PROBING_USED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATED=NO')
    print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
    print('STAGE1_BUILD_AUTHORIZED_NOW=False')


def print_failure_context():
    print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
          'TYPE_SPECIFIC_MEMBER_PREFLIGHT_FAILED')
    print('FAILED_STAGE=%s' % (
        CURRENT_STAGE))
    print('FAILED_MEMBER_NAME=%s' % (
        CURRENT_MEMBER))
    print('FAILED_OBJECT_TYPE=%s' % (
        CURRENT_OBJECT_TYPE))
    print('FAILED_MODEL_NAME=%s' % (
        CURRENT_MODEL))
    print('FAILED_REPOSITORY_NAME=%s' % (
        CURRENT_REPOSITORY))
    print('FAILED_OBJECT_KEY=%s' % (
        CURRENT_OBJECT_KEY))
    print('FAILED_SOURCE_ROUTE=%s' % (
        CURRENT_SOURCE_ROUTE))
    print('FAILED_SOURCE_INDEX=%d' % (
        CURRENT_SOURCE_INDEX))
    print('ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print('ORIGINAL_TRACEBACK_END')


def main():
    print_header()
    before_snapshot = None

    try:
        validate_exact_targets()
        before_snapshot = (
            capture_snapshot())
        inventory_contract = (
            validate_inventory_lock())
        constraint_result = (
            audit_constraints())
        interaction_result = (
            audit_interactions())
        property_result = (
            audit_contact_properties())
        source_result = (
            source_relation_inventory())
        source_closure_result = (
            evaluate_source_repository_closure(
                source_result))
        comparison_result = (
            compare_model_groups(
                constraint_result,
                interaction_result,
                property_result))
        required_contract = (
            evaluate_contracts(
                inventory_contract,
                constraint_result,
                interaction_result,
                property_result,
                source_result,
                source_closure_result,
                comparison_result))
        after_snapshot = (
            capture_snapshot())
        read_only_pass = (
            compare_snapshots(
                before_snapshot,
                after_snapshot))

        print('READ_ONLY_INVARIANTS_FINAL=%s' % (
            'PASS' if read_only_pass else
            'FAIL'))

        if not read_only_pass:
            print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
                  'FINAL_STATUS=SAFETY_VIOLATION')
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
            return

        if not required_contract:
            raise AuditContractError(
                'PART_B_PREFLIGHT_REQUIRED_CONTRACT_FAILED')

        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'TYPE_SPECIFIC_MEMBER_PREFLIGHT_'
              'COMPLETED_SUCCESSFULLY')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'PREFLIGHT_REQUIRED_CONTRACTS_PASS=YES')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'MAIN_AUDIT_GENERATION_AUTHORIZED=YES')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'TYPE_SPECIFIC_MEMBER_PREFLIGHT_END')
        print('SCRIPT_END=NORMAL')

    except Exception:
        print_failure_context()

        read_only_evaluated = False
        read_only_pass = False

        if before_snapshot is not None:
            after_failure_snapshot = (
                capture_snapshot())
            read_only_pass = (
                compare_snapshots(
                    before_snapshot,
                    after_failure_snapshot))
            read_only_evaluated = True

        print('READ_ONLY_INVARIANTS_AFTER_FAILURE_EVALUATED=%s' % yes_no(
            read_only_evaluated))

        if read_only_evaluated:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS' if read_only_pass else
                'FAIL'))
        else:
            print('READ_ONLY_INVARIANTS_AFTER_FAILURE='
                  'NOT_EVALUATED_BEFORE_INITIAL_SNAPSHOT')

        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'FINAL_STATUS=FAILED')
        print('MODULE_6_CONSTRAINT_INTERACTION_PART_B_'
              'MAIN_AUDIT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_GENERATION_AUTHORIZED=NO')
        print('MODULE_6_MAIN_SCRIPT_RUN_AUTHORIZED=NO')
        print('KEYWORDBLOCK_SYNCH_VERSIONS_AUTHORIZED=NO')
        print('INPUT_FILE_WRITE_AUTHORIZED=NO')
        print('SOURCE_FREEZE_PASS=False')
        print('STAGE1_READY_AFTER_MANUAL_CLEANUP=False')
        print('STAGE1_BUILD_AUTHORIZED_NOW=False')

        if (
            read_only_evaluated and
            not read_only_pass
        ):
            print('SCRIPT_END=ABORTED_SAFETY_VIOLATION')
        else:
            print('SCRIPT_END=NORMAL_AFTER_READ_FAILURE')


main()
