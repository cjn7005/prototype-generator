import os
import re
import argparse
from src.protogen import *

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sql", default="input/db/sql")
    parser.add_argument("-e", "--examples", default="input/examples.json")
    args = parser.parse_args()
    
    asts = make_asts_from_sql_directory(args.sql)
    models = make_models(asts, args.examples)
    for (dirpath, dirnames, filenames) in os.walk("input"):
        for file in filenames:
            make_new_file = "template" in file
            new_files = parse_file(dirpath + "/" + file, models, make_new_file)
            for (new_file_content, model) in zip(new_files, models):
                new_file_path = re.sub(r"^input", "output", dirpath) + file
                new_file_path = new_file_path.replace("template", model.table_name)
                with open(new_file_path, "w") as f:
                    f.writelines(new_file_content)
