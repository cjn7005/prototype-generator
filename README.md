# Prototype Generator (ProtoGen)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=cjn7005_prototype-generator&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=cjn7005_prototype-generator) [![Reliability Rating](https://sonarcloud.io/api/project_badges/measure?project=cjn7005_prototype-generator&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=cjn7005_prototype-generator) [![Lines of Code](https://sonarcloud.io/api/project_badges/measure?project=cjn7005_prototype-generator&metric=ncloc)](https://sonarcloud.io/summary/new_code?id=cjn7005_prototype-generator) 

Prototype Generator (or ProtoGen for short) is a tool for getting started creating your own web application. It generates basic CRUD SQL queries, APIs, and frontend interface based on your proposed backend schema. 

## Setup
### Requirements 
[![postgresql](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)&emsp;
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)&emsp;
[![Node.js](https://img.shields.io/badge/Node.js-339933?logo=node.js&logoColor=white)](https://nodejs.org/)&emsp;
[![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)](https://react.dev/)


This tool requires Python 3.13, PostgreSQL, Node.js, React.js, and Reactstrap. To install the necessary Python packages run:

```zsh
pip install -r requirements.txt
```

To install the necessary react packages, navigate to `input/frontend/` and install the packages (you can also defer this step for when `output/frontend` is generated):

```zsh
cd frontend
npm install
```

### Config
Next you must set up your database. First, create a file named `db.yml` in the project root (you can copy from `git_db.yml`). Then create a database and user (login enabled) using pgAdmin, and enter the names and passwords into your `db.yml`.


## Usage

### Setup
To run ProtoGen, simply enter your `CREATE TABLE` sql into `input/schema`. Note that protogen will expect each table to have a separate .sql file, each named with the same name as the table it creates. For example, the file `input/schema/greetings.sql` would contain:

```sql
CREATE TABLE greetings (
    id SERIAL PRIMARY KEY
    greeting VARCHAR(40) NOT NULL
);
```

ProtoGen uses [sqlglot](https://github.com/tobymao/sqlglot) to parse the sql and pull out the pertinent information. There are only two more things you will need to add, both to the `config.json` file. 

1. `order` - the `"order"` key in `config.json` will define the order in which tables are created. This is important for creating tables that have foreign keys. The array items should be the table names.
2. `examples` - the `"examples"` key in `config.json` is a mapping of table names to a list of example objects. These are used in the generated tests to test the functionality of the generated application. They are optional, however the tests will fail if they are not defined. For example, for the above `greetings` table, this could look like:

```json
{
    "greetings": [
        {
            "id": 1,
            "greeting": "Hello world!"
        },
        {
            "id": 2,
            "greeting": "Howdy world!"
        }
    ]
}
```

### Template Files
ProtoGen comes pre-loaded with several template files in `input` to help get you started. Any edits made to these files will be reflected in the files generated in `output`. See [below](#creating-your-own-template-files) for more information on how to create your own template files.

### Running ProtoGen
Once you have set up your inputs, simply run ProtoGen: 

```zsh
python -m main
```

This will generate the respective files in `output` using the files in `input`. It will also intialize the database tables for you. All that's left for you to do is run the server. To do so simply run `api/server.py`:

```zsh
python -m api.server
```

or run flask directly:

```zsh
python -m flask --app api/server.py run [--debug]
```


## Frontend
ProtoGen will also create a (*very*) basic frontend UI to interact with your backend. It is simply one table per model that allows for creating, updating, and deleting your objects. Each table is located at `http://.../{module}`. To run the frontend, navigate to `output/frontend/` and start Node.js:

```zsh 
cd output/frontend
npm start
```

This will deploy the application to your local network. Refer to the output of the command to connect to the application. If you are deploying your flask API to a different host and port than the default, change `url` parameters in `output/frontend/src/components/Modules.jsx`.

## Creating Your Own Template Files
The concept behind the template files is to be able to easily loop over the tables in your backend and create a standard api for each. By default, these are simple CRUD APIs, which you may want to upgrade or modify. To do so, there a few things you need to know:

1. Files with "template" in their name will have a new file created for each one. For example `template_db.py` will turn into `greetings_db.py`.
2. ProtoGen uses placeholder values for the values you want to replace with your specific setup. See `src/constants.py` for a list of all the supported placeholder values. These placeholder values will be parsed as plain text, irrespective of the language of the file.
3. ProtoGen has several functions that you can utilize in your template files. These come in the form of comments you can insert into your input files.
   1. `# [BEGIN|END] PROTOGEN_ALL` - These command start the main loop over the tables. ProtoGen will then read the lines between the `BEGIN` and `END` commands and replace the relevant placeholders for each table. (ProtoGen does not currently support nesting main loops, so attempting to call `# BEGIN PROTOGEN_ALL` in a template file will result in an error.) For example:
        ```js
        // input/main.js
        tables = [
            // BEGIN PROTOGEN_ALL
            "___table_name___",
            // END PROTOGEN_ALL
        ];

        // output/main.js
        tables = [
            "greetings",
            "sessions",
        ];
        ```
    
    2. `# [BEGIN|END] PROTOGEN_COLS` - These commands will loop over the current table's columns. You must be in the main loop to do this, either with a template file or with `# BEGIN PROTOGEN_ALL`. For example:
        ```python
        # input/template.py
        class ___object_name___:
            # BEGIN PROTOGEN_COLS
            # ProtoGen will do it's best to translate sql types into python types
            ___col___: ___col_py_type___ 
            # END PROTOGEN_COLS
        
        # output/greetings.py
        class Greeting:
            # ProtoGen will do it's best to translate sql types into python types
            id: Any
            # ProtoGen will do it's best to translate sql types into python types
            greeting: str
        ```

    3. `# INSERT PROTOGEN_EXAMPLE [n]` - This command will insert the key/value pairs of the examples you define in `config.json` (without the surrounding braces). These are mostly useful for test cases For example:
        ```python
        # input/test_template.py
        def test_post____table_name___(___dependencies___):
            new____singular___ = {
                # INSERT PROTOGEN_EXAMPLE 1
            }

        # output/test_greeting.py
        def test_post_greetings():
            new_greeting = {
                "id": 1,
                "greeting": "Hello world!"
            }
        ```


## Notes
The created application is not meant to be robust by any means. This is merely a tool to get you started in development so you can focus more time into design. Now go make some web apps!
