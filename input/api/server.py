from uuid import UUID
import datetime
from typing import Any

from flask import Flask, jsonify
from flask_cors import CORS
import re
import psycopg2.errors

app = Flask(__name__)
CORS(app, supports_credentials=True)

# BEGIN PROTOGEN_ALL
from api.src.___table_name____api import ___table_name____bp
app.register_blueprint(___table_name____bp)
# END PROTOGEN_ALL


@app.errorhandler(400)
def bad_request(e):
    return jsonify(error=str(e)), 400


@app.errorhandler(404)
def resource_not_found(e):
    return jsonify(error=str(e)), 404


@app.errorhandler(psycopg2.errors.Error)
def postgres_error(e):
    # Chopping up psycopg2 errors to be less verbose for the frontend
    if t := re.search(r"DETAIL:\s*(?P<detail>.+)", str(e), re.MULTILINE):
        txt = t.group("detail")
    elif t := re.search(r"(?P<detail>.+)\s*LINE\s*[0-9]+:", str(e), re.MULTILINE):
        txt = t.group("detail")
    elif t := re.search(r"FATAL:\s*(?P<detail>.+)", str(e), re.MULTILINE):
        txt = t.group("detail")
    else:
        return internal_server_error(e)

    return jsonify(error=txt), 400


@app.errorhandler(Exception)
def internal_server_error(e):
    print(e)
    return jsonify(error="Something went wrong"), 500


@app.route('/')
def hello_world():
    return 'Hello world!'


if __name__ == "__main__":
    # python3 -m flask --app api/server.py run --debug
    app.run()
