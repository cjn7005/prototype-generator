import os
import re
import sqlglot
import json
from src.model import Model
from src.exception import *

COMMAND_PATTERN = (
    r"(?P<indent>\s*)(?:#|/{2}|/\*)\s*"
    r"(?P<type>BEGIN|INSERT|END)\s+"
    r"PROTOGEN_(?P<command>[^\s]+)"
    r"(?:\s*(?P<example_number>\d+))?"
)


def parse_file(
    filepath: str, models: list[Model], new_file_for_each_model: bool = False
) -> list[list[str]]:
    in_main_loop: bool = new_file_for_each_model
    table_lines: list[str] = []
    new_file_content: list[str] = []
    result: list[list[str]] = []

    line_number: int = 0
    with open(filepath) as file:
        while line := file.readline():
            line_number += 1

            # Check for beginning of custom command
            if (not in_main_loop) and (mtch := re.match(COMMAND_PATTERN, line)):
                command = mtch.group("command")
                typ = mtch.group("type")

                if typ == "BEGIN" and command == "ALL":
                    if in_main_loop:
                        raise ParseException(
                            "Duplicate main loop", filepath, line_number)
                    in_main_loop = True

                else:
                    raise ParseException(
                        "Unexpected command outside of main loop", filepath, line_number)

            # Check for end of custom command
            elif (
                (in_main_loop)
                and (mtch := re.match(COMMAND_PATTERN, line))
                and (mtch.group("type") == "END")
                and (mtch.group("command") == "ALL")
            ):
                in_main_loop = False
                for item in parse_each_model(
                    table_lines, models, filepath, line_number
                ):
                    new_file_content.extend(item)

                table_lines = []

            else:
                if in_main_loop:
                    table_lines.append(line)
                else:
                    new_file_content.append(line)

    if new_file_for_each_model:
        result = parse_each_model(table_lines, models, filepath)
    else:
        result = [new_file_content]

    return result


def parse_each_model(
    table_lines: list[str],
    models: list[Model],
    filepath: str,
    start_line_number: int = 0,
) -> list[list[str]]:
    column_lines: list[str] = []
    result: list[list[str]] = []
    # Loop through every model and parse each line
    for model in models:
        item = []
        in_col_loop = False
        for i, table_line in enumerate(table_lines):
            # Check for beginning of custom command
            if mtch := re.match(COMMAND_PATTERN, table_line):
                typ = mtch.group("type")
                command = mtch.group("command")

                if typ == "BEGIN" and command == "COLS":
                    in_col_loop = True

                elif typ == "END" and command == "COLS":
                    in_col_loop = False
                    for col_inserted_line in model.parse_col_lines(column_lines):
                        item.append(col_inserted_line)
                        column_lines = []

                elif (
                    (typ == "INSERT")
                    and (command == "EXAMPLE")
                    and (example_number := mtch.group("example_number"))
                ):
                    item.extend(model.get_example(
                        example_number, mtch.group("indent")
                    ))
                    item.append("\n")

                else:
                    raise ParseException(
                        f"Unexpected command {typ} {command}", filepath, start_line_number + i)

            elif in_col_loop:
                column_lines.append(table_line)

            else:
                item.append(model.parse_line(table_line))
        result.append(item)

    return result


def make_asts_from_sql_directory(sql_directory: str = "input/schema/", config: str = "config.json") -> list:
    result = []

    files = []
    for dirpath, dirnames, filenames in os.walk(sql_directory):
        files.extend(
            filter(
                lambda x: re.match(r".+\.sql$", x),
                [os.path.join(dirpath, f) for f in filenames]
            ),
        )

    # Sort by user-defined ordering to properly configure dependencies
    with open(config, "r") as cfg:
        order: list = dict(json.load(cfg)).get("order", [])
    files = sorted(files, key=lambda x: order.index(
        re.sub(r"^.+(?:/|\\)([^/\\]+)\.sql$", r"\1", x)))

    for f in files:
        with open(f) as file:
            result.extend(sqlglot.parse(file.read()))

    return result


