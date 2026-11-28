from uuid import UUID
import datetime
from typing import Any

# BEGIN PROTOGEN_ALL

class ___object_name___:
    # BEGIN PROTOGEN_COLS
    ___col___: ___col_py_type___
    # END PROTOGEN_COLS

    def __init__(self,  args):
        # BEGIN PROTOGEN_COLS
        self.___col___, \
        # END PROTOGEN_COLS
        = args

    def __eq__(self, other):
        if type(other) != ___object_name___:
            return False
        return (
            # BEGIN PROTOGEN_COLS
            self.___col___ == other.___col___ and
            # END PROTOGEN_COLS
            True
        )
# END PROTOGEN_ALL
