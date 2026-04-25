from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import os
import json
from datetime import datetime
from werkzeug.utils import secure_filename
from functools import wraps

app = Flask(__name__)
app.secret_key = 'vortex-ticket-secret-key-2026'

# إعدادات رفع الملفات
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# ملفات البيانات
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)))
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
MATCHES_FILE = os.path.join(DATA_DIR, 'matches.json')
CONCERTS_FILE = os.path.join(DATA_DIR, 'concerts.json')
BOOKINGS_FILE = os.path.join(DATA_DIR, 'bookings.json')


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def load_json(filepath, default=None):
    if default is None:
        default = []
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return default


def save_json(filepath, data):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# بيانات أولية للمباريات
def init_matches():
    if not os.path.exists(MATCHES_FILE):
        matches = [
            {
                "id": 1,
                "team1": "بيراميدز",
                "team2": "المصري",
                "team1_logo": "ب",
                "team2_logo": "م",
                "date": "2026-02-18",
                "time": "19:00",
                "stadium": "ستاد 30 يونيو",
                "price": 300,
                "category": "match"
            },
            {
                "id": 2,
                "team1": "الأهلي",
                "team2": "الزمالك",
                "team1_logo": "أ",
                "team2_logo": "ز",
                "date": "2026-02-15",
                "time": "21:00",
                "stadium": "ستاد القاهرة",
                "price": 500,
                "category": "match"
            },
            {
                "id": 3,
                "team1": "الأهلي",
                "team2": "بيراميدز",
                "team1_logo": "أ",
                "team2_logo": "ب",
                "date": "2026-02-25",
                "time": "20:00",
                "stadium": "ستاد القاهرة",
                "price": 600,
                "category": "match"
            },
            {
                "id": 4,
                "team1": "الإسماعيلي",
                "team2": "سموحة",
                "team1_logo": "إ",
                "team2_logo": "س",
                "date": "2026-02-20",
                "time": "17:00",
                "stadium": "ستاد الإسماعيلية",
                "price": 200,
                "category": "match"
            }
        ]
        save_json(MATCHES_FILE, matches)


# بيانات أولية للحفلات
def init_concerts():
    if not os.path.exists(CONCERTS_FILE):
        concerts = [
            {
                "id": 1,
                "artist": "عمرو دياب",
                "image": "/static/images/amr-diab.jpg",
                "date": "2026-02-25",
                "time": "21:00",
                "venue": "المنطقة سي",
                "price": 1500,
                "category": "concert"
            },
            {
                "id": 2,
                "artist": "تامر حسني",
                "image": "/static/images/tamer-hosny.jpg",
                "date": "2026-03-01",
                "time": "20:00",
                "venue": "العلمين الجديدة",
                "price": 1200,
                "category": "concert"
            },
            {
                "id": 3,
                "artist": "شيرين",
                "image": "/static/images/sherine.jpg",
                "date": "2026-03-15",
                "time": "22:00",
                "venue": "دار الأوبرا",
                "price": 1000,
                "category": "concert"
            },
            {
                "id": 4,
                "artist": "محمد حماقي",
                "image": "/static/images/hamaki.jpg",
                "date": "2026-03-10",
                "time": "21:30",
                "venue": "ستاد القاهرة",
                "price": 800,
                "category": "concert"
            }
        ]
        save_json(CONCERTS_FILE, concerts)


init_matches()
init_concerts()


# الصفحة الرئيسية
@app.route('/')
def index():
    return render_template('index.html')


# صفحة التسجيل
@app.route('/register')
def register_page():
    return render_template('register.html')


# صفحة رفع المستندات
@app.route('/upload')
def upload_page():
    return render_template('upload.html')


# صفحة كلمة المرور
@app.route('/password')
def password_page():
    return render_template('password.html')


# لوحة التحكم
@app.route('/dashboard')
def dashboard():
    user = session.get('user')
    if not user:
        return redirect(url_for('index'))
    return render_template('dashboard.html', user=user)


