from uuid import UUID
import datetime
from typing import Any

from db.utils.db_utils import *
from db.src.models import ___object_name___
import db.src.___table_name___ as db


# region Test Get Methods

def test_get_one____singular___(one____singular___):
    result = db.get____table_name___(
        {"___pk___": one____singular___.___pk___})[0]
    assert result == one____singular___, "Failed to get one ___table_name___"


def test_get_all____table_name___(one____singular___):
    result = db.get_all____table_name___()[0]
    assert result == one____singular___, "Failed to get all ___table_name___"

# endregion

# region Test Create Methods

def test_create____table_name___(___dependencies___):
    new____singular___ = {
        # INSERT PROTOGEN_EXAMPLE 1
    }
    result = db.create____table_name___(new____singular___)

    expected = ___object_name___(
        exec_get_one("SELECT * FROM ___table_name___"))

    assert expected, "Failed to create ___singular___"
    assert expected == result, "Failed to create ___singular___"

# endregion

# region Test Update Methods

def test_update____table_name___(one____singular___):
    updated____singular___ = {
        # INSERT PROTOGEN_EXAMPLE 2
    }
    expected = db.update____table_name___(
        one____singular___.___pk___, updated____singular___.__dict__)

    result = ___object_name___(exec_get_one("SELECT * FROM ___table_name___"))

    assert expected == result, "Failed to update ___singular___"

# endregion

# region Test Delete Methods

def test_delete____table_name___(one____singular___):
    db.delete____table_name___(one____singular___.___pk___)

    result, = exec_get_one("SELECT COUNT(*) FROM ___table_name___")

    assert result == 0, "Failed to delete ___singular___"

# endregion

# region Test Utility Methods

def test_get____singular____required_fields():
    # Lightweight test to check the output of `get____singular____required_fields`
    result = db.get____singular____required_fields()

    assert type(result) == list, "Failed to list required fields"

# endregion