def make_models(
    asts: list, config: str = "config.json"
) -> list[Model]:
    result = []

    for ast in asts:
        if not isinstance(ast, sqlglot.exp.Create):
            continue

        table_name = ast.find(sqlglot.exp.Table).find(
            sqlglot.exp.Identifier).this
        singular = make_singular(table_name)
        object_name = make_object_name(table_name)
        display_name = make_display_name(table_name)
        # Does not support composite pks yet
        pk = (
            next(
                filter(
                    lambda x: x.find(sqlglot.exp.PrimaryKeyColumnConstraint),
                    ast.find_all(sqlglot.exp.ColumnDef),
                )
            )
            .find(sqlglot.exp.Identifier)
            .this
        )
        if not pk:
            raise Exception(
                "No primary key found. Primary keys must be declared as a column contraint."
            )
        columns = [col.find(sqlglot.exp.Identifier).this for col in ast.find_all(
            sqlglot.exp.ColumnDef)]
        column_names = {}
        for col in columns:
            column_names[col] = make_display_name(col)
        column_types = {}
        for col in columns:
            column_types[col] = get_py_type(col, ast)
        dependencies = get_dependencies(ast)
        examples = get_examples(config, table_name)

        result.append(
            Model(
                table_name,
                singular,
                object_name,
                display_name,
                pk,
                columns,
                column_names,
                column_types,
                dependencies,
                examples,
            )
        )

    return result


def get_dependencies(ast: sqlglot.exp.Create) -> list[str]:
    result = []
    for fk in ast.find_all(sqlglot.exp.Reference):
        try:
            result.append(fk.this.db)
        except AttributeError:
            result.append(fk.this.this.this.this)

    return result


