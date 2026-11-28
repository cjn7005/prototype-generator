from enum import StrEnum


class PlaceholderKeys(StrEnum):
    TABLE_NAME = "___table_name___"
    SINGULAR = "___singular___"
    OBJECT_NAME = "___object_name___"
    DISPLAY_NAME = "___display_name___"
    PK = "___pk___"
    COLUMN = "___col___"
    COLUMN_NAME = "___col_name___"
    DEPENDENCIES = "___dependencies___"
    COLUMN_TYPE = "___col_py_type___"
