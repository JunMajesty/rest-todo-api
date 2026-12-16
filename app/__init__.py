"""Application factory for the REST Todo API.

Adapted from miguelgrinberg/REST-tutorial rest-server-v2.py. The route paths
(`/todo/api/v1.0/tasks`) and Basic Auth protection are preserved.
"""
from flask import Flask, jsonify, make_response
from flask_httpauth import HTTPBasicAuth
from flask_restful import Api, Resource, fields, marshal, reqparse

from .models import Task, db

auth = HTTPBasicAuth()


@auth.get_password
def get_password(username):
    # Upstream hard-coded miguel/python. Kept for compatibility; production
    # deployments should replace this with a real user store.
    return "python" if username == "miguel" else None


@auth.error_handler
def unauthorized():
    return make_response(jsonify({"message": "Unauthorized access"}), 403)


task_fields = {
    "id": fields.Integer,
    "title": fields.String,
    "description": fields.String,
    "done": fields.Boolean,
}


class TaskListAPI(Resource):
    decorators = [auth.login_required]

    def __init__(self):
        self.reqparse = reqparse.RequestParser()
        self.reqparse.add_argument("title", type=str, required=True,
                                   help="No task title provided", location="json")
        self.reqparse.add_argument("description", type=str, default="", location="json")
        super().__init__()

    def get(self):
        tasks = Task.query.order_by(Task.id.asc()).all()
        return {"tasks": [marshal(t.to_dict(), task_fields) for t in tasks]}

    def post(self):
        args = self.reqparse.parse_args()
        task = Task(title=args["title"], description=args["description"], done=False)
        db.session.add(task)
        db.session.commit()
        return {"task": marshal(task.to_dict(), task_fields)}, 201


class TaskAPI(Resource):
    decorators = [auth.login_required]

    def __init__(self):
        self.reqparse = reqparse.RequestParser()
        self.reqparse.add_argument("title", type=str, location="json")
        self.reqparse.add_argument("description", type=str, location="json")
        # Upstream left `done` untyped, which flask-restful parses as a raw
        # string ('True'), breaking the boolean column. Fix: explicit bool.
        self.reqparse.add_argument("done", type=bool, location="json")
        super().__init__()

    def get(self, id):
        # Upstream: linear scan of the list. Fork: primary-key lookup.
        task = db.session.get(Task, id)
        if task is None:
            return {"message": f"Task {id} not found"}, 404
        return {"task": marshal(task.to_dict(), task_fields)}

    def put(self, id):
        task = db.session.get(Task, id)
        if task is None:
            return {"message": f"Task {id} not found"}, 404
        args = self.reqparse.parse_args()
        for key, value in args.items():
            if value is not None:
                setattr(task, key, value)
        db.session.commit()
        return {"task": marshal(task.to_dict(), task_fields)}

    def delete(self, id):
        task = db.session.get(Task, id)
        if task is None:
            return {"message": f"Task {id} not found"}, 404
        db.session.delete(task)
        db.session.commit()
        return {"result": True}


def create_app(database_uri="sqlite:///tasks.db"):
    app = Flask(__name__, static_url_path="")
    app.config["SQLALCHEMY_DATABASE_URI"] = database_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    api = Api(app)
    api.add_resource(TaskListAPI, "/todo/api/v1.0/tasks", endpoint="tasks")
    api.add_resource(TaskAPI, "/todo/api/v1.0/tasks/<int:id>", endpoint="task")

    with app.app_context():
        db.create_all()
    return app
