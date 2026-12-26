"""tiferet_h5 Utils H5 Tests"""

# *** imports

# ** core
import inspect
import os
from pathlib import Path
from typing import Any, ClassVar, Dict

# ** infra
import numpy as np
import pytest
import tables
from pydantic import Field

# ** app
from tiferet.interfaces import ServiceError

from ...mappers.core import TableObject
from .. import h5 as const
from ..h5 import H5Client

# *** constants

# ** constant: h5_extensions
H5_EXTENSIONS = ['.h5', '.hdf5']


# *** classes

# ** class: sample_table_object
class SampleTableObject(TableObject):
    '''Minimal TableObject for H5Client integration tests.'''

    # * attribute: name
    name: str = Field(default='', description='Name.')

    # * attribute: value
    value: float = Field(default=0.0, description='Numeric value.')

    # * attribute: _H5_TYPES
    _H5_TYPES: ClassVar[Dict[str, Any]] = {
        'name':  tables.StringCol(128),
        'value': tables.Float64Col(),
    }


# *** fixtures

# ** fixture: h5_path
@pytest.fixture
def h5_path(tmp_path: Path) -> Path:
    '''
    Return a path to a temporary HDF5 file (does not yet exist).
    '''
    return tmp_path / 'test.h5'


# ** fixture: existing_h5
@pytest.fixture
def existing_h5(h5_path: Path) -> Path:
    '''
    Create a minimal HDF5 file and return its path.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_group('/data')
    return h5_path


# ** fixture: h5_with_table
@pytest.fixture
def h5_with_table(h5_path: Path) -> Path:
    '''
    Create an HDF5 file with a pre-populated table and return its path.
    '''
    with H5Client(h5_path, mode='w') as h5:
        t = h5.create_table('/items', SampleTableObject.get_description())
        SampleTableObject(name='Alpha', value=1.0).to_row(t)
        SampleTableObject(name='Beta',  value=2.0).to_row(t)
        SampleTableObject(name='Gamma', value=3.0).to_row(t)
        t.flush()
    return h5_path

# ** constant: large_table_row_count
LARGE_TABLE_ROW_COUNT = 2000

# ** fixture: h5_with_large_table
@pytest.fixture
def h5_with_large_table(h5_path: Path) -> Path:
    '''
    Create an HDF5 file with a table large enough (2000 rows) to make the
    memory/behavior distinction between read_rows() and iter_rows() -- and
    the presence/absence of an index -- observable rather than incidental.
    '''
    with H5Client(h5_path, mode='w') as h5:
        t = h5.create_table('/items', SampleTableObject.get_description())
        row = t.row
        for i in range(LARGE_TABLE_ROW_COUNT):
            row['name'] = f'item{i}'.encode('utf-8')
            row['value'] = float(i)
            row.append()
        t.flush()
    return h5_path

# *** tests

# ** test: verify_mode_valid
@pytest.mark.parametrize('mode', ['r', 'r+', 'w', 'w-', 'a'])
def test_verify_mode_valid(h5_path: Path, mode: str) -> None:
    '''
    Test that verify_mode() passes silently for all valid PyTables modes.
    '''
    client = H5Client(h5_path, mode=mode)
    client.verify_mode()  # must not raise


# ** test: verify_mode_invalid
def test_verify_mode_invalid(h5_path: Path) -> None:
    '''
    Test that verify_mode() raises H5_INVALID_MODE for an unrecognised mode.
    '''
    client = H5Client(h5_path, mode='x')
    with pytest.raises(ServiceError) as exc_info:
        client.verify_mode()

    assert exc_info.value.error_code == const.H5_INVALID_MODE_ID


# ** test: verify_file_read_not_found
def test_verify_file_read_not_found(tmp_path: Path) -> None:
    '''
    Test that verify_file() raises H5_FILE_NOT_FOUND when the file is absent in read mode.
    '''
    missing = tmp_path / 'missing.h5'
    with pytest.raises(ServiceError) as exc_info:
        H5Client.verify_file(missing, mode='r')

    assert exc_info.value.error_code == const.H5_FILE_NOT_FOUND_ID


# ** test: verify_file_read_wrong_extension
def test_verify_file_read_wrong_extension(tmp_path: Path) -> None:
    '''
    Test that verify_file() raises H5_INVALID_FILE when the extension is not .h5/.hdf5.
    '''
    bad_ext = tmp_path / 'data.yaml'
    bad_ext.touch()
    with pytest.raises(ServiceError) as exc_info:
        H5Client.verify_file(bad_ext, mode='r')

    assert exc_info.value.error_code == const.H5_INVALID_FILE_ID


# ** test: verify_file_write_parent_missing
def test_verify_file_write_parent_missing(tmp_path: Path) -> None:
    '''
    Test that verify_file() raises H5_FILE_NOT_FOUND when the parent dir is absent.
    '''
    nested = tmp_path / 'nonexistent_dir' / 'data.h5'
    with pytest.raises(ServiceError) as exc_info:
        H5Client.verify_file(nested, mode='w')

    assert exc_info.value.error_code == const.H5_FILE_NOT_FOUND_ID


# ** test: open_file_creates_file
def test_open_file_creates_file(h5_path: Path) -> None:
    '''
    Test that open_file() in append mode creates the HDF5 file if absent.
    '''
    client = H5Client(h5_path, mode='a')
    client.open_file()

    assert client.h5file is not None
    assert h5_path.exists()

    client.close_file()


# ** test: close_file_resets_handle
def test_close_file_resets_handle(h5_path: Path) -> None:
    '''
    Test that close_file() sets h5file back to None.
    '''
    client = H5Client(h5_path, mode='a')
    client.open_file()
    client.close_file()

    assert client.h5file is None


# ** test: context_manager_opens_and_closes
def test_context_manager_opens_and_closes(h5_path: Path) -> None:
    '''
    Test that the context manager opens the file on entry and closes it on exit.
    '''
    with H5Client(h5_path, mode='w') as h5:
        assert h5.h5file is not None

    assert h5.h5file is None


# ** test: open_file_already_open
def test_open_file_already_open(h5_path: Path) -> None:
    '''
    Test that opening an already-open client raises H5_FILE_ALREADY_OPEN.
    '''
    client = H5Client(h5_path, mode='a')
    client.open_file()
    with pytest.raises(ServiceError) as exc_info:
        client.open_file()

    assert exc_info.value.error_code == const.H5_FILE_ALREADY_OPEN_ID
    client.close_file()


# ** test: operation_before_open_raises
def test_operation_before_open_raises(h5_path: Path) -> None:
    '''
    Test that calling node_exists() before open_file() raises H5_CONN_NOT_INITIALIZED.
    '''
    client = H5Client(h5_path, mode='a')
    with pytest.raises(ServiceError) as exc_info:
        client.node_exists('/')

    assert exc_info.value.error_code == const.H5_CONN_NOT_INITIALIZED_ID


# ** test: node_exists_true
def test_node_exists_true(existing_h5: Path) -> None:
    '''
    Test that node_exists() returns True for an existing node path.
    '''
    with H5Client(existing_h5, mode='r') as h5:
        assert h5.node_exists('/data') is True


# ** test: node_exists_false
def test_node_exists_false(existing_h5: Path) -> None:
    '''
    Test that node_exists() returns False for a non-existent path.
    '''
    with H5Client(existing_h5, mode='r') as h5:
        assert h5.node_exists('/does_not_exist') is False


# ** test: create_group
def test_create_group(h5_path: Path) -> None:
    '''
    Test that create_group() creates a navigable group node.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_group('/features')
        assert h5.node_exists('/features') is True


