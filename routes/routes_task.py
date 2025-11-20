from flask import Blueprint, request, jsonify, session
from models import UserModel, TaskModel
from db import db

tasks_bp = Blueprint('tasks', __name__, url_prefix='/tasks')


@tasks_bp.route("/", methods=["GET"])
def get_all_tasks():
    # Provera da li je korisnik prijavljen
    if "username" not in session:
        return {"error": "You must be logged in to access tasks."}, 401

    # Uzimamo korisnika na osnovu sesije
    user = UserModel.query.filter_by(username=session["username"]).first()

    # Uzimamo sve njegove taskove
    tasks = user.tasks.all()  # zbog lazy="dynamic"

    # Pretvaramo u JSON-friendly format
    tasks_json = [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
        }
        for task in tasks
    ]

    return {
        "user": user.username,
        "task_count": len(tasks_json),
        "tasks": tasks_json
    }, 200


@tasks_bp.route('/<int:task_id>', methods=['GET'])
def get_task_id(task_id):
    # Provera da li je korisnik prijavljen
    if "username" not in session:
        return {"error": "You must be logged in to access tasks."}, 401

    # task = TaskModel.query.get(task_id)
    # if not task:
    #     return {"error": "Task not found"}, 404
    #
    # if task.user.username != session["username"]:
    #     return {"error": "Forbidden"}, 403

    # Dohvatanje korisnika iz baze
    user = UserModel.query.filter_by(username=session['username']).first()
    if not user:
        return {"error": "User not found"}, 404

    # Dohvatanje taska po ID-u iz korisnikovih taskova
    task = user.tasks.filter_by(id=task_id).first()
    if not task:
        return {"error": "Task not found"}, 404

    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "completed": task.completed
    }, 200


@tasks_bp.route('/', methods=['POST'])
def create_task():
    # Provera da li je korisnik prijavljen
    if "username" not in session:
        return {"error": "You must be logged in to access tasks."}, 401

    # Dohvatanje korisnika iz baze
    user = UserModel.query.filter_by(username=session['username']).first()
    if not user:
        return {"error": "User not found"}, 404

    task_data = request.get_json()
    if not task_data:
        return jsonify({"message": "Nema podataka za zadatak."}), 400

    # Validacija i dohvat podataka iz JSON-a
    title = task_data.get("title")
    if not title or not title.strip():
        return jsonify({"error": "Title is required."}), 400
    description = task_data.get("description", "")  # default na prazan string

    # Kreiranje novog taska
    task = TaskModel(
        title=title.strip(),
        description=description.strip(),
        user=user  # veza sa korisnikom
    )

    # Dodavanje u bazu
    db.session.add(task)
    db.session.commit()

    # Vraćanje odgovora
    return jsonify({
        "message": f"Korisniku {task.user.username} je dodat task:",
        "task": {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed
        }
    }), 201


@tasks_bp.route('/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    # Provera da li je korisnik prijavljen
    if "username" not in session:
        return {"error": "You must be logged in to access tasks."}, 401

    # Dohvatanje korisnika iz baze
    user = UserModel.query.filter_by(username=session['username']).first()
    if not user:
        return {"error": "User not found"}, 404

    # Dohvatimo task tog korisnika po ID-u
    task = user.tasks.filter_by(id=task_id).first()
    if not task:
        return {"error": "Task ne pripada ovom korisniku"}, 404

    # Pročitamo JSON i izvučemo vrednost za completed, JSON mora postojati
    update_data = request.get_json()
    if not update_data:
        return {"error": "JSON podaci nisu prosleđeni."}, 400

    # Polje completed mora postojati
    if "completed" not in update_data:
        return {"error": "Polje 'completed' je obavezno."}, 400

    completed_value = update_data["completed"]

    # Polje completed mora biti bool
    if not isinstance(completed_value, bool):
        return {"error": "Vrednost 'completed' mora biti true ili false."}, 400

    # Ažuriranje taska
    task.completed = completed_value
    db.session.commit()

    # # JSON podaci
    # update_data = request.get_json()
    # if not update_data or "completed" not in update_data:
    #     return {"error": "JSON mora sadržati polje 'completed'."}, 400
    #
    # # Ažuriranje isključivo completed
    # task.completed = bool(update_data["completed"])

    return {
        "message": f"Task ID {task.id} uspešno ažuriran.",
        "task": {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed
        }
    }, 200


# Azuriranje preko TaskModel.query.get(task_id)
# @tasks_bp.route('/<int:task_id>', methods=['PUT'])
# def update_task(task_id):
#     # Provera prijave
#     if "username" not in session:
#         return {"error": "You must be logged in to access tasks."}, 401
#
#     # Dohvat taska po ID-u
#     task = TaskModel.query.get(task_id)
#     if not task or task.user.username != session['username']:
#         return {"error": "Task ne postoji ili ne pripada ovom korisniku."}, 404
#
#     # Provera JSON-a
#     update_data = request.get_json()
#     if not update_data or "completed" not in update_data:
#         return {"error": "JSON mora sadržati polje 'completed'."}, 400
#
#     completed_value = update_data["completed"]
#     if not isinstance(completed_value, bool):
#         return {"error": "Vrednost 'completed' mora biti true ili false."}, 400
#
#     # Ažuriranje i commit
#     task.completed = completed_value
#     db.session.commit()
#
#     return jsonify({
#         "message": f"Task ID {task.id} uspešno ažuriran.",
#         "task": {
#             "id": task.id,
#             "title": task.title,
#             "description": task.description,
#             "completed": task.completed
#         }
#     }), 200
@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    # 1. Provera da li je korisnik prijavljen
    if "username" not in session:
        return {"error": "You must be logged in to access tasks."}, 401

    # 2. Dohvatanje korisnika
    user = UserModel.query.filter_by(username=session['username']).first()
    if not user:
        return {"error": "User not found"}, 404

    # 3. Da li korisnik ima ovaj task?
    task = user.tasks.filter_by(id=task_id).first()
    if not task:
        return {"error": "Task ne postoji ili ne pripada ovom korisniku."}, 404

    # 4. Brisanje taska
    db.session.delete(task)
    db.session.commit()

    # 5. Uspešan odgovor
    return {
        "message": f"Zadatak ID {task_id} uspešno obrisan."
    }, 200


# Varijanta 2 – Pristup direktno preko TaskModel
# @tasks_bp.route('/<int:task_id>', methods=['DELETE'])
# def delete_task(task_id):
#     # Provera da li je korisnik prijavljen
#     if "username" not in session:
#         return {"error": "You must be logged in to access tasks."}, 401
#
#     # Dohvatanje korisnika
#     user = UserModel.query.filter_by(username=session['username']).first()
#     if not user:
#         return {"error": "User not found"}, 404
#
#     # Dohvatanje taska i provera vlasnistva
#     task = TaskModel.query.get(task_id)
#     if not task:
#         return {"error": "Task ne postoji."}, 404
#
#     if task.user_id != user.id:
#         return {"error": "Nemate dozvolu da obrišete ovaj task."}, 403
#
#     # Brisanje taska
#     db.session.delete(task)
#     db.session.commit()
#
#     # Uspešan odgovor
#     return {
#         "message": f"Zadatak ID {task_id} uspešno obrisan."
#     }, 200
