# -*- coding: ascii -*-
from __future__ import print_function

from abaqus import *
from abaqusConstants import *
import hashlib
import os
import traceback


SCRIPT_NAME = 'UCFT_STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT.py'
SCRIPT_REVISION = 1
SCRIPT_BUILD_MARKER = (
    'UCFT_STAGE1_NATIVE_REBUILD_R1_'
    'EMPTY_MODEL_COMPONENT_COPY_CONSTRUCTORS')

EXPECTED_CAE_PATH = (
    r'C:\03SCI\abaqus-UCFT test\GS_boundary.cae')
EXPECTED_WORKING_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test')
SECONDARY_SCAN_DIRECTORY = (
    r'C:\03SCI\abaqus-UCFT test\new temp')

T120_SOURCE_MODEL = 'Buckle-Test-T120-0707'
T360_SOURCE_MODEL = 'Buckle-Test-T120-360-0707'

T120_TARGET_MODEL = 'UCFT_T120_NATIVE_REBUILD_STAGE1'
T360_TARGET_MODEL = 'UCFT_T360_NATIVE_REBUILD_STAGE1'

T120_TARGET_JOB = 'Job_UCFT_T120_NATIVE_REBUILD_STAGE1'
T360_TARGET_JOB = 'Job_UCFT_T360_NATIVE_REBUILD_STAGE1'

TARGET_MODEL_NAMES = (
    T120_TARGET_MODEL,
    T360_TARGET_MODEL,
)
TARGET_JOB_NAMES = (
    T120_TARGET_JOB,
    T360_TARGET_JOB,
)

BUILD_SEQUENCE = (
    (
        'T120',
        T120_SOURCE_MODEL,
        T120_TARGET_MODEL,
    ),
    (
        'T360',
        T360_SOURCE_MODEL,
        T360_TARGET_MODEL,
    ),
)

MODEL_DESCRIPTION_SENTINEL = (
    'UCFT_STAGE1_NATIVE_REBUILD_CONTROLLED_BUILD_R1')

FINAL_FREEZE_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE_FINAL.txt')
FINAL_FREEZE_TEXT_SIZE = 5237
FINAL_FREEZE_TEXT_SHA256 = (
    '4b5316620fc44c64c9b7771200b786ab'
    '602136fae0a23f943b8f29a7ccd25e5b')

FINAL_FREEZE_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_T360_NATIVE_REBUILD_'
    r'SOURCE_FREEZE_FINAL.pkl')
FINAL_FREEZE_PICKLE_SIZE = 37530
FINAL_FREEZE_PICKLE_SHA256 = (
    '949879756a8f41536188cb0d26d54882'
    '6f10e5bed116292ed38207fc6163d241')

NAMESPACE_LOCK_TEXT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_TARGET_NAMESPACE_LOCK.txt')
NAMESPACE_LOCK_TEXT_SIZE = 2504
NAMESPACE_LOCK_TEXT_SHA256 = (
    '0af7a2f9b3d93515d9d0c4a079ce9d12'
    'c453b074a8477ce8091d31a9f57dfb20')

NAMESPACE_LOCK_PICKLE_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_TARGET_NAMESPACE_LOCK.pkl')
NAMESPACE_LOCK_PICKLE_SIZE = 5768
NAMESPACE_LOCK_PICKLE_SHA256 = (
    'a44a0ab7173f7ce241262d184d6b1b69'
    'c1cd2485faaabc956ebf71469fb6c70a')

BUILD_PREFLIGHT_REV2_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_STAGE1_BUILD_ROUTE_AND_'
    r'TRANSACTION_PREFLIGHT_REV2.py')
BUILD_PREFLIGHT_REV2_SIZE = 59230
BUILD_PREFLIGHT_REV2_SHA256 = (
    'e53a478af2165058942c1993bfd0084e'
    'eb9a86f29e1a461a1b48eaef81a1f95e')

MODULE_1_CURRENT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_CONTACT_GEOMETRY_AUDIT.py')
MODULE_1_CURRENT_SIZE = 41407
MODULE_1_CURRENT_SHA256 = (
    '630d72b2af5bf117b5e0b7771ae48805'
    '9c1675ebc2bde87da2f692080268609c')

MODULE_2_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_GEOMETRY_PARTITION_INSTANCE_STATE_AUDIT.py')
MODULE_2_SIZE = 77724
MODULE_2_SHA256 = (
    '3a9c874c72b13554645daea26e663a7c'
    '8c9ef825a47a51c33d5860104f818398')

MODULE_3_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_PARAMETER_GEOMETRY_TOPOLOGY_'
    r'CONTRACT_AUDIT_REV2.py')
MODULE_3_SIZE = 104686
MODULE_3_SHA256 = (
    'c47f2073d7ffc2005cf44d5d8db50fd9'
    '99fc6e79c1ed4bc7d6516d44e6c90a6a')

MODULE_4_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_SHELL_SECTION_NORMAL_OFFSET_'
    r'AND_MESH_CONTRACT_AUDIT.py')
MODULE_4_SIZE = 116388
MODULE_4_SHA256 = (
    'deb82a0cc01490e09fcdeabba2f5c283f'
    'fec76719e00626d8242751b8e2576db')

MODULE_5_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_MATERIAL_SECTION_AND_'
    r'CONSTITUTIVE_CONTRACT_AUDIT.py')
MODULE_5_SIZE = 112535
MODULE_5_SHA256 = (
    '1b8a2042d1dcec769da09b2a29249ae4'
    '88482c57ece9c6946a851cfd58aabbcf')

MODULE_6_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_ASSEMBLY_STEP_INTERACTION_CONSTRAINT_'
    r'LOAD_OUTPUT_CONTRACT_AUDIT.py')
MODULE_6_SIZE = 151717
MODULE_6_SHA256 = (
    '348149a8f4ad33326b2050eae1f644fb'
    '3bfa507f606a5f99bb5d57d22447c539')

T120_CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T120_NATIVE_CANONICAL_EXPORT.inp')
T120_CANONICAL_INPUT_SIZE = 2520741
T120_CANONICAL_INPUT_SHA256 = (
    '38a6c82fce9fce7d85134bafe9595bb4'
    '164527eddba452990fd7207de850c173')

T360_CANONICAL_INPUT_PATH = (
    r'C:\03SCI\abaqus-UCFT test'
    r'\UCFT_T360_NATIVE_CANONICAL_EXPORT.inp')
T360_CANONICAL_INPUT_SIZE = 2114793
T360_CANONICAL_INPUT_SHA256 = (
    'bf5c21d85c52ee5c67d926ea9b144f7'
    '263c34191b03aa8daf064258e8014f8d1')