# ** test: create_group_nested
def test_create_group_nested(h5_path: Path) -> None:
    '''
    Test that create_group() creates intermediate parent groups automatically.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_group('/features/calc')
        assert h5.node_exists('/features/calc') is True


# ** test: get_group_found
def test_get_group_found(existing_h5: Path) -> None:
    '''
    Test that get_group() returns the group object for an existing path.
    '''
    with H5Client(existing_h5, mode='r') as h5:
        group = h5.get_group('/data')
        assert group is not None


# ** test: get_group_not_found
def test_get_group_not_found(existing_h5: Path) -> None:
    '''
    Test that get_group() raises H5_NODE_NOT_FOUND for a missing path.
    '''
    with H5Client(existing_h5, mode='r') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.get_group('/does_not_exist')

    assert exc_info.value.error_code == const.H5_NODE_NOT_FOUND_ID


# ** test: create_table
def test_create_table(h5_path: Path) -> None:
    '''
    Test that create_table() creates a table node with the given schema.
    '''
    with H5Client(h5_path, mode='w') as h5:
        t = h5.create_table('/items', SampleTableObject.get_description())
        assert t is not None
        assert set(t.colnames) == {'name', 'value'}


# ** test: get_or_create_table_creates
def test_get_or_create_table_creates(h5_path: Path) -> None:
    '''
    Test that get_or_create_table() creates the table when the node does not exist.
    '''
    with H5Client(h5_path, mode='w') as h5:
        t = h5.get_or_create_table('/items', SampleTableObject.get_description())
        assert t is not None
        assert h5.node_exists('/items') is True


# ** test: get_or_create_table_gets_existing
def test_get_or_create_table_gets_existing(h5_with_table: Path) -> None:
    '''
    Test that get_or_create_table() returns the existing table without truncating.
    '''
    with H5Client(h5_with_table, mode='a') as h5:
        t = h5.get_or_create_table('/items', SampleTableObject.get_description())
        assert t.nrows == 3


# ** test: append_rows_and_read_all
def test_append_rows_and_read_all(h5_path: Path) -> None:
    '''
    Test that append_rows() writes rows and read_rows() returns all of them.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_table('/items', SampleTableObject.get_description())
        h5.append_rows('/items', [
            {'name': 'Alpha', 'value': 1.0},
            {'name': 'Beta',  'value': 2.0},
        ])

    with H5Client(h5_path, mode='r') as h5:
        rows = h5.read_rows('/items')

    assert len(rows) == 2
    assert rows[0]['name'] == 'Alpha'
    assert rows[1]['name'] == 'Beta'


