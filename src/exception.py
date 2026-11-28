class ParseException(Exception):
    def __init__(self, msg: str, filepath: str = "", line_number: str | int = 0):
        super().__init__(f"{msg} in {filepath}: line {line_number}")