LOCKED_FILE_SPECS = (
    (
        'FINAL_SOURCE_FREEZE_TEXT',
        FINAL_FREEZE_TEXT_PATH,
        FINAL_FREEZE_TEXT_SIZE,
        FINAL_FREEZE_TEXT_SHA256,
    ),
    (
        'FINAL_SOURCE_FREEZE_PICKLE',
        FINAL_FREEZE_PICKLE_PATH,
        FINAL_FREEZE_PICKLE_SIZE,
        FINAL_FREEZE_PICKLE_SHA256,
    ),
    (
        'STAGE1_NAMESPACE_LOCK_TEXT',
        NAMESPACE_LOCK_TEXT_PATH,
        NAMESPACE_LOCK_TEXT_SIZE,
        NAMESPACE_LOCK_TEXT_SHA256,
    ),
    (
        'STAGE1_NAMESPACE_LOCK_PICKLE',
        NAMESPACE_LOCK_PICKLE_PATH,
        NAMESPACE_LOCK_PICKLE_SIZE,
        NAMESPACE_LOCK_PICKLE_SHA256,
    ),
    (
        'STAGE1_BUILD_PREFLIGHT_REV2',
        BUILD_PREFLIGHT_REV2_PATH,
        BUILD_PREFLIGHT_REV2_SIZE,
        BUILD_PREFLIGHT_REV2_SHA256,
    ),
    (
        'MODULE_1_CURRENT_SEMANTIC_EVIDENCE',
        MODULE_1_CURRENT_PATH,
        MODULE_1_CURRENT_SIZE,
        MODULE_1_CURRENT_SHA256,
    ),
    (
        'MODULE_2_FINAL_SCRIPT',
        MODULE_2_PATH,
        MODULE_2_SIZE,
        MODULE_2_SHA256,
    ),
    (
        'MODULE_3_FINAL_SCRIPT',
        MODULE_3_PATH,
        MODULE_3_SIZE,
        MODULE_3_SHA256,
    ),
    (
        'MODULE_4_FINAL_SCRIPT',
        MODULE_4_PATH,
        MODULE_4_SIZE,
        MODULE_4_SHA256,
    ),
    (
        'MODULE_5_FINAL_SCRIPT',
        MODULE_5_PATH,
        MODULE_5_SIZE,
        MODULE_5_SHA256,
    ),
    (
        'MODULE_6_FINAL_SCRIPT',
        MODULE_6_PATH,
        MODULE_6_SIZE,
        MODULE_6_SHA256,
    ),
    (
        'T120_NATIVE_CANONICAL_INPUT',
        T120_CANONICAL_INPUT_PATH,
        T120_CANONICAL_INPUT_SIZE,
        T120_CANONICAL_INPUT_SHA256,
    ),
    (
        'T360_NATIVE_CANONICAL_INPUT',
        T360_CANONICAL_INPUT_PATH,
        T360_CANONICAL_INPUT_SIZE,
        T360_CANONICAL_INPUT_SHA256,
    ),
)

EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES = {
    'T120': {
        'model_name':
            T120_SOURCE_MODEL,
        'edited':
            1,
        'last_synch_count':
            1785628349.41,
        'last_synch_tolerance':
            0.1,
        'sieblock_count':
            703,
        'sequence_sha256':
            'ccf75506e581a5cd08d6dabfd5e0c303'
            '2aae0dbb0db8902b80f23fd18a7e6375',
        'cload_count':
            1,
        'dload_count':
            0,
        'dsload_count':
            0,
    },
    'T360': {
        'model_name':
            T360_SOURCE_MODEL,
        'edited':
            1,
        'last_synch_count':
            1785633564.41,
        'last_synch_tolerance':
            0.1,
        'sieblock_count':
            703,
        'sequence_sha256':
            '2a16132ead2c7715676ce4ed1bf03866'
            'f8369e9dcee06cd40450ff9f5b1c119b',
        'cload_count':
            1,
        'dload_count':
            0,
        'dsload_count':
            0,
    },
}

EXPECTED_NATIVE_INVENTORY = {
    'T120': {
        'part_instance_count':
            88,
        'model_instance_count':
            0,
        'constraint_type_counts': {
            'Coupling':
                2,
            'EmbeddedRegion':
                1,
            'ShellSolidCoupling':
                2,
            'Tie':
                36,
        },
        'interaction_type_counts': {
            'SurfaceToSurfaceStd':
                20,
        },
        'interaction_property_type_counts': {
            'ContactProperty':
                2,
        },
        'amplitude_type_counts': {
            'SmoothStepAmplitude':
                1,
        },
        'boundary_condition_type_counts': {
            'DisplacementBC':
                6,
        },
        'load_type_counts': {
            'ConcentratedForce':
                1,
            'Gravity':
                1,
            'Pressure':
                1,
        },
        'step_type_counts': {
            'InitialStep':
                1,
            'BuckleStep':
                1,
        },
        'field_output_type_counts': {
            'FieldOutputRequest':
                1,
        },
        'history_output_type_counts': {
            'HistoryOutputRequest':
                3,
        },
    },
    'T360': {
        'part_instance_count':
            88,
        'model_instance_count':
            0,
        'constraint_type_counts': {
            'Coupling':
                2,
            'EmbeddedRegion':
                1,
            'ShellSolidCoupling':
                2,
            'Tie':
                40,
        },
        'interaction_type_counts': {
            'SurfaceToSurfaceStd':
                16,
        },
        'interaction_property_type_counts': {
            'ContactProperty':
                2,
        },
        'amplitude_type_counts': {
            'SmoothStepAmplitude':
                1,
        },
        'boundary_condition_type_counts': {
            'DisplacementBC':
                6,
        },
        'load_type_counts': {
            'ConcentratedForce':
                1,
            'Gravity':
                1,
            'Pressure':
                1,
        },
        'step_type_counts': {
            'InitialStep':
                1,
            'BuckleStep':
                1,
        },
        'field_output_type_counts': {
            'FieldOutputRequest':
                1,
        },
        'history_output_type_counts': {
            'HistoryOutputRequest':
                3,
        },
    },
}

RESERVED_ANALYSIS_EXTENSIONS = (
    '.inp',
    '.odb',
    '.dat',
    '.msg',
    '.sta',
    '.com',
    '.prt',
    '.sim',
    '.res',
    '.lck',
    '.log',
    '.pac',
    '.sel',
    '.stt',
    '.mdl',
)

CURRENT_STAGE = 'NOT_STARTED'
CURRENT_BRANCH = 'NONE'
CURRENT_REPOSITORY = 'NONE'
CURRENT_KEY = 'NONE'
CURRENT_PATH = 'NONE'
CREATED_TARGET_MODELS = []


class Stage1NativeRebuildError(Exception):
    pass


def yes_no(value):
    if value:
        return 'YES'
    return 'NO'


