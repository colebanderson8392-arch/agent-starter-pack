# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import pytest
from agent_starter_pack.cli.utils.datastores import (
    DATASTORES,
    DATASTORE_TYPES,
    get_datastore_info,
)


def test_get_datastore_info_valid():
    """Test get_datastore_info with valid datastore types."""
    for ds_type in DATASTORE_TYPES:
        info = get_datastore_info(ds_type)
        assert info == DATASTORES[ds_type]
        assert "name" in info
        assert "description" in info


def test_get_datastore_info_invalid():
    """Test get_datastore_info with an invalid datastore type."""
    with pytest.raises(ValueError, match="Invalid datastore type: invalid_type"):
        get_datastore_info("invalid_type")


def test_datastore_types_list():
    """Test that DATASTORE_TYPES matches the keys of DATASTORES."""
    assert set(DATASTORE_TYPES) == set(DATASTORES.keys())
