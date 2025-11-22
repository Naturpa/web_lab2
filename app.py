from flask import Flask, render_template, request, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Конфигурация для загрузки файлов
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2MB max file size

# Создаем папку для загрузок, если она не существует
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def mission():
    return render_template('mission.html')


@app.route('/index')
def index():
    return render_template('index.html')


@app.route('/promotion')
def promotion():
    return render_template('promotion.html')


@app.route('/image_mars')
def image_mars():
    return render_template('image_mars.html')


@app.route('/astronaut_selection', methods=['GET', 'POST'])
def astronaut_selection():
    if request.method == 'POST':
        # Обработка данных формы
        flash('Ваша заявка отправлена!', 'success')
        return redirect(url_for('astronaut_selection'))
    return render_template('astronaut_selection.html')


@app.route('/results/<nickname>/<int:level>/<float:rating>')
def results(nickname, level, rating):
    return render_template('results.html',
                           nickname=nickname,
                           level=level,
                           rating=rating)


@app.route('/photo/<nickname>', methods=['GET', 'POST'])
def photo(nickname):
    """
    Страница для загрузки фотографии участника
    """
    photo_filename = None

    if request.method == 'POST':
        # Проверяем, есть ли файл в запросе
        if 'photo' not in request.files:
            flash('Файл не выбран', 'error')
            return redirect(request.url)

        file = request.files['photo']

        # Если пользователь не выбрал файл
        if file.filename == '':
            flash('Файл не выбран', 'error')
            return redirect(request.url)

        # Проверяем расширение файла
        if not allowed_file(file.filename):
            flash('Недопустимый формат файла. Разрешены: PNG, JPG, JPEG, GIF', 'error')
            return redirect(request.url)

        # Безопасное сохранение файла
        try:
            filename = secure_filename(file.filename)
            # Получаем расширение файла
            file_extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

            if not file_extension:
                flash('Файл должен иметь расширение', 'error')
                return redirect(request.url)

            # Сохраняем файл с именем пользователя
            new_filename = f"{nickname}.{file_extension}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], new_filename)
            file.save(file_path)
            photo_filename = new_filename
            flash('Фотография успешно загружена!', 'success')

        except Exception as e:
            flash(f'Ошибка при загрузке файла: {str(e)}', 'error')

    # Проверяем, есть ли уже загруженная фотография для этого пользователя
    for ext in ALLOWED_EXTENSIONS:
        potential_file = f"{nickname}.{ext}"
        if os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], potential_file)):
            photo_filename = potential_file
            break

    return render_template('photo.html',
                           nickname=nickname,
                           photo_filename=photo_filename)


@app.route('/carousel')
def carousel():
    return render_template('carousel.html')


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8080, debug=True)