def set_context(
        stage,
        branch,
        repository,
        key,
        path):

    global CURRENT_STAGE
    global CURRENT_BRANCH
    global CURRENT_REPOSITORY
    global CURRENT_KEY
    global CURRENT_PATH

    CURRENT_STAGE = stage
    CURRENT_BRANCH = branch
    CURRENT_REPOSITORY = repository
    CURRENT_KEY = key
    CURRENT_PATH = path


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(
            os.path.abspath(path)))


def sorted_keys(repository):
    values = list(
        repository.keys())
    values.sort()
    return tuple(
        values)


def type_name(value):
    return type(
        value).__name__


def qualified_type_name(value):
    value_type = type(
        value)

    return '%s.%s' % (
        value_type.__module__,
        value_type.__name__)


def type_counts(repository):
    counts = {}

    for key in sorted_keys(
            repository):

        current_type = type_name(
            repository[
                key])
        counts[
            current_type] = (
                counts.get(
                    current_type,
                    0) +
                1)

    return counts


def count_text(counts):
    keys = list(
        counts.keys())
    keys.sort()
    values = []

    for key in keys:
        values.append(
            '%s:%d' % (
                key,
                counts[
                    key]))

    if not values:
        return 'NONE'

    return ';'.join(
        values)


def value_bytes(value):
    if isinstance(
            value,
            bytes):

        return value

    return value.encode(
        'utf-8')


def sha256_bytes(data):
    return hashlib.sha256(
        data).hexdigest()


def read_file_bytes(path):
    set_context(
        'READ_LOCKED_FILE',
        CURRENT_BRANCH,
        CURRENT_REPOSITORY,
        CURRENT_KEY,
        path)

    handle = open(
        path,
        'rb')

    try:
        return handle.read()
    finally:
        handle.close()


def file_signature(path):
    if not os.path.isfile(
            path):

        return {
            'exists':
                False,
            'size':
                -1,
            'sha256':
                'NONE',
        }

    data = read_file_bytes(
        path)

    return {
        'exists':
            True,
        'size':
            len(
                data),
        'sha256':
            sha256_bytes(
                data),
    }


def keyword_name_from_block(block):
    lines = block.splitlines()

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith(
                '**'):
            continue

        if not stripped.startswith(
                '*'):
            return 'NONE'

        return (
            stripped[1:].split(
                ',',
                1)[0].strip().upper())

    return 'NONE'


def keyword_block_snapshot(model):
    keyword_block = model.keywordBlock
    blocks = tuple(
        keyword_block.sieBlocks)
    digest = hashlib.sha256()
    counts = {
        'CLOAD':
            0,
        'DLOAD':
            0,
        'DSLOAD':
            0,
    }

    for block in blocks:
        data = value_bytes(
            block)
        digest.update(
            str(
                len(
                    data)).encode(
                        'ascii'))
        digest.update(
            b':')
        digest.update(
            data)
        digest.update(
            b'\n')

        keyword_name = (
            keyword_name_from_block(
                block))

        if keyword_name in counts:
            counts[
                keyword_name] += 1

    return {
        'edited':
            int(
                keyword_block.edited),
        'last_synch_count':
            float(
                keyword_block.lastSynchCount),
        'sieblock_count':
            len(
                blocks),
        'sequence_sha256':
            digest.hexdigest(),
        'cload_count':
            counts[
                'CLOAD'],
        'dload_count':
            counts[
                'DLOAD'],
        'dsload_count':
            counts[
                'DSLOAD'],
    }


def repository_signature(repository):
    records = []

    for key in sorted_keys(
            repository):

        records.append(
            (
                str(
                    key),
                qualified_type_name(
                    repository[
                        key]),
            ))

    return tuple(
        records)


def element_type_counts(elements):
    counts = {}

    for element in elements:
        current_type = str(
            element.type)
        counts[
            current_type] = (
                counts.get(
                    current_type,
                    0) +
                1)

    keys = list(
        counts.keys())
    keys.sort()
    records = []

    for key in keys:
        records.append(
            (
                key,
                counts[
                    key],
            ))

    return tuple(
        records)


def part_signature(part):
    return (
        len(
            part.cells),
        len(
            part.faces),
        len(
            part.edges),
        len(
            part.vertices),
        len(
            part.nodes),
        len(
            part.elements),
        element_type_counts(
            part.elements),
        sorted_keys(
            part.features),
        sorted_keys(
            part.sets),
        sorted_keys(
            part.surfaces),
        len(
            part.sectionAssignments),
    )


def part_repository_signature(model):
    records = []

    for key in sorted_keys(
            model.parts):

        records.append(
            (
                str(
                    key),
                part_signature(
                    model.parts[
                        key]),
            ))

    return tuple(
        records)


def reference_point_signature(assembly):
    records = []

    for key in sorted_keys(
            assembly.referencePoints):

        point = (
            assembly.referencePoints[
                key].point)

        records.append(
            (
                int(
                    key),
                (
                    float(
                        point[0]),
                    float(
                        point[1]),
                    float(
                        point[2]),
                ),
            ))

    return tuple(
        records)


def assembly_signature(model):
    assembly = model.rootAssembly

    return {
        'instances':
            repository_signature(
                assembly.instances),
        'model_instances':
            repository_signature(
                assembly.modelInstances),
        'sets':
            sorted_keys(
                assembly.sets),
        'surfaces':
            sorted_keys(
                assembly.surfaces),
        'all_sets':
            sorted_keys(
                assembly.allSets),
        'all_surfaces':
            sorted_keys(
                assembly.allSurfaces),
        'reference_points':
            reference_point_signature(
                assembly),
    }


def model_contract_signature(model):
    return {
        'sketches':
            repository_signature(
                model.sketches),
        'profiles':
            repository_signature(
                model.profiles),
        'materials':
            repository_signature(
                model.materials),
        'sections':
            repository_signature(
                model.sections),
        'parts':
            part_repository_signature(
                model),
        'assembly':
            assembly_signature(
                model),
        'amplitudes':
            repository_signature(
                model.amplitudes),
        'steps':
            repository_signature(
                model.steps),
        'interaction_properties':
            repository_signature(
                model.interactionProperties),
        'constraints':
            repository_signature(
                model.constraints),
        'interactions':
            repository_signature(
                model.interactions),
        'boundary_conditions':
            repository_signature(
                model.boundaryConditions),
        'loads':
            repository_signature(
                model.loads),
        'field_output_requests':
            repository_signature(
                model.fieldOutputRequests),
        'history_output_requests':
            repository_signature(
                model.historyOutputRequests),
    }


def reserved_output_paths():
    records = []
    directories = (
        EXPECTED_WORKING_DIRECTORY,
        SECONDARY_SCAN_DIRECTORY,
    )

    for directory in directories:
        for job_name in TARGET_JOB_NAMES:
            for extension in (
                    RESERVED_ANALYSIS_EXTENSIONS):

                records.append(
                    os.path.join(
                        directory,
                        job_name +
                        extension))

    records.sort()
    return tuple(
        records)


