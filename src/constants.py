from enum import StrEnum


class PlaceholderKeys(StrEnum):
    TABLE_NAME = "___table_name___"
    """The name of the table. Requires: main_loop"""

    SINGULAR = "___singular___"
    """The singularized name of the table. Requires: main_loop"""

    OBJECT_NAME = "___object_name___"
    """The PascalCased singularized name of the table. Requires: main_loop"""

    DISPLAY_NAME = "___display_name___"
    """The capitalized and spaced name of the table. Requires: main_loop"""

    PK = "___pk___"
    """The primary key identifier. Requires: main_loop"""

    DEPENDENCIES = "___dependencies___"
    """Pytest fixture dependencies (e.g. one_greeting). Requires: main_loop"""

    COLUMN = "___col___"
    """The name of the current iterated column. Requires: main_loop, column_loop"""

    COLUMN_NAME = "___col_name___"
    """The display name of the current iterated column. Requires: main_loop, column_loop"""

    COLUMN_TYPE = "___col_py_type___"
    """The Python type of the current iterated column. Requires: main_loop, column_loop"""

