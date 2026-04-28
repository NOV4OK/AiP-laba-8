from flask import Flask, render_template, redirect, url_for, request, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mars_super_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mars.db'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Модели базы данных (Задание 8.4)
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    surname = db.Column(db.String(80))
    name = db.Column(db.String(80))
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(200))

class Jobs(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    team_leader = db.Column(db.Integer, db.ForeignKey('user.id'))
    job = db.Column(db.String(500))
    work_size = db.Column(db.Integer)
    collaborators = db.Column(db.String(200))
    is_finished = db.Column(db.Boolean, default=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Задание 7.1: Вывод строк
@app.route('/text_mission')
def text_mission():
    return "Миссия Колонизация Марса"

@app.route('/text_index')
def text_index():
    return "И на Марсе будут яблони цвести!"

# Задание 7.2: Реклама с картинкой
@app.route('/promotion_image')
def promotion_image():
    return render_template('promotion.html', title='Реклама')

# Задание 7.3: Анкета (старая форма)
@app.route('/astronaut_selection', methods=['GET', 'POST'])
def selection():
    if request.method == 'POST':
        return "Анкета отправлена!"
    return render_template('form.html', title='Отбор')

# Задание 7.4: Результаты отбора (динамический URL)
@app.route('/results/<nickname>/<int:level>/<float:rating>')
def results(nickname, level, rating):
    return render_template('results.html', title='Результаты', nickname=nickname, level=level, rating=rating)

# Задание 8.1: Тренировки в полёте
@app.route('/training/<prof>')
def training(prof):
    is_eng = 'инженер' in prof.lower() or 'строитель' in prof.lower()
    return render_template('training.html', title='Тренажеры', is_eng=is_eng)

# Задание 8.2: Автоматический ответ
@app.route('/answer')
@app.route('/auto_answer')
def auto_answer():
    data = {
        'title': 'Автоответ', 'surname': 'Watney', 'name': 'Mark',
        'education': 'Высшее', 'profession': 'Биолог', 'sex': 'M',
        'motivation': 'Выживание', 'ready': 'True'
    }
    return render_template('auto_answer.html', **data)

# Задание 8.4: Главная страница (Список работ)
@app.route('/')
@app.route('/index')
@app.route('/index/<title>')
def index(title="Главная"):
    jobs = Jobs.query.all()
    leaders = {u.id: f"{u.surname} {u.name}" for u in User.query.all()}
    return render_template('index.html', jobs=jobs, leaders=leaders, title=title)

# Задание 8.4: Регистрация и Вход
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        hash_pw = generate_password_hash(request.form['password'], method='pbkdf2:sha256')
        user = User(surname=request.form['surname'], name=request.form['name'],
                    email=request.form['email'], password=hash_pw)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html', title='Регистрация')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('index'))
    return render_template('login.html', title='Вход')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

# Задания 8.3 и 8.5: Управление работами
@app.route('/add_job', methods=['GET', 'POST'])
@login_required
def add_job():
    if request.method == 'POST':
        job = Jobs(team_leader=current_user.id, job=request.form['job'],
                   work_size=request.form['size'], collaborators=request.form['collab'])
        db.session.add(job)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_job.html', title='Новая работа')

@app.route('/edit_job/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_job(id):
    job = Jobs.query.get_or_404(id)
    if current_user.id != 1 and current_user.id != job.team_leader:
        abort(403)
    if request.method == 'POST':
        job.job = request.form['job']
        job.work_size = request.form['size']
        job.collaborators = request.form['collab']
        job.is_finished = request.form.get('finished') == 'on'
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('edit_job.html', job=job, title='Редактирование')

@app.route('/delete_job/<int:id>')
@login_required
def delete_job(id):
    job = Jobs.query.get_or_404(id)
    if current_user.id == 1 or current_user.id == job.team_leader:
        db.session.delete(job)
        db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(port=8080, host='127.0.0.1', debug=True)