def reserved_output_snapshot():
    records = []

    for path in reserved_output_paths():
        if not os.path.exists(
                path):

            continue

        if os.path.isfile(
                path):

            signature = file_signature(
                path)
            records.append(
                (
                    normalize_path(
                        path),
                    signature[
                        'size'],
                    signature[
                        'sha256'],
                ))
        else:
            records.append(
                (
                    normalize_path(
                        path),
                    -2,
                    'NON_FILE_PATH',
                ))

    records.sort()
    return tuple(
        records)


def locked_files_snapshot():
    records = []

    for (
            label,
            path,
            expected_size,
            expected_hash) in (
                LOCKED_FILE_SPECS):

        signature = file_signature(
            path)
        records.append(
            (
                label,
                normalize_path(
                    path),
                signature[
                    'exists'],
                signature[
                    'size'],
                signature[
                    'sha256'],
            ))

    return tuple(
        records)


def source_models_snapshot():
    records = []

    for branch, source_name, target_name in (
            BUILD_SEQUENCE):

        if source_name in (
                mdb.models.keys()):

            records.append(
                (
                    branch,
                    source_name,
                    model_contract_signature(
                        mdb.models[
                            source_name]),
                    keyword_block_snapshot(
                        mdb.models[
                            source_name]),
                ))
        else:
            records.append(
                (
                    branch,
                    source_name,
                    'MISSING',
                    'MISSING',
                ))

    return tuple(
        records)


def capture_protected_snapshot():
    return {
        'mdb_path':
            normalize_path(
                mdb.pathName),
        'working_directory':
            normalize_path(
                os.getcwd()),
        'job_names':
            sorted_keys(
                mdb.jobs),
        'locked_files':
            locked_files_snapshot(),
        'reserved_outputs':
            reserved_output_snapshot(),
        'source_models':
            source_models_snapshot(),
    }


def compare_protected_snapshots(
        before_snapshot,
        after_snapshot):

    checks = (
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
            'JOB_NAMES_UNCHANGED',
            before_snapshot[
                'job_names'] ==
            after_snapshot[
                'job_names'],
        ),
        (
            'LOCKED_SOURCE_FILES_UNCHANGED',
            before_snapshot[
                'locked_files'] ==
            after_snapshot[
                'locked_files'],
        ),
        (
            'RESERVED_OUTPUTS_UNCHANGED',
            before_snapshot[
                'reserved_outputs'] ==
            after_snapshot[
                'reserved_outputs'],
        ),
        (
            'SOURCE_MODELS_UNCHANGED',
            before_snapshot[
                'source_models'] ==
            after_snapshot[
                'source_models'],
        ),
    )

    print(
        'STAGE1_BUILD_PROTECTED_'
        'INVARIANT_COMPARISON_BEGIN')

    all_pass = True

    for label, result in checks:
        print('%s=%s' % (
            label,
            yes_no(
                result)))

        if not result:
            all_pass = False

    print(
        'PROTECTED_INVARIANTS=%s' % (
            'PASS'
            if all_pass
            else
            'FAIL'))
    print(
        'STAGE1_BUILD_PROTECTED_'
        'INVARIANT_COMPARISON_END')

    return all_pass


def validate_environment():
    set_context(
        'VALIDATE_ENVIRONMENT',
        'GLOBAL',
        'NONE',
        'NONE',
        'NONE')

    print(
        'STAGE1_NATIVE_REBUILD_'
        'ENVIRONMENT_VALIDATION_BEGIN')

    cae_match = (
        normalize_path(
            mdb.pathName) ==
        normalize_path(
            EXPECTED_CAE_PATH))
    cwd_match = (
        normalize_path(
            os.getcwd()) ==
        normalize_path(
            EXPECTED_WORKING_DIRECTORY))

    print(
        'EXACT_CAE_PATH_MATCH=%s' % (
            yes_no(
                cae_match)))
    print(
        'EXACT_WORKING_DIRECTORY_MATCH=%s' % (
            yes_no(
                cwd_match)))

    source_pass = True

    for branch, source_name, target_name in (
            BUILD_SEQUENCE):

        present = (
            source_name in
            mdb.models.keys())
        print(
            'SOURCE_MODEL=%s|NAME=%s|PRESENT=%s' % (
                branch,
                source_name,
                yes_no(
                    present)))

        if not present:
            source_pass = False

    target_models_absent = True

    for name in TARGET_MODEL_NAMES:
        absent = (
            name not in
            mdb.models.keys())
        print(
            'TARGET_MODEL=%s|ABSENT=%s' % (
                name,
                yes_no(
                    absent)))

        if not absent:
            target_models_absent = False

    target_jobs_absent = True

    for name in TARGET_JOB_NAMES:
        absent = (
            name not in
            mdb.jobs.keys())
        print(
            'TARGET_JOB=%s|ABSENT=%s' % (
                name,
                yes_no(
                    absent)))

        if not absent:
            target_jobs_absent = False

    output_snapshot = (
        reserved_output_snapshot())
    outputs_absent = (
        len(
            output_snapshot) ==
        0)

    print(
        'RESERVED_OUTPUT_CONFLICT_COUNT=%d' % (
            len(
                output_snapshot)))

    contract = (
        cae_match and
        cwd_match and
        source_pass and
        target_models_absent and
        target_jobs_absent and
        outputs_absent)

    print(
        'STAGE1_NATIVE_REBUILD_'
        'ENVIRONMENT_CONTRACT=%s' % (
            yes_no(
                contract)))
    print(
        'STAGE1_NATIVE_REBUILD_'
        'ENVIRONMENT_VALIDATION_END')

    if not contract:
        raise Stage1NativeRebuildError(
            'ENVIRONMENT_CONTRACT_FAILED')

    return True