# ** test: read_rows_sliced
def test_read_rows_sliced(h5_with_table: Path) -> None:
    '''
    Test that read_rows() with start/stop returns only the sliced subset.
    '''
    with H5Client(h5_with_table, mode='r') as h5:
        rows = h5.read_rows('/items', start=1, stop=3)

    assert len(rows) == 2
    assert rows[0]['name'] == 'Beta'
    assert rows[1]['name'] == 'Gamma'


# ** test: read_rows_condition
def test_read_rows_condition(h5_with_table: Path) -> None:
    '''
    Test that read_rows() with a condition string filters correctly.
    '''
    with H5Client(h5_with_table, mode='r') as h5:
        rows = h5.read_rows('/items', condition='value > 1.5')

    assert len(rows) == 2
    names = {r['name'] for r in rows}
    assert names == {'Beta', 'Gamma'}


# ** test: query
def test_query(h5_with_table: Path) -> None:
    '''
    Test that query() returns only rows matching the condition string.
    '''
    with H5Client(h5_with_table, mode='r') as h5:
        rows = h5.query('/items', 'name == b"Alpha"')

    assert len(rows) == 1
    assert rows[0]['name'] == 'Alpha'


# ** test: remove_rows
def test_remove_rows(h5_with_table: Path) -> None:
    '''
    Test that remove_rows() deletes matching rows and returns the count.
    '''
    with H5Client(h5_with_table, mode='a') as h5:
        removed = h5.remove_rows('/items', 'value < 2.5')

    assert removed == 2

    with H5Client(h5_with_table, mode='r') as h5:
        rows = h5.read_rows('/items')

    assert len(rows) == 1
    assert rows[0]['name'] == 'Gamma'


# ** test: create_and_get_array
def test_create_and_get_array(h5_path: Path) -> None:
    '''
    Test that create_array() stores data and get_array() retrieves it.
    '''
    data = np.array([1.0, 2.0, 3.0])
    with H5Client(h5_path, mode='w') as h5:
        h5.create_group('/measurements')
        h5.create_array('/measurements/temps', data, title='Temperatures')

    with H5Client(h5_path, mode='r') as h5:
        arr = h5.get_array('/measurements/temps')
        result = arr.read()

    np.testing.assert_array_equal(result, data)


# ** test: set_and_get_node_attr
def test_set_and_get_node_attr(h5_path: Path) -> None:
    '''
    Test that set_node_attr() stores a value and get_node_attr() returns it as a Python native.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_group('/catalog')
        h5.set_node_attr('/catalog', 'schema_ver', '1.0')

    with H5Client(h5_path, mode='r') as h5:
        val = h5.get_node_attr('/catalog', 'schema_ver')

    assert val == '1.0'
    assert isinstance(val, str)


# ** test: get_node_attrs_excludes_system_attrs
def test_get_node_attrs_excludes_system_attrs(h5_path: Path) -> None:
    '''
    Test that get_node_attrs() returns only user-defined attributes, excluding
    HDF5/PyTables system attributes such as CLASS, TITLE, and VERSION.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_group('/catalog', title='Catalog Group')
        h5.set_node_attr('/catalog', 'schema_ver', '1.0')
        h5.set_node_attr('/catalog', 'owner', 'test')

    with H5Client(h5_path, mode='r') as h5:
        attrs = h5.get_node_attrs('/catalog')

    assert 'schema_ver' in attrs
    assert 'owner' in attrs
    assert 'CLASS' not in attrs
    assert 'TITLE' not in attrs
    assert 'VERSION' not in attrs


