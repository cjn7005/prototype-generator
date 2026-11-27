import os
import re
import sqlglot
import json
from src.model import Model
from src.exception import *


COMMAND_PATTERN = r"(?P<indent>\s*)(?:#|/{2}|/\*)\s*" \
	r"(?P<type>BEGIN|INSERT)\s+" \
	r"PROTOGEN_(?P<command>[^\s]+)" \
	r"(?:\s*(?P<example_number>\d+))?"

END_COMMAND_PATTERN = r"(?P<indent>\s*)(?:#|/{2}|/\*)\s*" \
	r"END\s+" \
	r"PROTOGEN_(?P<command>[^\s]+)" \
	r"(?:\s*(?P<example_number>\d+))?"


def parse_file(filepath: str, models: list[Model], new_file_for_each_model: bool = False) -> list[list[str]]:
	in_main_loop: bool = new_file_for_each_model
	table_lines: list[str] = []
	new_file_content: list[str] = []
	result: list[list[str]] = []

	line_number: int = 0
	with open(filepath) as file:
		while (line := file.readline()):
			line_number += 1

			# Check for beginning of custom command
			if (mtch := re.match(COMMAND_PATTERN, line)):
				command = mtch.group("command")
				typ = mtch.group("type")

				if (typ == "BEGIN" and command == "ALL"):
					if (in_main_loop):
						raise ParseException(
							f"Duplicate main loop in {filepath}: line {line_number}")
					in_main_loop = True

				else:
					raise ParseException(
						f"Unexpected command outside of main loop in {filepath}: line {line_number}")

			# Check for end of custom command
			elif (mtch := re.match(END_COMMAND_PATTERN, line)):
				command = mtch.group("command")
				if (command != "ALL"):
					raise ParseException(
						f"Unexpected end of command {command} in {filepath}: line {line_number}")

				new_file_content.extend(foo(table_lines))

				table_lines = []

			else:
				if in_main_loop:
					table_lines.append(line)
				else:
					new_file_content.append(line)

		if new_file_for_each_model:
			result = foo(new_file_content, models)

	return result


def foo(table_lines: list[str], models: list[Model], line: str = "") -> list[list[str]]:
	column_lines: list[str] = []
	result: list[list[str]] = []
	# Loop through every model and parse each line
	for model in models:
		item = []
		in_col_loop = False
		for table_line in table_lines:
			# Check for beginning of custom command
			if (mtch := re.match(COMMAND_PATTERN, line)):
				typ = mtch.group("type")
				command = mtch.group("command")

				if (typ == "BEGIN" and command == "COLS"):
					in_col_loop = True

				elif (typ == "END" and command == "COLS"):
					in_col_loop = False
					for col_inserted_line in model.parse_col_lines(column_lines):
						item.append(col_inserted_line)
						column_lines = []

				elif ((typ == "INSERT") and (command == "EXAMPLE") and (example_number := mtch.group("example_number"))):
					for example_line in model.get_example(example_number, mtch.group("indent")):
						item.append(example_line)

				else:
					raise ParseException(
						f"Unexpected command {typ} in {filepath}: line {line_number}") # type: ignore

			elif in_col_loop:
				column_lines.append(table_line)

			else:
				item.append(
					model.parse_line(table_line))
		result.append(item)

	return result


def make_asts_from_sql_directory(sql_directory: str = "input/db/sql/") -> list:
	result = []

	files = []
	for (dirpath, dirnames, filenames) in os.walk(sql_directory):
		files.extend(
			filter(lambda x: re.match(".+\.sql$", x),
				   map(lambda x: dirpath + "/" + x, filenames)))

	for f in files:
		with open(f) as file:
			result.extend(sqlglot.parse(file.read()))

	return result


def make_models(asts: list, examples_location: str = "input/examples.json") -> list[Model]:
	result = []

	for ast in asts:
		if not isinstance(ast, sqlglot.exp.Create):
			continue

		table_name = ast.find(sqlglot.exp.Table).find(sqlglot.exp.Identifier)
		singular = make_singular(table_name)
		object_name = make_object_name(table_name)
		display_name = make_display_name(table_name)
		# Does not support composite pks yet
		pk = filter(lambda x: x.find(sqlglot.exp.PrimaryKeyColumnConstraint),
					ast.find(sqlglot.exp.Table).find_all(sqlglot.exp.ColumnDef))[0] \
			.find(sqlglot.exp.Identifier).this
		if not pk:
			raise Exception("No primary key found. Primary keys must be declared as a column contraint.")
		columns = map(lambda x: x.find(sqlglot.exp.Identifier).this,
					  ast.find_all(sqlglot.exp.ColumnDef))
		column_names = map(lambda x: make_display_name(x), columns)
		dependencies = [] # TODO
		examples = get_examples(examples_location)

		result.append(Model(
			table_name,
			singular,
			object_name,
			display_name,
			pk,
			columns,
			column_names,
			dependencies,
			examples
		))

	return result


def make_singular(s: str) -> str:
	result = s
	re.sub(r"(.+)ies$", r"\1y", result)
	re.sub(r"(.+)i$", r"\1us", result)
	re.sub(r"(.+)s$", r"\1", result)

	return result


def make_object_name(s: str) -> str:
	return re.sub(r"[^a-z0-9A-Z]+([a-z0-9A-Z]+)",
				  lambda x: x.group(1).capitalize(),
				  make_singular(s).capitalize())


def make_display_name(s: str) -> str:
	return re.sub(r"[^a-z0-9A-Z]+([a-z0-9A-Z]+)",
				  lambda x: f" {x.group(1).capitalize()}",
				  make_singular(s).capitalize())


def get_examples(examples_location: str) -> list[dict]:
	with open(examples_location) as file:
		return json.load(file)
