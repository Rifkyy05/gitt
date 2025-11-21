import json
import os
from flask import Flask, render_template, jsonify, request
from app.models.user_model import User
from app.extensions import db
from dotenv import load_dotenv

# LOAD FILE .env
load_dotenv()

app = Flask(__name__)

# ==============================
# KONFIGURASI DARI .env
# ==============================
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# INIT DATABASE
db.init_app(app)

# AUTO CREATE TABLES
with app.app_context():
    db.create_all()

# ==============================
# CONTROLLER USER
# ==============================

@app.route('/user', methods=['POST'])
def create_user():
    data = request.get_json()

    new_user = User(
        full_name=data['full_name'],
        email=data['email']
    )
    new_user.set_password(data['password'])

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "User created successfully",
        "user": new_user.to_dict()
    }), 201


@app.route('/user', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])


@app.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())


@app.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()

    user.full_name = data.get('full_name', user.full_name)
    user.email = data.get('email', user.email)

    if "password" in data:
        user.set_password(data["password"])

    db.session.commit()

    return jsonify({
        "message": "User updated successfully",
        "user": user.to_dict()
    })


@app.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "User deleted successfully"})


# ==============================
# ROUTE HTML
# ==============================

with open("static/data/mahasiswa.json", "r", encoding="utf-8") as f:
    data_mahasiswa = json.load(f)

data_konten = [
    {"id": 205, "judul": "Keuntungan Menggunakan AR", "penulis": "Admin System", "kategori": "Edukasi", "tgl_terbit": "2024-05-01", "status": "Published"},
    {"id": 204, "judul": "Tren Hama Terbaru", "penulis": "Ilham", "kategori": "Berita", "tgl_terbit": "2024-06-15", "status": "Pending"},
    {"id": 203, "judul": "Analisis Tanah untuk Lahan Semangka", "penulis": "Bagoes", "kategori": "Riset", "tgl_terbit": "2024-06-01", "status": "Published"},
    {"id": 202, "judul": "Pilihan Benih Melon AlishaF1", "penulis": "Rifki", "kategori": "Produk Review", "tgl_terbit": "2024-05-28", "status": "Draft"},
    {"id": 201, "judul": "Teknik Irigasi Tepat Guna", "penulis": "Chelsea Agatha", "kategori": "Edukasi", "tgl_terbit": "2024-06-10", "status": "Published"},
]

@app.route('/')
def manajemen_konten():
    return render_template(
        'konten.html',
        contents=data_konten,
        mahasiswa=data_mahasiswa,
        total_baris=len(data_konten),
        halaman_saat_ini=1,
        total_halaman=1
    )


if __name__ == '__main__':
    app.run(debug=True)
