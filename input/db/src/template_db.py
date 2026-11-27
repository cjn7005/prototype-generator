from uuid import UUID
import datetime
from typing import Any

from db.utils.db_utils import *
from db.src.models import ___object_name___


# region Get Methods

def get_all____table_name___() -> list[___object_name___]:
    """
    Returns all ___table_name___ in the database

    Returns:
        list[___object_name___]: all ___table_name___ in the database
    """
    sql = "SELECT * FROM ___table_name___;"

    result = exec_get_all(sql)

    return [___object_name___(row) for row in result]


def get____table_name___(kwargs) -> list[___object_name___]:
    """
    Returns ___table_name___ with matching attributes

    ## Kwargs:
        # BEGIN PROTOGEN_COLS
        :___col___ (___col_py_type___): the ___singular___'s ___col___
        # END PROTOGEN_COLS

    Returns:
        list[___object_name___]: all ___table_name___ in the database
    """
    if not kwargs:
        return get_all____table_name___()
    sql = "SELECT * FROM ___table_name___ WHERE\n"
    for i, key in enumerate(kwargs):
        sql += f"\t{key} = %({key})s"
        sql += ",\n" if i < len(kwargs)-1 else "\n"

    result = exec_get_all(sql, kwargs)

    return [___object_name___(row) for row in result]

# endregion

# region Create Methods

def create____table_name___(kwargs) -> ___object_name___:
    """
    Creates and returns a ___singular___

    ## Kwargs:
        # BEGIN PROTOGEN_COLS
        :___col___ (___col_py_type___): the ___singular___'s ___col___
        # END PROTOGEN_COLS

    Returns:
        ___object_name___: the created ___singular___
    """
    if len(kwargs) == 0:
        return None
    sql = "INSERT INTO ___table_name___ ("
    values = "VALUES("
    for i, key in enumerate(kwargs):
        sql += key
        values += f"%({key})s"
        sql += ", " if i < len(kwargs)-1 else ") "

        values += ", " if i < len(kwargs)-1 else ")"

    sql += values
    sql += "\nRETURNING *"

    result = exec_commit_returning(sql, kwargs)[0]

    return ___object_name___(result)

# endregion

# region Update Methods

def update____table_name___(___pk___: int, kwargs) -> ___object_name___:
    """
    Updates and returns a ___singular___ from its ___pk___

    Args:
        ___pk___ (int): the ___singular___ to update

    ## Kwargs:
        # BEGIN PROTOGEN_COLS
        :___col___ (___col_py_type___): the ___singular___'s ___col___
        # END PROTOGEN_COLS

    Returns:
        ___object_name___: the updated ___singular___
    """
    kwargs = dict(kwargs)
    if len(kwargs) == 0:
        return
    sql = "UPDATE ___table_name___ SET \n"
    for i, key in enumerate(kwargs):
        sql += f"{key} = %({key})s"
        sql += ",\n" if i < len(kwargs)-1 else "\n"

    sql += "\nWHERE ___pk___ = %(___pk___)s\n"
    sql += "RETURNING *"

    kwargs["___pk___"] = ___pk___
    result = exec_commit_returning(sql, kwargs)[0]
    return ___object_name___(result)

# endregion

# region Delete Methods

def delete____table_name___(___pk___: int) -> ___object_name___:
    """
    Deletes a ___singular___ from its ___pk___

    Args:
        ___pk___ (int): the ___singular___ to delete

    Returns:
        ___object_name___: the deleted ___singular___
    """
    sql = "DELETE FROM ___table_name___ WHERE ___pk___ = %(___pk___)s RETURNING * "
    result = exec_commit_returning(sql, {"___pk___": ___pk___})[0]
    return ___object_name___(result)

# endregion

# region Utility Methods

def get____singular____required_fields() -> list[str]:
    """
    Returns a list of required fields for ___table_name___

    Returns:
        list[str]: a list of required fields for ___table_name___
    """
    sql = \
        "SELECT column_name FROM information_schema.columns\n"\
        "WHERE table_schema = \'public\'\n"\
        "\tAND column_default IS NULL\n"\
        "\tAND is_nullable = \'NO\'\n"\
        "\tAND is_identity != \'YES\'\n"\
        "\tAND table_name = \'___table_name___\'"

    result = exec_get_all(sql)
    if not result:
        return []
    result, = [list(row) for row in zip(*result)]
    return result

# endregion
