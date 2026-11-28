from uuid import UUID
import datetime
from typing import Any
import pytest

from db.utils import db_utils


@pytest.fixture(scope="function", autouse=True)
def reset_database():
    sql = "DROP TABLE IF EXISTS\n" \
        # BEGIN PROTOGEN_ALL
    	"\t___table_name___,\n" \
        # END PROTOGEN_ALL
    	"\tnonexistant_table\nCASCADE;"

    db_utils.exec_commit(sql)

    # BEGIN PROTOGEN_ALL
    db_utils.exec_sql_file("schema/___table_name___.sql")
    # END PROTOGEN_ALL

# BEGIN PROTOGEN_ALL

from db.src.___table_name____db import create____table_name___
@pytest.fixture(scope="function")
def one____singular___(___dependencies___):
    new____singular___ = {
        # INSERT PROTOGEN_EXAMPLE 1
    }

    return create____table_name___(new____singular___)

# END PROTOGEN_ALL