def validate_locked_source_chain():
    print(
        'STAGE1_NATIVE_REBUILD_'
        'SOURCE_CHAIN_VALIDATION_BEGIN')

    all_pass = True

    for (
            label,
            path,
            expected_size,
            expected_hash) in (
                LOCKED_FILE_SPECS):

        set_context(
            'VALIDATE_LOCKED_SOURCE_RECORD',
            'GLOBAL',
            label,
            'NONE',
            path)

        signature = file_signature(
            path)
        size_match = (
            signature[
                'size'] ==
            expected_size)
        hash_match = (
            signature[
                'sha256'] ==
            expected_hash)
        record_pass = (
            signature[
                'exists'] and
            size_match and
            hash_match)

        print(
            'SOURCE_CHAIN_RECORD_BEGIN')
        print(
            'SOURCE_LABEL=%s' % (
                label))
        print(
            'SOURCE_PATH=%s' % (
                path))
        print(
            'SOURCE_PRESENT=%s' % (
                yes_no(
                    signature[
                        'exists'])))
        print(
            'SOURCE_SIZE_BYTES=%d|EXPECTED=%d|MATCH=%s' % (
                signature[
                    'size'],
                expected_size,
                yes_no(
                    size_match)))
        print(
            'SOURCE_SHA256=%s|EXPECTED=%s|MATCH=%s' % (
                signature[
                    'sha256'],
                expected_hash,
                yes_no(
                    hash_match)))
        print(
            'SOURCE_CHAIN_RECORD=%s' % (
                'PASS'
                if record_pass
                else
                'FAIL'))
        print(
            'SOURCE_CHAIN_RECORD_END')

        if not record_pass:
            all_pass = False

    print(
        'STAGE1_NATIVE_REBUILD_'
        'SOURCE_CHAIN_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_NATIVE_REBUILD_'
        'SOURCE_CHAIN_VALIDATION_END')

    if not all_pass:
        raise Stage1NativeRebuildError(
            'SOURCE_CHAIN_CONTRACT_FAILED')

    return True


def validate_native_keywordblocks():
    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_KEYWORDBLOCK_VALIDATION_BEGIN')

    all_pass = True

    for branch in (
            'T120',
            'T360'):

        expected = (
            EXPECTED_NATIVE_KEYWORDBLOCK_BASELINES[
                branch])
        model_name = (
            expected[
                'model_name'])
        actual = keyword_block_snapshot(
            mdb.models[
                model_name])

        record_pass = (
            actual[
                'edited'] ==
            expected[
                'edited'] and
            abs(
                actual[
                    'last_synch_count'] -
                expected[
                    'last_synch_count']) <=
            expected[
                'last_synch_tolerance'] and
            actual[
                'sieblock_count'] ==
            expected[
                'sieblock_count'] and
            actual[
                'sequence_sha256'] ==
            expected[
                'sequence_sha256'] and
            actual[
                'cload_count'] ==
            expected[
                'cload_count'] and
            actual[
                'dload_count'] ==
            expected[
                'dload_count'] and
            actual[
                'dsload_count'] ==
            expected[
                'dsload_count'])

        print(
            'NATIVE_KEYWORDBLOCK=%s|MODEL=%s|PASS=%s' % (
                branch,
                model_name,
                yes_no(
                    record_pass)))

        if not record_pass:
            all_pass = False

    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_KEYWORDBLOCK_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_KEYWORDBLOCK_VALIDATION_END')

    if not all_pass:
        raise Stage1NativeRebuildError(
            'NATIVE_KEYWORDBLOCK_CONTRACT_FAILED')

    return True


def validate_native_inventory():
    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_INVENTORY_VALIDATION_BEGIN')

    all_pass = True

    for branch, source_name, target_name in (
            BUILD_SEQUENCE):

        model = mdb.models[
            source_name]
        assembly = model.rootAssembly
        expected = (
            EXPECTED_NATIVE_INVENTORY[
                branch])

        records = (
            (
                'PART_INSTANCE_COUNT',
                len(
                    assembly.instances),
                expected[
                    'part_instance_count'],
            ),
            (
                'MODEL_INSTANCE_COUNT',
                len(
                    assembly.modelInstances),
                expected[
                    'model_instance_count'],
            ),
        )

        print(
            'NATIVE_INVENTORY_BRANCH_BEGIN')
        print(
            'BRANCH=%s' % (
                branch))
        print(
            'SOURCE_MODEL=%s' % (
                source_name))

        branch_pass = True

        for label, actual, expected_value in records:
            match = (
                actual ==
                expected_value)
            print(
                '%s=%d|EXPECTED=%d|MATCH=%s' % (
                    label,
                    actual,
                    expected_value,
                    yes_no(
                        match)))

            if not match:
                branch_pass = False

        repository_checks = (
            (
                'CONSTRAINT_TYPE_COUNTS',
                type_counts(
                    model.constraints),
                expected[
                    'constraint_type_counts'],
            ),
            (
                'INTERACTION_TYPE_COUNTS',
                type_counts(
                    model.interactions),
                expected[
                    'interaction_type_counts'],
            ),
            (
                'INTERACTION_PROPERTY_TYPE_COUNTS',
                type_counts(
                    model.interactionProperties),
                expected[
                    'interaction_property_type_counts'],
            ),
            (
                'AMPLITUDE_TYPE_COUNTS',
                type_counts(
                    model.amplitudes),
                expected[
                    'amplitude_type_counts'],
            ),
            (
                'BOUNDARY_CONDITION_TYPE_COUNTS',
                type_counts(
                    model.boundaryConditions),
                expected[
                    'boundary_condition_type_counts'],
            ),
            (
                'LOAD_TYPE_COUNTS',
                type_counts(
                    model.loads),
                expected[
                    'load_type_counts'],
            ),
            (
                'STEP_TYPE_COUNTS',
                type_counts(
                    model.steps),
                expected[
                    'step_type_counts'],
            ),
            (
                'FIELD_OUTPUT_TYPE_COUNTS',
                type_counts(
                    model.fieldOutputRequests),
                expected[
                    'field_output_type_counts'],
            ),
            (
                'HISTORY_OUTPUT_TYPE_COUNTS',
                type_counts(
                    model.historyOutputRequests),
                expected[
                    'history_output_type_counts'],
            ),
        )

        for label, actual, expected_value in (
                repository_checks):

            match = (
                actual ==
                expected_value)
            print(
                '%s=%s|EXPECTED=%s|MATCH=%s' % (
                    label,
                    count_text(
                        actual),
                    count_text(
                        expected_value),
                    yes_no(
                        match)))

            if not match:
                branch_pass = False

        print(
            'NATIVE_INVENTORY_BRANCH_CONTRACT=%s' % (
                yes_no(
                    branch_pass)))
        print(
            'NATIVE_INVENTORY_BRANCH_END')

        if not branch_pass:
            all_pass = False

    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_INVENTORY_CONTRACT=%s' % (
            yes_no(
                all_pass)))
    print(
        'STAGE1_NATIVE_REBUILD_'
        'NATIVE_INVENTORY_VALIDATION_END')

    if not all_pass:
        raise Stage1NativeRebuildError(
            'NATIVE_INVENTORY_CONTRACT_FAILED')

    return True


def copy_sketches(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.sketches):

        set_context(
            'COPY_SKETCH',
            branch,
            'sketches',
            str(
                key),
            'NONE')
        target.ConstrainedSketch(
            name=str(
                key),
            objectToCopy=source.sketches[
                key])


def copy_profiles(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.profiles):

        set_context(
            'COPY_PROFILE',
            branch,
            'profiles',
            str(
                key),
            'NONE')
        target.Profile(
            name=str(
                key),
            objectToCopy=source.profiles[
                key])