# ** test: get_node_attrs_normalizes_numpy
def test_get_node_attrs_normalizes_numpy(h5_path: Path) -> None:
    '''
    Test that get_node_attrs() converts numpy scalar attribute values to Python natives.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_group('/data')
        node = h5.h5file.get_node('/data')
        node._v_attrs['count'] = np.int64(42)

    with H5Client(h5_path, mode='r') as h5:
        attrs = h5.get_node_attrs('/data')

    assert attrs['count'] == 42
    assert isinstance(attrs['count'], int)


# ** test: get_node_attr_not_found
def test_get_node_attr_not_found(existing_h5: Path) -> None:
    '''
    Test that get_group() raises H5_NODE_NOT_FOUND for a missing node.
    '''
    with H5Client(existing_h5, mode='r') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.get_node_attrs('/missing')

    assert exc_info.value.error_code == const.H5_NODE_NOT_FOUND_ID


# ** test: flush_does_not_close
def test_flush_does_not_close(h5_path: Path) -> None:
    '''
    Test that flush() does not close the file handle.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.flush()
        assert h5.h5file is not None


# ** test: create_group_duplicate_raises
def test_create_group_duplicate_raises(h5_path: Path) -> None:
    '''
    Test that creating a group that already exists raises H5_GROUP_CREATE_FAILED
    with the underlying PyTables NodeError chained as the cause.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_group('/features')
        with pytest.raises(ServiceError) as exc_info:
            h5.create_group('/features')

    assert exc_info.value.error_code == const.H5_GROUP_CREATE_FAILED_ID
    assert isinstance(exc_info.value.__cause__, tables.NodeError)


# ** test: create_table_failure_preserves_cause
def test_create_table_failure_preserves_cause(h5_path: Path) -> None:
    '''
    Test that a table creation failure raises H5_TABLE_CREATE_FAILED with the
    original PyTables exception preserved as the ServiceError's cause.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_table('/items', SampleTableObject.get_description())
        with pytest.raises(ServiceError) as exc_info:
            h5.create_table('/items', SampleTableObject.get_description())

    assert exc_info.value.error_code == const.H5_TABLE_CREATE_FAILED_ID
    assert isinstance(exc_info.value.__cause__, tables.NodeError)


# ** test: read_rows_invalid_condition_raises_query_failed
def test_read_rows_invalid_condition_raises_query_failed(h5_with_table: Path) -> None:
    '''
    Test that an unparseable condition string raises H5_QUERY_FAILED rather
    than leaking a raw SyntaxError, with the SyntaxError chained as the cause.
    '''
    with H5Client(h5_with_table, mode='r') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.read_rows('/items', condition='value >>> 1')

    assert exc_info.value.error_code == const.H5_QUERY_FAILED_ID
    assert isinstance(exc_info.value.__cause__, SyntaxError)


# ** test: append_rows_unknown_column_raises_write_failed
def test_append_rows_unknown_column_raises_write_failed(h5_path: Path) -> None:
    '''
    Test that appending a row with an unknown column name raises H5_WRITE_FAILED
    rather than leaking a raw KeyError, with the KeyError chained as the cause.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_table('/items', SampleTableObject.get_description())
        with pytest.raises(ServiceError) as exc_info:
            h5.append_rows('/items', [{'not_a_column': 'x'}])

    assert exc_info.value.error_code == const.H5_WRITE_FAILED_ID
    assert isinstance(exc_info.value.__cause__, KeyError)

# ** test: create_table_auto_creates_parents
def test_create_table_auto_creates_parents(h5_path: Path) -> None:
    '''
    Test that create_table() (via get_or_create_table()) auto-creates missing
    multi-level intermediate parent groups rather than failing, closing the
    gap in backlog issue #18's original AC #4 test coverage (the functional
    fix already ships via _ensure_parent_groups(); only this test was missing).
    '''
    with H5Client(h5_path, mode='w') as h5:
        t = h5.get_or_create_table('/a/b/c', SampleTableObject.get_description())

        assert t is not None
        assert h5.node_exists('/a') is True
        assert h5.node_exists('/a/b') is True
        assert h5.node_exists('/a/b/c') is True

# ** test: assert_schema_pass
def test_assert_schema_pass(h5_with_table: Path) -> None:
    '''
    Test that assert_schema() does not raise when the table's live columns
    match the table_cls's declared _H5_TYPES.
    '''
    with H5Client(h5_with_table, mode='r') as h5:
        h5.assert_schema('/items', SampleTableObject)  # must not raise

# ** test: assert_schema_column_mismatch_raises
def test_assert_schema_column_mismatch_raises(h5_with_table: Path) -> None:
    '''
    Test that assert_schema() raises H5_SCHEMA_MISMATCH when the table_cls's
    declared columns no longer match the live table, with the mismatch
    descriptions attached to the raised ServiceError.
    '''
    class DriftedTableObject(TableObject):
        name: str = Field(default='')
        _H5_TYPES: ClassVar[Dict[str, Any]] = {
            'name': tables.StringCol(128),
        }

    with H5Client(h5_with_table, mode='r') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.assert_schema('/items', DriftedTableObject)

    assert exc_info.value.error_code == const.H5_SCHEMA_MISMATCH_ID
    assert any('value' in m for m in exc_info.value.kwargs['mismatches'])

# ** test: assert_schema_version_mismatch_raises
def test_assert_schema_version_mismatch_raises(h5_path: Path) -> None:
    '''
    Test that assert_schema() raises H5_SCHEMA_MISMATCH on a stale stored
    schema_version attribute even when the live columns still match.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_table('/items', SampleTableObject.get_description())
        h5.set_node_attr('/items', 'schema_version', 'stale-fingerprint')

    with H5Client(h5_path, mode='r') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.assert_schema('/items', SampleTableObject)

    assert exc_info.value.error_code == const.H5_SCHEMA_MISMATCH_ID
    assert any('version' in m for m in exc_info.value.kwargs['mismatches'])

