import os
import re
import argparse
from src.protogen import *

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sql", default="input/schema")
    parser.add_argument("-c", "--config", default="config.json")
    args = parser.parse_args()
    
    asts = make_asts_from_sql_directory(args.sql, args.config)
    models = make_models(asts, args.config)
    for (dirpath, dirnames, filenames) in os.walk("input"):
        if "__pycache__" in (dirpath): continue
        for file in filenames:
            make_new_file = "template" in file
            new_files = parse_file(os.path.join(dirpath, file), models, make_new_file)
            for (new_file_content, model) in zip(new_files, models):
                new_file_path = os.path.join(re.sub(r"^input", "output", dirpath), file)
                new_file_path = new_file_path.replace("template", model.table_name)
                os.makedirs(os.path.dirname(new_file_path), exist_ok=True)
                with open(new_file_path, "w") as f:
                    f.writelines(new_file_content)

    os.makedirs("output/db/config", exist_ok=True)
    with open("db.yaml", "r") as src, open("output/db/config/db.yaml", "w") as dest:
        dest.write(src.read())