def copy_materials(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.materials):

        set_context(
            'COPY_MATERIAL',
            branch,
            'materials',
            str(
                key),
            'NONE')
        target.Material(
            name=str(
                key),
            objectToCopy=source.materials[
                key])


def copy_sections(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.sections):

        set_context(
            'COPY_SECTION',
            branch,
            'sections',
            str(
                key),
            'NONE')
        target.Section(
            name=str(
                key),
            objectToCopy=source.sections[
                key])


def copy_parts(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.parts):

        set_context(
            'COPY_PART',
            branch,
            'parts',
            str(
                key),
            'NONE')
        target.Part(
            name=str(
                key),
            objectToCopy=source.parts[
                key],
            compressFeatureList=OFF)


def copy_assembly_instances(
        source,
        target,
        branch):

    source_assembly = (
        source.rootAssembly)
    target_assembly = (
        target.rootAssembly)

    for key in sorted_keys(
            source_assembly.instances):

        set_context(
            'COPY_ASSEMBLY_INSTANCE',
            branch,
            'rootAssembly.instances',
            str(
                key),
            'NONE')
        target_assembly.Instance(
            name=str(
                key),
            objectToCopy=source_assembly.instances[
                key])


def copy_assembly_reference_points(
        source,
        target,
        branch):

    source_assembly = (
        source.rootAssembly)
    target_assembly = (
        target.rootAssembly)

    for key in sorted_keys(
            source_assembly.referencePoints):

        set_context(
            'COPY_ASSEMBLY_REFERENCE_POINT',
            branch,
            'rootAssembly.referencePoints',
            str(
                key),
            'NONE')
        source_point = (
            source_assembly.referencePoints[
                key].point)
        target_assembly.ReferencePoint(
            point=(
                float(
                    source_point[0]),
                float(
                    source_point[1]),
                float(
                    source_point[2]),
            ))


def copy_assembly_sets(
        source,
        target,
        branch):

    source_assembly = (
        source.rootAssembly)
    target_assembly = (
        target.rootAssembly)

    for key in sorted_keys(
            source_assembly.sets):

        set_context(
            'COPY_ASSEMBLY_SET',
            branch,
            'rootAssembly.sets',
            str(
                key),
            'NONE')
        target_assembly.Set(
            name=str(
                key),
            objectToCopy=source_assembly.sets[
                key])


def copy_assembly_surfaces(
        source,
        target,
        branch):

    source_assembly = (
        source.rootAssembly)
    target_assembly = (
        target.rootAssembly)

    for key in sorted_keys(
            source_assembly.surfaces):

        set_context(
            'COPY_ASSEMBLY_SURFACE',
            branch,
            'rootAssembly.surfaces',
            str(
                key),
            'NONE')
        target_assembly.Surface(
            name=str(
                key),
            objectToCopy=source_assembly.surfaces[
                key])


def copy_amplitudes(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.amplitudes):

        set_context(
            'COPY_AMPLITUDE',
            branch,
            'amplitudes',
            str(
                key),
            'NONE')
        target.Amplitude(
            name=str(
                key),
            objectToCopy=source.amplitudes[
                key])


def copy_steps(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.steps):

        if type_name(
                source.steps[
                    key]) == (
                        'InitialStep'):

            continue

        set_context(
            'COPY_STEP',
            branch,
            'steps',
            str(
                key),
            'NONE')
        target.Step(
            name=str(
                key),
            objectToCopy=source.steps[
                key])


def copy_interaction_properties(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.interactionProperties):

        set_context(
            'COPY_INTERACTION_PROPERTY',
            branch,
            'interactionProperties',
            str(
                key),
            'NONE')
        target.InteractionProperty(
            name=str(
                key),
            objectToCopy=source.interactionProperties[
                key])


def copy_constraints(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.constraints):

        set_context(
            'COPY_CONSTRAINT',
            branch,
            'constraints',
            str(
                key),
            'NONE')
        target.Constraint(
            name=str(
                key),
            objectToCopy=source.constraints[
                key])


def copy_interactions(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.interactions):

        set_context(
            'COPY_INTERACTION',
            branch,
            'interactions',
            str(
                key),
            'NONE')
        target.Interaction(
            name=str(
                key),
            objectToCopy=source.interactions[
                key])


def copy_boundary_conditions(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.boundaryConditions):

        set_context(
            'COPY_BOUNDARY_CONDITION',
            branch,
            'boundaryConditions',
            str(
                key),
            'NONE')
        target.BoundaryCondition(
            name=str(
                key),
            objectToCopy=source.boundaryConditions[
                key])


def copy_loads(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.loads):

        set_context(
            'COPY_LOAD',
            branch,
            'loads',
            str(
                key),
            'NONE')
        target.Load(
            name=str(
                key),
            objectToCopy=source.loads[
                key])


def copy_field_output_requests(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.fieldOutputRequests):

        set_context(
            'COPY_FIELD_OUTPUT_REQUEST',
            branch,
            'fieldOutputRequests',
            str(
                key),
            'NONE')
        target.FieldOutputRequest(
            name=str(
                key),
            objectToCopy=source.fieldOutputRequests[
                key])


def copy_history_output_requests(
        source,
        target,
        branch):

    for key in sorted_keys(
            source.historyOutputRequests):

        set_context(
            'COPY_HISTORY_OUTPUT_REQUEST',
            branch,
            'historyOutputRequests',
            str(
                key),
            'NONE')
        target.HistoryOutputRequest(
            name=str(
                key),
            objectToCopy=source.historyOutputRequests[
                key])


def print_branch_source_inventory(
        branch,
        source):

    print(
        'STAGE1_BRANCH_SOURCE_INVENTORY_BEGIN')
    print(
        'BRANCH=%s' % (
            branch))
    print(
        'SOURCE_MODEL=%s' % (
            source.name))
    print(
        'SKETCH_COUNT=%d' % (
            len(
                source.sketches)))
    print(
        'PROFILE_COUNT=%d' % (
            len(
                source.profiles)))
    print(
        'MATERIAL_COUNT=%d' % (
            len(
                source.materials)))
    print(
        'SECTION_COUNT=%d' % (
            len(
                source.sections)))
    print(
        'PART_COUNT=%d' % (
            len(
                source.parts)))
    print(
        'INSTANCE_COUNT=%d' % (
            len(
                source.rootAssembly.instances)))
    print(
        'REFERENCE_POINT_COUNT=%d' % (
            len(
                source.rootAssembly.referencePoints)))
    print(
        'ASSEMBLY_SET_COUNT=%d' % (
            len(
                source.rootAssembly.sets)))
    print(
        'ASSEMBLY_SURFACE_COUNT=%d' % (
            len(
                source.rootAssembly.surfaces)))
    print(
        'AMPLITUDE_COUNT=%d' % (
            len(
                source.amplitudes)))
    print(
        'STEP_COUNT=%d' % (
            len(
                source.steps)))
    print(
        'INTERACTION_PROPERTY_COUNT=%d' % (
            len(
                source.interactionProperties)))
    print(
        'CONSTRAINT_COUNT=%d' % (
            len(
                source.constraints)))
    print(
        'INTERACTION_COUNT=%d' % (
            len(
                source.interactions)))
    print(
        'BOUNDARY_CONDITION_COUNT=%d' % (
            len(
                source.boundaryConditions)))
    print(
        'LOAD_COUNT=%d' % (
            len(
                source.loads)))
    print(
        'FIELD_OUTPUT_REQUEST_COUNT=%d' % (
            len(
                source.fieldOutputRequests)))
    print(
        'HISTORY_OUTPUT_REQUEST_COUNT=%d' % (
            len(
                source.historyOutputRequests)))
    print(
        'STAGE1_BRANCH_SOURCE_INVENTORY_END')