# API: تسجيل المستخدم
@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('email'):
        return jsonify({"success": False, "message": "جميع الحقول مطلوبة"}), 400
    
    users = load_json(USERS_FILE, default=[])
    
    # التحقق من عدم وجود البريد مسبقاً
    for u in users:
        if u['email'] == data['email']:
            return jsonify({"success": False, "message": "البريد الإلكتروني مسجل مسبقاً"}), 400
    
    user = {
        "id": len(users) + 1,
        "name": data['name'],
        "age": data.get('age', ''),
        "email": data['email'],
        "photo": data.get('photo', ''),
        "id_card": data.get('id_card', ''),
        "favorite_team": data.get('favorite_team', ''),
        "event_type": data.get('event_type', ''),
        "created_at": datetime.now().isoformat()
    }
    
    users.append(user)
    save_json(USERS_FILE, users)
    
    session['user'] = user
    
    return jsonify({"success": True, "user": user})


# API: رفع صورة
@app.route('/api/upload-image', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({"success": False, "message": "لا يوجد ملف"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "message": "لم يتم اختيار ملف"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return jsonify({"success": True, "url": f"/static/uploads/{filename}"})
    
    return jsonify({"success": False, "message": "نوع الملف غير مسموح"}), 400


# API: تسجيل الدخول
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    password = data.get('password', '')
    
    user = session.get('user')
    
    if password == 'admin123':
        session['is_admin'] = True
        if user:
            user['role'] = 'admin'
            session['user'] = user
        return jsonify({"success": True, "role": "admin", "user": user})
    elif password == '123456':
        session['is_admin'] = False
        if user:
            user['role'] = 'user'
            session['user'] = user
        return jsonify({"success": True, "role": "user", "user": user})
    
    return jsonify({"success": False, "message": "كلمة المرور غير صحيحة"}), 401


# API: جلب المباريات
@app.route('/api/matches')
def get_matches():
    matches = load_json(MATCHES_FILE, default=[])
    return jsonify(matches)


# API: جلب الحفلات
@app.route('/api/concerts')
def get_concerts():
    concerts = load_json(CONCERTS_FILE, default=[])
    return jsonify(concerts)


# API: حجز تذكرة
@app.route('/api/book', methods=['POST'])
def book_ticket():
    data = request.get_json()
    user = session.get('user')
    
    if not user:
        return jsonify({"success": False, "message": "يجب تسجيل الدخول أولاً"}), 401
    
    bookings = load_json(BOOKINGS_FILE, default=[])
    
    booking = {
        "id": len(bookings) + 1,
        "user_id": user.get('id'),
        "user_name": user.get('name'),
        "event_id": data.get('event_id'),
        "event_type": data.get('event_type'),
        "event_name": data.get('event_name'),
        "price": data.get('price'),
        "status": "confirmed",
        "created_at": datetime.now().isoformat()
    }
    
    bookings.append(booking)
    save_json(BOOKINGS_FILE, bookings)
    
    return jsonify({"success": True, "booking": booking})


# API: جلب بيانات المستخدم
@app.route('/api/user')
def get_user():
    user = session.get('user')
    if user:
        return jsonify(user)
    return jsonify({"success": False}), 404


# API: تسجيل الخروج
@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"success": True})


# API: تحديث بيانات المستخدم
@app.route('/api/update-user', methods=['POST'])
def update_user():
    data = request.get_json()
    user = session.get('user')
    
    if not user:
        return jsonify({"success": False, "message": "غير مصرح"}), 401
    
    users = load_json(USERS_FILE, default=[])
    for i, u in enumerate(users):
        if u['id'] == user['id']:
            users[i].update(data)
            session['user'] = users[i]
            save_json(USERS_FILE, users)
            return jsonify({"success": True, "user": users[i]})
    
    return jsonify({"success": False, "message": "المستخدم غير موجود"}), 404


# API: تبديل الوضع (dark/light)
@app.route('/api/toggle-theme', methods=['POST'])
def toggle_theme():
    data = request.get_json()
    theme = data.get('theme', 'dark')
    session['theme'] = theme
    return jsonify({"success": True, "theme": theme})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
