class ParseException(Exception):
    def __init__(msg: str, filepath: str = "", line_number: str | int = 0):
        super(f"{msg} in {filepath}: line {line_number}")