def create_empty_target_model(
        target_name,
        branch):

    set_context(
        'CREATE_EMPTY_TARGET_MODEL',
        branch,
        'mdb.models',
        target_name,
        'NONE')

    target = mdb.Model(
        name=target_name,
        description=(
            MODEL_DESCRIPTION_SENTINEL),
        modelType=STANDARD_EXPLICIT)

    CREATED_TARGET_MODELS.append(
        target_name)

    return target


def build_branch(
        branch,
        source_name,
        target_name):

    source = mdb.models[
        source_name]

    print(
        'STAGE1_BRANCH_BUILD_BEGIN')
    print(
        'BRANCH=%s' % (
            branch))
    print(
        'SOURCE_MODEL=%s' % (
            source_name))
    print(
        'TARGET_MODEL=%s' % (
            target_name))

    print_branch_source_inventory(
        branch,
        source)

    source_signature = (
        model_contract_signature(
            source))

    target = create_empty_target_model(
        target_name,
        branch)

    copy_sketches(
        source,
        target,
        branch)
    copy_profiles(
        source,
        target,
        branch)
    copy_materials(
        source,
        target,
        branch)
    copy_sections(
        source,
        target,
        branch)
    copy_parts(
        source,
        target,
        branch)
    copy_assembly_instances(
        source,
        target,
        branch)
    copy_assembly_reference_points(
        source,
        target,
        branch)
    copy_assembly_sets(
        source,
        target,
        branch)
    copy_assembly_surfaces(
        source,
        target,
        branch)
    copy_amplitudes(
        source,
        target,
        branch)
    copy_steps(
        source,
        target,
        branch)
    copy_interaction_properties(
        source,
        target,
        branch)
    copy_constraints(
        source,
        target,
        branch)
    copy_interactions(
        source,
        target,
        branch)
    copy_boundary_conditions(
        source,
        target,
        branch)
    copy_loads(
        source,
        target,
        branch)
    copy_field_output_requests(
        source,
        target,
        branch)
    copy_history_output_requests(
        source,
        target,
        branch)

    set_context(
        'INTERNAL_BRANCH_POSTCONDITION',
        branch,
        'model',
        target_name,
        'NONE')

    target_signature = (
        model_contract_signature(
            target))
    signature_match = (
        target_signature ==
        source_signature)
    description_match = (
        str(
            target.description) ==
        MODEL_DESCRIPTION_SENTINEL)

    print(
        'TARGET_DESCRIPTION_MATCH=%s' % (
            yes_no(
                description_match)))
    print(
        'SOURCE_TARGET_CONTRACT_SIGNATURE_MATCH=%s' % (
            yes_no(
                signature_match)))
    print(
        'T120_USED_AS_T360_TEMPLATE=NO')
    print(
        'T360_USED_AS_T120_TEMPLATE=NO')
    print(
        'MODEL_LEVEL_OBJECTTOCOPY_USED=NO')
    print(
        'MODEL_FROM_INPUT_FILE_USED=NO')
    print(
        'KEYWORDBLOCK_SYNCH_VERSIONS_USED=NO')

    branch_pass = (
        description_match and
        signature_match)

    print(
        '%s_INTERNAL_POSTCONDITION=%s' % (
            branch,
            'PASS'
            if branch_pass
            else
            'FAIL'))
    print(
        'STAGE1_BRANCH_BUILD_END')

    if not branch_pass:
        raise Stage1NativeRebuildError(
            'BRANCH_INTERNAL_POSTCONDITION_FAILED')

    return True


def rollback_created_targets():
    print(
        'STAGE1_BUILD_ROLLBACK_BEGIN')
    rollback_pass = True

    index = (
        len(
            CREATED_TARGET_MODELS) -
        1)

    while index >= 0:
        name = (
            CREATED_TARGET_MODELS[
                index])
        present = (
            name in
            mdb.models.keys())
        sentinel_match = False

        if present:
            sentinel_match = (
                str(
                    mdb.models[
                        name].description) ==
                MODEL_DESCRIPTION_SENTINEL)

        print(
            'ROLLBACK_TARGET=%s|PRESENT=%s|'
            'SENTINEL_MATCH=%s' % (
                name,
                yes_no(
                    present),
                yes_no(
                    sentinel_match)))

        if present and sentinel_match:
            set_context(
                'ROLLBACK_DELETE_CURRENT_RUN_TARGET',
                'GLOBAL',
                'mdb.models',
                name,
                'NONE')
            del mdb.models[
                name]
            print(
                'ROLLBACK_TARGET=%s|DELETED=YES' % (
                    name))
        elif present:
            rollback_pass = False
            print(
                'ROLLBACK_TARGET=%s|DELETED=NO|'
                'REASON=SENTINEL_MISMATCH' % (
                    name))
        else:
            print(
                'ROLLBACK_TARGET=%s|DELETED=NO|'
                'REASON=ALREADY_ABSENT' % (
                    name))

        index -= 1

    all_absent = True

    for name in CREATED_TARGET_MODELS:
        if name in mdb.models.keys():
            all_absent = False

    rollback_pass = (
        rollback_pass and
        all_absent)

    print(
        'ROLLBACK_CREATED_TARGETS_ABSENT=%s' % (
            yes_no(
                all_absent)))
    print(
        'STAGE1_BUILD_ROLLBACK=%s' % (
            'PASS'
            if rollback_pass
            else
            'FAIL'))
    print(
        'STAGE1_BUILD_ROLLBACK_END')

    return rollback_pass


