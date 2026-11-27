from uuid import UUID
import datetime
from typing import Any

from flask import Blueprint, abort, jsonify, request
from database.src import ___table_name___ as db

___table_name____bp = Blueprint(
    "___table_name___", __name__, url_prefix="/___table_name___")


def abort404(___pk___): return abort(
    404, description=f"___object_name___ {___pk___} not found")

# region Get Methods

@___table_name____bp.route('/<___pk___>', methods=["GET"])
def get____table_name____from_pk(___pk___: int):
    """
    Returns a specific ___singular___ from its ___pk___

    Args:
            ___pk___ (int): the ___singular___'s ___pk___
    """
    result = db.get____table_name___({"___pk___": ___pk___})

    if not result:
        abort404(___pk___)

    return jsonify([row.__dict__ for row in result]), 200


@___table_name____bp.route('/', methods=["GET"])
def get____table_name____from_query():
    """
    Returns ___table_name___ with matching attributes

    ## Query parameters:
    # BEGIN PROTOGEN_COLS
    :___col___ (___col_py_type___): the ___singular___'s ___col___
    # END PROTOGEN_COLS

    Returns:
            list[___object_name___]: all ___table_name___ in the database
    """
    result = db.get____table_name___(request.args)
    return jsonify([row.__dict__ for row in result]), 200

# endregion

# region Create Methods

@___table_name____bp.route('/', methods=["POST"])
def post____table_name___():
    """
    Creates and returns a ___singular___

    ## Body Parameters:
		# BEGIN PROTOGEN_COLS
		:___col___ (___col_py_type___): the ___singular___'s ___col___
		# END PROTOGEN_COLS

    """
    body = request.json
    required = set(db.get____singular____required_fields())
    keys = set(body)

    if not (required <= keys):
        abort(
            400, description=f"Missing required fields in request body: {[str(key) for key in (required - keys)]}")

    result = db.create____table_name___(body)
    return jsonify(result.__dict__), 201

# endregion

# region Update Methods

@___table_name____bp.route('/<___pk___>', methods=["PUT"])
def put____table_name___(___pk___: int):
    """
    Updates and returns a ___singular___ from its ___pk___

    Args:
            ___pk___ (int): the ___singular___ to update

    ## Query parameters:
    # BEGIN PROTOGEN_COLS
    :___col___ (___col_py_type___): the ___singular___'s ___col___
    # END PROTOGEN_COLS
    """
    if not db.get____table_name___({"___pk___": ___pk___}):
        abort404(___pk___)
    if not request.args:
        return jsonify(""), 204

    result = db.update____table_name___(___pk___, dict(request.args))
    return jsonify(result.__dict__), 200

# endregion

# region Delete Methods

@___table_name____bp.route('/<___pk___>', methods=["DELETE"])
def delete____table_name___(___pk___: int):
    """
    Deletes a ___singular___ from its ___pk___

    Args:
            ___pk___ (int): the ___singular___ to delete
    """
    if not db.get____table_name___({"___pk___": ___pk___}):
        abort404(___pk___)

    result = db.delete____table_name___(___pk___)
    return jsonify(result.__dict__), 200

# endregion

# region Utility Methods

@___table_name____bp.route('/admin/required', methods=["GET"])
def get____singular____required_fields():
    """
    Gets all the required fields for ___table_name___
    """
    result = db.get____singular____required_fields()
    return jsonify(result), 200

# endregion