# ** test: assert_schema_version_match_passes
def test_assert_schema_version_match_passes(h5_path: Path) -> None:
    '''
    Test that assert_schema() does not raise when the stored schema_version
    attribute matches the table_cls's current fingerprint.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_table('/items', SampleTableObject.get_description())
        h5.set_node_attr('/items', 'schema_version', SampleTableObject.schema_fingerprint())

    with H5Client(h5_path, mode='r') as h5:
        h5.assert_schema('/items', SampleTableObject)  # must not raise

# ** test: assert_schema_check_version_false_skips_version
def test_assert_schema_check_version_false_skips_version(h5_path: Path) -> None:
    '''
    Test that assert_schema(check_version=False) ignores a stale stored
    schema_version attribute and only checks column-level drift.
    '''
    with H5Client(h5_path, mode='w') as h5:
        h5.create_table('/items', SampleTableObject.get_description())
        h5.set_node_attr('/items', 'schema_version', 'stale-fingerprint')

    with H5Client(h5_path, mode='r') as h5:
        h5.assert_schema('/items', SampleTableObject, check_version=False)  # must not raise

# ** test: iter_rows_returns_generator
def test_iter_rows_returns_generator(h5_with_large_table: Path) -> None:
    '''
    Test that iter_rows() returns a true generator rather than a list,
    proving it does not eagerly materialize the result set the way
    read_rows() does.
    '''
    with H5Client(h5_with_large_table, mode='r') as h5:
        result = h5.iter_rows('/items')
        assert inspect.isgenerator(result)

        # A generator can yield one row without exhausting the rest.
        first = next(result)
        assert first['name'] == 'item0'

# ** test: iter_rows_matches_read_rows
def test_iter_rows_matches_read_rows(h5_with_large_table: Path) -> None:
    '''
    Test that iter_rows() yields exactly the same rows, in the same order,
    as the eager read_rows() over a large table.
    '''
    with H5Client(h5_with_large_table, mode='r') as h5:
        streamed = list(h5.iter_rows('/items'))
        materialized = h5.read_rows('/items')

    assert streamed == materialized
    assert len(streamed) == LARGE_TABLE_ROW_COUNT

# ** test: iter_rows_sliced
def test_iter_rows_sliced(h5_with_table: Path) -> None:
    '''
    Test that iter_rows() with start/stop streams only the sliced subset.
    '''
    with H5Client(h5_with_table, mode='r') as h5:
        rows = list(h5.iter_rows('/items', start=1, stop=3))

    assert len(rows) == 2
    assert rows[0]['name'] == 'Beta'
    assert rows[1]['name'] == 'Gamma'

# ** test: iter_rows_condition
def test_iter_rows_condition(h5_with_large_table: Path) -> None:
    '''
    Test that iter_rows() with a condition string streams only matching rows.
    '''
    with H5Client(h5_with_large_table, mode='r') as h5:
        rows = list(h5.iter_rows('/items', condition='value >= 1998'))

    assert len(rows) == 2
    assert {r['name'] for r in rows} == {'item1998', 'item1999'}

# ** test: iter_query
def test_iter_query(h5_with_table: Path) -> None:
    '''
    Test that iter_query() streams only rows matching the condition string.
    '''
    with H5Client(h5_with_table, mode='r') as h5:
        rows = list(h5.iter_query('/items', 'name == b"Alpha"'))

    assert len(rows) == 1
    assert rows[0]['name'] == 'Alpha'

# ** test: iter_rows_node_not_found_raises_immediately
def test_iter_rows_node_not_found_raises_immediately(existing_h5: Path) -> None:
    '''
    Test that iter_rows() raises H5_NODE_NOT_FOUND synchronously on the call
    itself (fail-fast), not deferred until the generator is first iterated.
    '''
    with H5Client(existing_h5, mode='r') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.iter_rows('/does_not_exist')

    assert exc_info.value.error_code == const.H5_NODE_NOT_FOUND_ID

# ** test: iter_rows_invalid_condition_raises_immediately
def test_iter_rows_invalid_condition_raises_immediately(h5_with_table: Path) -> None:
    '''
    Test that iter_rows() raises H5_QUERY_FAILED synchronously for an
    unparseable condition string, chaining the SyntaxError as cause.
    '''
    with H5Client(h5_with_table, mode='r') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.iter_rows('/items', condition='value >>> 1')

    assert exc_info.value.error_code == const.H5_QUERY_FAILED_ID
    assert isinstance(exc_info.value.__cause__, SyntaxError)

# ** test: create_index_and_is_indexed
def test_create_index_and_is_indexed(h5_with_large_table: Path) -> None:
    '''
    Test that is_indexed() reflects the column's state before and after
    create_index() is called.
    '''
    with H5Client(h5_with_large_table, mode='a') as h5:
        assert h5.is_indexed('/items', 'value') is False
        h5.create_index('/items', 'value')
        assert h5.is_indexed('/items', 'value') is True

# ** test: create_index_unknown_column_raises
def test_create_index_unknown_column_raises(h5_with_table: Path) -> None:
    '''
    Test that create_index() raises H5_INDEX_FAILED for an unknown column name.
    '''
    with H5Client(h5_with_table, mode='a') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.create_index('/items', 'bogus')

    assert exc_info.value.error_code == const.H5_INDEX_FAILED_ID
    assert isinstance(exc_info.value.__cause__, AttributeError)

# ** test: create_index_already_indexed_raises
def test_create_index_already_indexed_raises(h5_with_large_table: Path) -> None:
    '''
    Test that create_index() raises H5_INDEX_FAILED when the column already
    has an index, chaining PyTables' own ValueError as cause.
    '''
    with H5Client(h5_with_large_table, mode='a') as h5:
        h5.create_index('/items', 'value')
        with pytest.raises(ServiceError) as exc_info:
            h5.create_index('/items', 'value')

    assert exc_info.value.error_code == const.H5_INDEX_FAILED_ID
    assert isinstance(exc_info.value.__cause__, ValueError)

# ** test: query_returns_correct_results_on_indexed_column
def test_query_returns_correct_results_on_indexed_column(h5_with_large_table: Path) -> None:
    '''
    Test that query() against an indexed column still returns correct
    results -- index use by the PyTables condition evaluator is transparent
    to callers, so behavior (not internal plan) is what tiferet-h5 verifies.
    '''
    with H5Client(h5_with_large_table, mode='a') as h5:
        h5.create_index('/items', 'value')
        rows = h5.query('/items', 'value >= 1997')

    assert len(rows) == 3
    assert {r['name'] for r in rows} == {'item1997', 'item1998', 'item1999'}

# ** test: reindex_specific_column
def test_reindex_specific_column(h5_with_large_table: Path) -> None:
    '''
    Test that reindex() with an explicit column recomputes that column's
    index without raising, after additional rows are appended.
    '''
    with H5Client(h5_with_large_table, mode='a') as h5:
        h5.create_index('/items', 'value')
        h5.append_rows('/items', [{'name': 'extra', 'value': 9999.0}])
        h5.reindex('/items', column='value')

        rows = h5.query('/items', 'value == 9999.0')

    assert len(rows) == 1
    assert rows[0]['name'] == 'extra'

# ** test: reindex_not_indexed_column_raises
def test_reindex_not_indexed_column_raises(h5_with_table: Path) -> None:
    '''
    Test that reindex() raises H5_INDEX_FAILED for a column that has never
    been indexed, rather than silently no-oping the way PyTables' own
    Column.reindex() does.
    '''
    with H5Client(h5_with_table, mode='a') as h5:
        with pytest.raises(ServiceError) as exc_info:
            h5.reindex('/items', column='value')

    assert exc_info.value.error_code == const.H5_INDEX_FAILED_ID

# ** test: reindex_all_columns_when_column_none
def test_reindex_all_columns_when_column_none(h5_with_large_table: Path) -> None:
    '''
    Test that reindex() with no column argument recomputes every currently
    indexed column on the table without raising.
    '''
    with H5Client(h5_with_large_table, mode='a') as h5:
        h5.create_index('/items', 'name')
        h5.create_index('/items', 'value')
        h5.reindex('/items')  # must not raise

        assert h5.is_indexed('/items', 'name') is True
        assert h5.is_indexed('/items', 'value') is True

# ** test: reindex_no_indexed_columns_is_a_noop
def test_reindex_no_indexed_columns_is_a_noop(h5_with_table: Path) -> None:
    '''
    Test that reindex() with no column argument and no existing indexes
    on the table does not raise.
    '''
    with H5Client(h5_with_table, mode='a') as h5:
        h5.reindex('/items')  # must not raise

# ** constant: compressible_row_count
COMPRESSIBLE_ROW_COUNT = 5000

# ** test: create_table_with_filters_is_smaller_on_disk
def test_create_table_with_filters_is_smaller_on_disk(tmp_path: Path) -> None:
    '''
    Test that a table created with a compressing tables.Filters instance is
    measurably smaller on disk than an equivalent uncompressed table, and
    that filters is otherwise reachable via **kwargs (backward compatible)
    but is now also a discoverable, explicit named parameter.
    '''
    uncompressed_path = tmp_path / 'uncompressed.h5'
    compressed_path = tmp_path / 'compressed.h5'

    with H5Client(uncompressed_path, mode='w') as h5:
        t = h5.create_table('/items', SampleTableObject.get_description())
        row = t.row
        for _ in range(COMPRESSIBLE_ROW_COUNT):
            row['name'] = b'x' * 128
            row['value'] = 1.0
            row.append()
        t.flush()

    with H5Client(compressed_path, mode='w') as h5:
        t = h5.create_table(
            '/items',
            SampleTableObject.get_description(),
            filters=tables.Filters(complevel=5, complib='zlib'),
        )
        row = t.row
        for _ in range(COMPRESSIBLE_ROW_COUNT):
            row['name'] = b'x' * 128
            row['value'] = 1.0
            row.append()
        t.flush()

    assert os.path.getsize(compressed_path) < os.path.getsize(uncompressed_path)

# ** test: get_or_create_table_forwards_filters_on_create
def test_get_or_create_table_forwards_filters_on_create(h5_path: Path) -> None:
    '''
    Test that get_or_create_table() forwards filters through to create_table()
    on the create path.
    '''
    with H5Client(h5_path, mode='w') as h5:
        t = h5.get_or_create_table(
            '/items',
            SampleTableObject.get_description(),
            filters=tables.Filters(complevel=5, complib='zlib'),
        )

        assert t.filters.complevel == 5

# ** test: create_array_without_filters_returns_plain_array
def test_create_array_without_filters_returns_plain_array(h5_path: Path) -> None:
    '''
    Test that create_array() without filters preserves the original
    plain-Array behavior exactly (fully backward compatible).
    '''
    with H5Client(h5_path, mode='w') as h5:
        arr = h5.create_array('/data', np.array([1.0, 2.0, 3.0]))

    assert isinstance(arr, tables.Array)
    assert not isinstance(arr, tables.CArray)

# ** test: create_array_with_filters_is_smaller_on_disk
def test_create_array_with_filters_is_smaller_on_disk(tmp_path: Path) -> None:
    '''
    Test that create_array() with filters creates a compressed CArray that is
    measurably smaller on disk than an equivalent plain, uncompressed Array,
    and that the round-tripped data is unchanged.
    '''
    data = np.ones((COMPRESSIBLE_ROW_COUNT,), dtype='float64')
    uncompressed_path = tmp_path / 'array_uncompressed.h5'
    compressed_path = tmp_path / 'array_compressed.h5'

    with H5Client(uncompressed_path, mode='w') as h5:
        h5.create_array('/data', data)

    with H5Client(compressed_path, mode='w') as h5:
        node = h5.create_array('/data', data, filters=tables.Filters(complevel=5, complib='zlib'))
        assert isinstance(node, tables.CArray)

    assert os.path.getsize(compressed_path) < os.path.getsize(uncompressed_path)

    with H5Client(compressed_path, mode='r') as h5:
        result = h5.get_array('/data').read()

    assert np.array_equal(result, data)

# ** test: compact_reduces_file_size_after_deletions
def test_compact_reduces_file_size_after_deletions(tmp_path: Path) -> None:
    '''
    Test that compact() measurably shrinks the file after a churn-heavy
    deletion sequence, and that remaining data survives the rewrite intact.

    A trailing ``/keepalive`` array is written after ``/items`` so the space
    freed by deleting most of ``/items``' rows is not at the file's tail --
    a plain HDF5 extent truncation on ``/items`` alone cannot reclaim it,
    only a full copy-and-rewrite (compact()) can, so the test actually
    exercises compaction rather than an incidental truncation side effect.
    '''
    path = tmp_path / 'churn.h5'

    with H5Client(path, mode='w') as h5:
        t = h5.create_table('/items', SampleTableObject.get_description())
        row = t.row
        for i in range(LARGE_TABLE_ROW_COUNT):
            row['name'] = f'item{i}'.encode('utf-8')
            row['value'] = float(i)
            row.append()
        t.flush()
        h5.create_array('/keepalive', np.zeros(10))

    with H5Client(path, mode='a') as h5:
        h5.remove_rows('/items', 'value < 1900')
        post_delete_size = os.path.getsize(path)

        h5.compact()
        post_compact_size = os.path.getsize(path)

        assert post_compact_size < post_delete_size

        rows = h5.read_rows('/items')

    assert len(rows) == 100
    assert all(r['value'] >= 1900 for r in rows)

# ** test: compact_accepts_filters_to_apply_compression
def test_compact_accepts_filters_to_apply_compression(h5_with_large_table: Path) -> None:
    '''
    Test that compact() applies new compression settings during the rewrite
    when filters is given, and that the client remains usable afterward.
    '''
    with H5Client(h5_with_large_table, mode='a') as h5:
        h5.compact(filters=tables.Filters(complevel=5, complib='zlib'))

        table = h5.get_table('/items')
        assert table.filters.complevel == 5

        rows = h5.read_rows('/items')

    assert len(rows) == LARGE_TABLE_ROW_COUNT

# ** test: compact_preserves_column_index
def test_compact_preserves_column_index(h5_with_large_table: Path) -> None:
    '''
    Test that compact() preserves an existing column index across the
    rewrite. PyTables' copy_children() silently drops indexes by default
    (propindexes defaults to False) -- compact() must pass propindexes=True
    explicitly, or a caller's create_index() would be invisibly undone by a
    routine maintenance call.
    '''
    with H5Client(h5_with_large_table, mode='a') as h5:
        h5.create_index('/items', 'value')
        assert h5.is_indexed('/items', 'value') is True

        h5.compact()

        assert h5.is_indexed('/items', 'value') is True

# ** test: compact_not_open_raises
def test_compact_not_open_raises(h5_path: Path) -> None:
    '''
    Test that compact() raises H5_CONN_NOT_INITIALIZED when called on a
    client whose file has not been opened.
    '''
    client = H5Client(h5_path, mode='a')
    with pytest.raises(ServiceError) as exc_info:
        client.compact()

    assert exc_info.value.error_code == const.H5_CONN_NOT_INITIALIZED_ID

# ** test: compact_copy_failure_raises
def test_compact_copy_failure_raises(h5_with_table: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    '''
    Test that compact() raises H5_COMPACT_FAILED, with the original PyTables
    exception chained as cause, when the underlying copy_children() call fails.
    '''
    with H5Client(h5_with_table, mode='a') as h5:
        def fail_copy(*args, **kwargs):
            raise tables.HDF5ExtError('boom')

        # Undo the instance patch before the context manager closes the File.
        # File.close() clears the instance __dict__, and pytest 9 raises on
        # teardown if the patched attribute is already gone.
        with monkeypatch.context() as scoped:
            scoped.setattr(h5.h5file, 'copy_children', fail_copy)

            with pytest.raises(ServiceError) as exc_info:
                h5.compact()

    assert exc_info.value.error_code == const.H5_COMPACT_FAILED_ID
    assert isinstance(exc_info.value.__cause__, tables.HDF5ExtError)

# ** test: compact_replace_failure_raises
def test_compact_replace_failure_raises(h5_with_table: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    '''
    Test that compact() raises H5_COMPACT_FAILED, with the original OSError
    chained as cause, when the atomic file replacement fails.
    '''
    with H5Client(h5_with_table, mode='a') as h5:
        def fail_replace(*args, **kwargs):
            raise OSError('boom')

        monkeypatch.setattr(os, 'replace', fail_replace)

        with pytest.raises(ServiceError) as exc_info:
            h5.compact()

    assert exc_info.value.error_code == const.H5_COMPACT_FAILED_ID
    assert isinstance(exc_info.value.__cause__, OSError)