def print_header():
    print(
        'STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT_BEGIN')
    print(
        'SCRIPT_NAME=%s' % (
            SCRIPT_NAME))
    print(
        'SCRIPT_REVISION=%d' % (
            SCRIPT_REVISION))
    print(
        'SCRIPT_BUILD_MARKER=%s' % (
            SCRIPT_BUILD_MARKER))
    print(
        'PREVIOUS_GATE=STAGE1_BUILD_PREFLIGHT_PASS')
    print(
        'STAGE1_BUILD_PREFLIGHT_PASS=True')
    print(
        'STAGE1_BUILD_SCRIPT_GENERATION_AUTHORIZED=YES')
    print(
        'STAGE1_BUILD_SCRIPT_RUN_AUTHORIZED=YES')
    print(
        'MODEL_CREATION_AUTHORIZED=YES')
    print(
        'AUTHORIZED_TARGET_MODEL_COUNT=2')
    print(
        'AUTHORIZED_TARGET_MODEL_1=%s' % (
            T120_TARGET_MODEL))
    print(
        'AUTHORIZED_TARGET_MODEL_2=%s' % (
            T360_TARGET_MODEL))
    print(
        'MODEL_LEVEL_COPY_AUTHORIZED=NO')
    print(
        'COMPONENT_COPY_CONSTRUCTORS_AUTHORIZED=YES')
    print(
        'JOB_CREATION_AUTHORIZED=NO')
    print(
        'INPUT_FILE_WRITE_AUTHORIZED=NO')
    print(
        'JOB_SUBMISSION_AUTHORIZED=NO')
    print(
        'MDB_SAVE_AUTHORIZED=NO')
    print(
        'KEYWORDBLOCK_SYNCH_AUTHORIZED=NO')
    print(
        'FILE_WRITE_AUTHORIZED=NO')
    print(
        'ROLLBACK_MODEL_DELETE_AUTHORIZED='
        'CURRENT_RUN_EXACT_SENTINEL_TARGETS_ONLY')
    print(
        'STAGE1_FINAL_PASS=False')


def print_failure():
    print(
        'STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT_FAILED')
    print(
        'FAILED_STAGE=%s' % (
            CURRENT_STAGE))
    print(
        'FAILED_BRANCH=%s' % (
            CURRENT_BRANCH))
    print(
        'FAILED_REPOSITORY=%s' % (
            CURRENT_REPOSITORY))
    print(
        'FAILED_KEY=%s' % (
            CURRENT_KEY))
    print(
        'FAILED_PATH=%s' % (
            CURRENT_PATH))
    print(
        'ORIGINAL_TRACEBACK_BEGIN')
    traceback.print_exc()
    print(
        'ORIGINAL_TRACEBACK_END')


def main():
    before_snapshot = None

    print_header()

    try:
        validate_environment()
        validate_locked_source_chain()
        validate_native_keywordblocks()
        validate_native_inventory()

        before_snapshot = (
            capture_protected_snapshot())

        for (
                branch,
                source_name,
                target_name) in (
                    BUILD_SEQUENCE):

            build_branch(
                branch,
                source_name,
                target_name)

        after_snapshot = (
            capture_protected_snapshot())
        protected_pass = (
            compare_protected_snapshots(
                before_snapshot,
                after_snapshot))

        if not protected_pass:
            raise Stage1NativeRebuildError(
                'PROTECTED_INVARIANTS_FAILED')

        target_presence_pass = True

        for name in TARGET_MODEL_NAMES:
            present = (
                name in
                mdb.models.keys())
            sentinel_match = False

            if present:
                sentinel_match = (
                    str(
                        mdb.models[
                            name].description) ==
                    MODEL_DESCRIPTION_SENTINEL)

            print(
                'FINAL_TARGET=%s|PRESENT=%s|'
                'SENTINEL_MATCH=%s' % (
                    name,
                    yes_no(
                        present),
                    yes_no(
                        sentinel_match)))

            if not (
                    present and
                    sentinel_match):

                target_presence_pass = False

        if not target_presence_pass:
            raise Stage1NativeRebuildError(
                'FINAL_TARGET_PRESENCE_CONTRACT_FAILED')

        print(
            'STAGE1_NATIVE_OBJECT_REBUILD_'
            'SCRIPT_COMPLETED_SUCCESSFULLY')
        print(
            'STAGE1_TARGET_MODELS_CREATED=YES')
        print(
            'T120_INTERNAL_POSTCONDITION=PASS')
        print(
            'T360_INTERNAL_POSTCONDITION=PASS')
        print(
            'SOURCE_MODELS_UNCHANGED=YES')
        print(
            'JOB_NAMES_UNCHANGED=YES')
        print(
            'LOCKED_FILES_UNCHANGED=YES')
        print(
            'RESERVED_OUTPUTS_UNCHANGED=YES')
        print(
            'MDB_SAVE_ATTEMPTED=NO')
        print(
            'JOB_CREATION_ATTEMPTED=NO')
        print(
            'INPUT_FILE_WRITE_ATTEMPTED=NO')
        print(
            'JOB_SUBMISSION_ATTEMPTED=NO')
        print(
            'KEYWORDBLOCK_SYNCH_VERSIONS_ATTEMPTED=NO')
        print(
            'STAGE1_POSTBUILD_AUDIT_GENERATION_AUTHORIZED=YES')
        print(
            'STAGE1_POSTBUILD_AUDIT_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_FINAL_PASS=False')
        print(
            'STAGE1_BUILD_AUTHORIZED_NOW=False')
        print(
            'NEXT_STEP=GENERATE_STAGE1_'
            'POSTBUILD_READ_ONLY_AUDIT')
        print(
            'STAGE1_NATIVE_OBJECT_REBUILD_SCRIPT_END')
        print(
            'SCRIPT_END=NORMAL')

    except Exception:
        print_failure()

        rollback_pass = (
            rollback_created_targets())

        protected_pass = False

        if before_snapshot is not None:
            try:
                after_failure = (
                    capture_protected_snapshot())
                protected_pass = (
                    compare_protected_snapshots(
                        before_snapshot,
                        after_failure))
            except Exception:
                protected_pass = False

        print(
            'ROLLBACK_AFTER_FAILURE=%s' % (
                'PASS'
                if rollback_pass
                else
                'FAIL'))
        print(
            'PROTECTED_INVARIANTS_AFTER_FAILURE=%s' % (
                'PASS'
                if protected_pass
                else
                'NOT_PROVEN'))
        print(
            'STAGE1_BUILD_RESULT=FAILED_SAFE')
        print(
            'STAGE1_POSTBUILD_AUDIT_GENERATION_AUTHORIZED=NO')
        print(
            'STAGE1_POSTBUILD_AUDIT_RUN_AUTHORIZED=NO')
        print(
            'STAGE1_FINAL_PASS=False')
        print(
            'STAGE1_BUILD_AUTHORIZED_NOW=False')

        if (
                rollback_pass and
                protected_pass):

            print(
                'SCRIPT_END=NORMAL_AFTER_'
                'FAILED_SAFE_ROLLBACK')
        else:
            print(
                'SCRIPT_END=NORMAL_AFTER_FAILURE_'
                'WITH_PARTIAL_SAFETY_EVALUATION')


main()
