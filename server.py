import os
import json
import hashlib
import secrets
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory, session, redirect
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "content.json")
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "img")
ALLOWED_EXT = {"png", "jpg", "jpeg", "webp", "gif", "svg"}

ADMIN_LOGIN = "admin"
ADMIN_PASSWORD = "russia2026"
SECRET_KEY = secrets.token_hex(32)

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.secret_key = SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)


def hash_pass(p: str) -> str:
    return hashlib.sha256(p.encode("utf-8")).hexdigest()


def load_data() -> dict:
    if not os.path.exists(DATA_FILE):
        return default_content()
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def default_content() -> dict:
    data = {
        "hero": {
            "badge": "Самая большая страна в мире",
            "title": "Россия: единство традиций и силы",
            "subtitle": "От Балтики до Тихого океана — бескрайние просторы, великая история и душа, которую поют в стихах."
        },
        "about": [
            "Россия — это 11 часовых поясов, более 190 народностей, вечная мерзлота и субтропики, древние кремли и мегаполисы. Байкал, Эрмитаж, Транссиб — всё это наша великая страна.",
            "Россия — это бесконечная дорога, по которой ум — пассажир, а душа — водитель, и она вечно превышает скорость.",
            "Россия — это Евразийский великан с душой нараспашку, который вечно ищет свой путь — то в Европу, то в Азию, а остаётся сам по себе, как медведь в тайге."
        ],
        "regions": [
            {"name": "Новокузнецк", "desc": "«Стальное сердце Сибири»...", "tags": ["Сибирь", "Промышленность"], "img": "img/nvkz.jpg"},
            {"name": "Золотые горы Алтай", "desc": "Место силы...", "tags": ["Природа", "Горы"], "img": "img/altai.jpg"},
            {"name": "Байкал", "desc": "Слеза планеты...", "tags": ["Природа", "Озеро"], "img": "img/baikal.jpg"},
            {"name": "Кавказ", "desc": "Горный перешеек...", "tags": ["Горы", "Природа"], "img": "img/kavkaz.jpg"},
            {"name": "Кижи", "desc": "Русская северная сказка...", "tags": ["Архитектура", "История"], "img": "img/kizi.jpg"},
            {"name": "Долина гейзеров", "desc": "Первый день творения...", "tags": ["Природа"], "img": "img/geyzer.jpg"},
            {"name": "Санкт-Петербург", "desc": "Город-призрак на болоте...", "tags": ["Культура", "Архитектура"], "img": "img/peter.jpg"},
            {"name": "Москва", "desc": "Золотые купола...", "tags": ["Столица", "История"], "img": "img/msc.jpg"}
        ],
        "cities": [
            {"name": "Казань", "desc": "Казанский Кремль, мечеть Кул-Шариф", "img": "img/kazan.jpg"},
            {"name": "Нижний Новгород", "desc": "Стрелка, кремль и Волга", "img": "img/nn.jpg"},
            {"name": "Екатеринбург", "desc": "Граница Европы и Азии", "img": "img/ekb.jpg"},
            {"name": "Владивосток", "desc": "Ворота в Тихий океан", "img": "img/vlad.jpg"},
            {"name": "Суздаль", "desc": "Жемчужина Золотого кольца", "img": "img/suzdal.jpg"},
            {"name": "Калининград", "desc": "Янтарный край", "img": "img/kalina.jpg"},
            {"name": "Псков", "desc": "Древний город, Псковский кремль", "img": "img/pskov.png"},
            {"name": "Ростов Великий", "desc": "Ростовский кремль, звоны колоколов", "img": "img/rost.jpg"}
        ],
        "holiday": {
            "title": "Главный закон страны",
            "lead": "12 декабря 1993 года на всенародном голосовании была принята Конституция Российской Федерации — основной закон, который закрепляет права и свободы человека, основы государственного устройства и ценности нашего общества.",
            "facts": [
                {"icon": "📜", "strong": "1993", "span": "год принятия"},
                {"icon": "⚖️", "strong": "137 статей", "span": "основного закона"},
                {"icon": "🇷🇺", "strong": "Высшая сила", "span": "прямое действие"},
                {"icon": "🕊️", "strong": "Права и свободы", "span": "человека — главное"}
            ]
        },
        "facts": [
            {"number": "11", "label": "часовых поясов", "sub": "от Калининграда до Камчатки", "count": 11},
            {"number": "~190", "label": "народов", "sub": "многообразие культур", "count": 190, "prefix": "~"},
            {"number": "25%", "label": "мировых лесов", "sub": "зеленые легкие", "count": 25, "suffix": "%"},
            {"number": "№1", "label": "запасы пресной воды", "sub": "озеро Байкал"}
        ],
        "map_points": []
    }
    save_data(data)
    return data


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "unauthorized"}), 401
            return redirect("/admin/login")
        return f(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:filename>")
def root_files(filename):
    full = os.path.join(BASE_DIR, filename)
    if os.path.exists(full) and os.path.isfile(full):
        return send_from_directory(BASE_DIR, filename)
    return "Not found", 404


@app.route("/admin/login", methods=["GET"])
def admin_login_page():
    return redirect("/")


@app.route("/admin/login", methods=["POST"])
def admin_login_post():
    body = request.get_json(silent=True) or request.form
    login = body.get("login", "")
    password = body.get("password", "")
    if login == ADMIN_LOGIN and hash_pass(password) == hash_pass(ADMIN_PASSWORD):
        session["admin"] = True
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "Неверный логин или пароль"}), 401


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.pop("admin", None)
    return jsonify({"ok": True})


@app.route("/api/session", methods=["GET"])
def api_session():
    return jsonify({"admin": bool(session.get("admin"))})


@app.route("/api/content", methods=["GET"])
def api_get_content():
    return jsonify(load_data())


@app.route("/api/content", methods=["POST"])
@login_required
def api_save_content():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "bad payload"}), 400
    save_data(data)
    return jsonify({"ok": True})


@app.route("/api/upload", methods=["POST"])
@login_required
def api_upload():
    f = request.files.get("file")
    if not f:
        return jsonify({"error": "no file"}), 400
    ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
    if ext not in ALLOWED_EXT:
        return jsonify({"error": "bad extension"}), 400
    name = secure_filename(f.filename)
    base, e = os.path.splitext(name)
    final = f"{base}_{secrets.token_hex(4)}{e}"
    path = os.path.join(UPLOAD_DIR, final)
    f.save(path)
    return jsonify({"ok": True, "url": f"/static/img/{final}"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)