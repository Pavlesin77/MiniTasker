from flask import Blueprint, request, jsonify, session
from models import UserModel
from db import db
from werkzeug.security import generate_password_hash, check_password_hash

# Kreiramo Blueprint instancu za korisnike
users_bp = Blueprint('users', __name__, url_prefix='/users')


# GET /users - vraća sve korisnike
@users_bp.route('/', methods=['GET'])
def get_all_users():
    users = UserModel.query.all()
    result = []
    for user in users:
        result.append({
            'id': user.id,
            'username': user.username,
            'email': user.email
        })
    return jsonify(result), 200


# GET /users/<id> - vraća jednog korisnika po ID-u
@users_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = UserModel.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    result = {
        'id': user.id,
        'username': user.username,
        'email': user.email
    }
    return jsonify(result), 200


@users_bp.route('/', methods=['POST'])
def create_user():
    data = request.get_json()  # Preuzimanje JSON podataka iz zahteva

    # Provera da li su svi potrebni podaci prisutni
    if not all(key in data for key in ('username', 'email', 'password')):
        return jsonify({'error': 'Nedostaju podaci: username, email ili password'}), 400

    existing_user = UserModel.query.filter_by(username=data['username']).first()
    if existing_user:
        return jsonify({'error': 'Korisnik sa ovim username-om već postoji'}), 400

    existing_email = UserModel.query.filter_by(email=data['email']).first()
    if existing_email:
        return jsonify({'error': 'Korisnik sa ovim email-om već postoji'}), 400

    # Kreiranje novog korisnika
    new_user = UserModel(
        username=data['username'],
        email=data['email'],
        password=generate_password_hash(data['password'])
    )

    # Dodavanje i čuvanje u bazi
    db.session.add(new_user)
    db.session.commit()

    # Vraćanje JSON odgovora
    return jsonify({
        'message': 'Korisnik uspešno kreiran!',
        'user': {
            'id': new_user.id,
            'username': new_user.username,
            'email': new_user.email
        }
    }), 201


@users_bp.route('/<string:username>', methods=['DELETE'])
def delete_user_url(username):
    if 'username' not in session:
        return jsonify({'message': 'Morate biti prijavljeni da biste obrisali nalog.'}), 401

    if session['username'] != username:
        return jsonify({'message': 'Ne možete obrisati tuđi nalog.'}), 403

    # 1. Proveri da li korisnik postoji
    user = UserModel.query.filter_by(username=username).first()

    if not user:
        return jsonify({'message': f"Korisnik '{username}' ne postoji."}), 404

    # 2. Obrisi korisnika
    db.session.delete(user)
    db.session.commit()

    return jsonify({'message': f"Korisnik '{username}' je obrisan."}), 200


@users_bp.route('/', methods=['DELETE'])
def delete_user_json():
    data = request.get_json()

    # 1. Provera da li je poslat JSON i da li sadrži username
    if not data or 'username' not in data:
        return jsonify({'message': 'Nedostaje username.'}), 400

    if 'username' not in session:
        return jsonify({'message': 'Morate biti prijavljeni da biste obrisali nalog.'}), 401

    if session['username'] != data['username']:
        return jsonify({'message': 'Ne možete obrisati tuđi nalog.'}), 403

    username = data['username']

    # 2. Pronalaženje korisnika u bazi
    user = UserModel.query.filter_by(username=username).first()

    if not user:
        return jsonify({'message': f"Korisnik '{username}' ne postoji."}), 404

    # 3. Brisanje korisnika
    db.session.delete(user)
    db.session.commit()

    return jsonify({'message': f"Korisnik '{username}' je obrisan."}), 200


@users_bp.route('/<string:username>', methods=['PUT'])
def update_user(username):
    if 'username' not in session or session['username'] != username:
        return jsonify({'message': 'Morate biti prijavljeni da biste ažurirali svoje podatke.'}), 401

    user = UserModel.query.filter_by(username=username).first()

    if not user:
        return jsonify({'message': f"Korisnik '{username}' ne postoji."}), 404

    user_data = request.get_json()
    if not user_data:
        return jsonify({"message": "Nema podataka za ažuriranje."}), 400

    # --- Ažuriranje username ---
    if "username" in user_data:
        new_username = user_data["username"]

        # Proveri da li username već postoji kod nekog drugog korisnika
        if UserModel.query.filter_by(username=new_username).first():
            return jsonify({"message": "Novi username je već zauzet."}), 400

        user.username = new_username

    # --- Ažuriranje email ---
    if "email" in user_data:
        new_email = user_data["email"]

        if UserModel.query.filter_by(email=new_email).first():
            return jsonify({"message": "Novi email je već zauzet."}), 400

        user.email = new_email

    # --- Ažuriranje password ---
    if "password" in user_data:
        new_password = user_data["password"]
        user.password = generate_password_hash(new_password)

    # Sačuvaj promene
    db.session.commit()
    session.clear()

    return jsonify({
        "message": f"Korisnik '{username}' uspešno ažuriran.",
        "updated_user": {
            "username": user.username,
            "email": user.email
        }
    }), 200


@users_bp.route('/login', methods=['POST'])
def login_user():
    login_data = request.get_json()

    # 1. Provera da li je poslat JSON i da li sadrži username i password
    # if not login_data or 'username' not in login_data or 'password' not in login_data:
    #     return jsonify({'message': 'Zahtev mora sadržati username i password.'}), 400
    # elegantnija provera
    required_fields = ('username', 'password')
    if not login_data or not all(field in login_data for field in required_fields):
        return jsonify({'message': 'Zahtev mora sadržati username i password.'}), 400

    user = UserModel.query.filter_by(username=login_data['username']).first()

    if not user:
        return jsonify({'message': f"Korisnik '{login_data['username']}' ne postoji."}), 404

    if not check_password_hash(user.password, login_data['password']):
        return jsonify({'message': 'Pogrešna lozinka.'}), 401

    # kreiranje sesije
    session['username'] = user.username

    return jsonify({
        "message": f"Korisnik '{user.username}' uspešno prijavljen.",
        "login_user": {
            "username": user.username,
            "email": user.email
        }
    }), 200


@users_bp.route('/logout', methods=['POST'])
def logout_user():
    # Provera: da li je uopšte prijavljen
    if 'username' not in session:
        return jsonify({'message': 'Niste prijavljeni.'}), 401

    session.clear()  # briše username + sve ostalo

    return jsonify({'message': 'Uspešno ste odjavljeni.'}), 200
