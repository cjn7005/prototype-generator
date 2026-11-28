import re
import json
from src.constants import PlaceholderKeys


class Model:
    table_name: str
    singular: str
    object_name: str
    display_name: str
    pk: str
    columns: list[str]
    column_names: dict[str, str]
    column_types: dict[str, str]
    dependencies: list[str]
    examples: list[dict]

    def __init__(
        self,
        table_name: str,
        singular: str,
        object_name: str,
        display_name: str,
        pk: str,
        columns: list[str],
        column_names: dict[str, str],
        column_types: dict[str, str],
        dependencies: list[str],
        examples: list[dict]
    ):
        self.table_name = table_name
        self.singular = singular
        self.object_name = object_name
        self.display_name = display_name
        self.pk = pk
        self.columns = columns
        self.column_names = column_names
        self.column_types = column_types
        self.dependencies = dependencies
        self.examples = examples

    def parse_col_lines(self, col_lines: list[str]) -> list[str]:
        result: list[str] = []
        for col in self.columns:
            for line in col_lines:
                newline = re.sub(PlaceholderKeys.COLUMN, col, line)
                newline = re.sub(PlaceholderKeys.COLUMN_NAME,
                                 self.column_names[col], newline)
                newline = re.sub(PlaceholderKeys.COLUMN_TYPE, self.column_types[col], newline)
                result.append(newline)
        return result

    def get_example(self, example_number: int, indent: str) -> list[str]:
        try:
            return indent + json.dumps(self.examples[int(example_number) - 1], indent=indent).strip("{}\n ")
        except:
            return indent + "# TODO - Add an example"

    def parse_line(self, line: str) -> str:
        for placeholder in PlaceholderKeys:
            placeholder = placeholder.value
            if (placeholder in line):
                value = self._get_value(placeholder)
                line = re.sub(placeholder, value, line)
        return line

    def _get_value(self, placeholder: str) -> str:
        match (placeholder):
            case PlaceholderKeys.TABLE_NAME:
                return self.table_name
            case PlaceholderKeys.SINGULAR:
                return self.singular
            case PlaceholderKeys.OBJECT_NAME:
                return self.object_name
            case PlaceholderKeys.DISPLAY_NAME:
                return self.display_name
            case PlaceholderKeys.PK:
                return self.pk
            case PlaceholderKeys.DEPENDENCIES:
                return self._make_dependencies()

    def _make_dependencies(self) -> str:
        return ", ".join(map(lambda dependency: f"one_{dependency}", self.dependencies))
    
    def __str__(self) -> str:
        return json.dumps(self.__dict__)
    
    def __repr__(self) -> str:
        return f"Model({self.__str__()})"