def get_py_type(col: str, ast: sqlglot.exp.Create) -> str:
    column_def = next(
        filter(lambda x: x.this.this == col,
               ast.find_all(sqlglot.exp.ColumnDef))
    )
    tpe = column_def.kind.this.value
    match (tpe):
        case sqlglot.exp.DataType.Type.ARRAY.value:
            return "list"
        case sqlglot.exp.DataType.Type.AGGREGATEFUNCTION.value:
            return "Any"
        case sqlglot.exp.DataType.Type.SIMPLEAGGREGATEFUNCTION.value:
            return "Any"
        case sqlglot.exp.DataType.Type.BIGDECIMAL.value:
            return "float"
        case sqlglot.exp.DataType.Type.BIGINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.BIGNUM.value:
            return "float"
        case sqlglot.exp.DataType.Type.BIGSERIAL.value:
            return "int"
        case sqlglot.exp.DataType.Type.BINARY.value:
            return "bool"
        case sqlglot.exp.DataType.Type.BIT.value:
            return "bool"
        case sqlglot.exp.DataType.Type.BLOB.value:
            return "Any"
        case sqlglot.exp.DataType.Type.BOOLEAN.value:
            return "bool"
        case sqlglot.exp.DataType.Type.BPCHAR.value:
            return "str"
        case sqlglot.exp.DataType.Type.CHAR.value:
            return "str"
        case sqlglot.exp.DataType.Type.CHARACTER_SET.value:
            return "str"
        case sqlglot.exp.DataType.Type.DATE.value:
            return "datetime.date"
        case sqlglot.exp.DataType.Type.DATE32.value:
            return "datetime.date"
        case sqlglot.exp.DataType.Type.DATEMULTIRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.DATERANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.DATETIME.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.DATETIME2.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.DATETIME64.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.DECIMAL.value:
            return "float"
        case sqlglot.exp.DataType.Type.DECIMAL32.value:
            return "float"
        case sqlglot.exp.DataType.Type.DECIMAL64.value:
            return "float"
        case sqlglot.exp.DataType.Type.DECIMAL128.value:
            return "float"
        case sqlglot.exp.DataType.Type.DECIMAL256.value:
            return "float"
        case sqlglot.exp.DataType.Type.DECFLOAT.value:
            return "float"
        case sqlglot.exp.DataType.Type.DOUBLE.value:
            return "float"
        case sqlglot.exp.DataType.Type.DYNAMIC.value:
            return "Any"
        case sqlglot.exp.DataType.Type.ENUM.value:
            return "Any"
        case sqlglot.exp.DataType.Type.ENUM8.value:
            return "Any"
        case sqlglot.exp.DataType.Type.ENUM16.value:
            return "Any"
        case sqlglot.exp.DataType.Type.FILE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.FIXEDSTRING.value:
            return "Any"
        case sqlglot.exp.DataType.Type.FLOAT.value:
            return "float"
        case sqlglot.exp.DataType.Type.GEOGRAPHY.value:
            return "Any"
        case sqlglot.exp.DataType.Type.GEOGRAPHYPOINT.value:
            return "Any"
        case sqlglot.exp.DataType.Type.GEOMETRY.value:
            return "Any"
        case sqlglot.exp.DataType.Type.HASHTYPE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.POINT.value:
            return "Any"
        case sqlglot.exp.DataType.Type.RING.value:
            return "Any"
        case sqlglot.exp.DataType.Type.LINESTRING.value:
            return "Any"
        case sqlglot.exp.DataType.Type.MULTILINESTRING.value:
            return "Any"
        case sqlglot.exp.DataType.Type.POLYGON.value:
            return "Any"
        case sqlglot.exp.DataType.Type.MULTIPOLYGON.value:
            return "Any"
        case sqlglot.exp.DataType.Type.HLLSKETCH.value:
            return "Any"
        case sqlglot.exp.DataType.Type.HSTORE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.IMAGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.INET.value:
            return "Any"
        case sqlglot.exp.DataType.Type.INT.value:
            return "int"
        case sqlglot.exp.DataType.Type.INT128.value:
            return "int"
        case sqlglot.exp.DataType.Type.INT256.value:
            return "int"
        case sqlglot.exp.DataType.Type.INT4MULTIRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.INT4RANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.INT8MULTIRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.INT8RANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.INTERVAL.value:
            return "Any"
        case sqlglot.exp.DataType.Type.IPADDRESS.value:
            return "str"
        case sqlglot.exp.DataType.Type.IPPREFIX.value:
            return "str"
        case sqlglot.exp.DataType.Type.IPV4.value:
            return "str"
        case sqlglot.exp.DataType.Type.IPV6.value:
            return "str"
        case sqlglot.exp.DataType.Type.JSON.value:
            return "dict"
        case sqlglot.exp.DataType.Type.JSONB.value:
            return "dict"
        case sqlglot.exp.DataType.Type.LIST.value:
            return "list"
        case sqlglot.exp.DataType.Type.LONGBLOB.value:
            return "Any"
        case sqlglot.exp.DataType.Type.LONGTEXT.value:
            return "str"
        case sqlglot.exp.DataType.Type.LOWCARDINALITY.value:
            return "Any"
        case sqlglot.exp.DataType.Type.MAP.value:
            return "dict"
        case sqlglot.exp.DataType.Type.MEDIUMBLOB.value:
            return "Any"
        case sqlglot.exp.DataType.Type.MEDIUMINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.MEDIUMTEXT.value:
            return "str"
        case sqlglot.exp.DataType.Type.MONEY.value:
            return "Any"
        case sqlglot.exp.DataType.Type.NAME.value:
            return "str"
        case sqlglot.exp.DataType.Type.NCHAR.value:
            return "str"
        case sqlglot.exp.DataType.Type.NESTED.value:
            return "Any"
        case sqlglot.exp.DataType.Type.NOTHING.value:
            return "None"
        case sqlglot.exp.DataType.Type.NULL.value:
            return "None"
        case sqlglot.exp.DataType.Type.NUMMULTIRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.NUMRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.NVARCHAR.value:
            return "str"
        case sqlglot.exp.DataType.Type.OBJECT.value:
            return "dict"
        case sqlglot.exp.DataType.Type.RANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.REF.value:
            return "Any"
        case sqlglot.exp.DataType.Type.ROWVERSION.value:
            return "Any"
        case sqlglot.exp.DataType.Type.SERIAL.value:
            return "int"
        case sqlglot.exp.DataType.Type.SET.value:
            return "Any"
        case sqlglot.exp.DataType.Type.SMALLDATETIME.value:
            return "Any"
        case sqlglot.exp.DataType.Type.SMALLINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.SMALLMONEY.value:
            return "Any"
        case sqlglot.exp.DataType.Type.SMALLSERIAL.value:
            return "int"
        case sqlglot.exp.DataType.Type.STRUCT.value:
            return "dict"
        case sqlglot.exp.DataType.Type.SUPER.value:
            return "Any"
        case sqlglot.exp.DataType.Type.TEXT.value:
            return "str"
        case sqlglot.exp.DataType.Type.TINYBLOB.value:
            return "Any"
        case sqlglot.exp.DataType.Type.TINYTEXT.value:
            return "str"
        case sqlglot.exp.DataType.Type.TIME.value:
            return "datetime.time"
        case sqlglot.exp.DataType.Type.TIMETZ.value:
            return "datetime.time"
        case sqlglot.exp.DataType.Type.TIME_NS.value:
            return "datetime.time"
        case sqlglot.exp.DataType.Type.TIMESTAMP.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.TIMESTAMPNTZ.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.TIMESTAMPLTZ.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.TIMESTAMPTZ.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.TIMESTAMP_S.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.TIMESTAMP_MS.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.TIMESTAMP_NS.value:
            return "datetime.datetime"
        case sqlglot.exp.DataType.Type.TINYINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.TSMULTIRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.TSRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.TSTZMULTIRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.TSTZRANGE.value:
            return "Any"
        case sqlglot.exp.DataType.Type.UBIGINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.UINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.UINT128.value:
            return "int"
        case sqlglot.exp.DataType.Type.UINT256.value:
            return "int"
        case sqlglot.exp.DataType.Type.UMEDIUMINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.UDECIMAL.value:
            return "float"
        case sqlglot.exp.DataType.Type.UDOUBLE.value:
            return "float"
        case sqlglot.exp.DataType.Type.UNION.value:
            return "Any"
        case sqlglot.exp.DataType.Type.UNKNOWN.value:
            return "Any"
        case sqlglot.exp.DataType.Type.USERDEFINED.value:
            return "Any"
        case sqlglot.exp.DataType.Type.USMALLINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.UTINYINT.value:
            return "int"
        case sqlglot.exp.DataType.Type.UUID.value:
            return "UUID"
        case sqlglot.exp.DataType.Type.VARBINARY.value:
            return "Any"
        case sqlglot.exp.DataType.Type.VARCHAR.value:
            return "str"
        case sqlglot.exp.DataType.Type.VARIANT.value:
            return "Any"
        case sqlglot.exp.DataType.Type.VECTOR.value:
            return "Any"
        case sqlglot.exp.DataType.Type.XML.value:
            return "Any"
        case sqlglot.exp.DataType.Type.YEAR.value:
            return "int"
        case sqlglot.exp.DataType.Type.TDIGEST.value:
            return "Any"


def make_singular(s: str) -> str:
    result = s
    result = re.sub(r"^(.+)ies$", r"\1y", result)
    result = re.sub(r"^(.+?)e?s$", r"\1", result)
    result = re.sub(r"^(.+)i$", r"\1us", result)

    return result


def make_object_name(s: str) -> str:
    return re.sub(
        r"[^a-z0-9A-Z]+([a-z0-9A-Z]+)",
        lambda x: x.group(1).capitalize(),
        make_singular(s).capitalize(),
    )


def make_display_name(s: str) -> str:
    return re.sub(
        r"[^a-z0-9A-Z]+([a-z0-9A-Z]+)",
        lambda x: f" {x.group(1).capitalize()}",
        s.capitalize(),
    )


def get_examples(config: str, table_name: str) -> list[dict]:
    with open(config) as file:
        try:
            return json.load(file)["examples"][table_name]
        except:
            return []
