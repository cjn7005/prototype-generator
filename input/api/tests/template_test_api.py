from uuid import UUID
import datetime
from typing import Any

from api.utils.test_utils import *


BASE = "http://localhost:5000/___table_name___/"

# region Test Get Methods

def test_get____table_name___(one____singular___):
    result = get_rest_call(BASE)[0]

    assert result.get("___pk___"), "Failed to get all ___table_name___"


def test_get_one____singular___(one____singular___):
    result = get_rest_call(BASE+str(one____singular___.___pk___))[0]

    assert result.get("___pk___"), "Failed to get one ___singular___"

# endregion

# region Test Post Methods

def test_post____table_name___(___dependencies___):
    new____singular___ = {
        # INSERT PROTOGEN_EXAMPLE 1
    }

    result = post_rest_call(BASE, json=new____singular___, expected_code=201)

    assert result.get("___pk___"), "Failed to post ___singular___"

# endregion

# region Test Put Methods

def test_put____table_name___(one____singular___):
    updated____singular___ = {
        # INSERT PROTOGEN_EXAMPLE 2
    }

    result = put_rest_call(BASE+str(one____singular___.___pk___),
                           params=updated____singular___.__dict__)

    assert result.get("___pk___"), "Failed to put ___singular___"

# endregion

# region Test Delete Methods

def test_delete____table_name___(one____singular___):
    result = delete_rest_call(BASE+str(one____singular___.___pk___))

    assert len(get_rest_call(BASE)) == 0
    assert result.get("___pk___"), "Failed to delete ___singular___"

# endregion

# region Test Utility Methods

def test_get____singular____required_fields():
    # Lightweight test to check the output of `get____singular____required_fields_api`
    result = get_rest_call(BASE+"admin/required")

    assert type(result) == list, "Failed to list required fields"

# endregion
