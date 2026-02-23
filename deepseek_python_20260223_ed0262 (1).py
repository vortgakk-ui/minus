import telebot
import sqlite3
import time
import random
from telebot import types
from datetime import datetime

TOKEN = '8175699315:AAH3jqml9GYgdB3HCHN7HPd97ZUD7jxDW7o'
bot = telebot.TeleBot(TOKEN)

conn = sqlite3.connect('database.db', check_same_thread=False)
cursor = conn.cursor()

def init_db():
    # Пользователи
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            full_name TEXT DEFAULT 'Не указано',
            balance INTEGER DEFAULT 10000,
            bank INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            exp INTEGER DEFAULT 0,
            passport INTEGER DEFAULT 0,
            health INTEGER DEFAULT 100,
            hunger INTEGER DEFAULT 100,
            job_id INTEGER DEFAULT NULL,
            car_id INTEGER DEFAULT NULL,
            married_to INTEGER DEFAULT NULL,
            business_id INTEGER DEFAULT NULL,
            last_work_time INTEGER DEFAULT 0,
            last_walk_time INTEGER DEFAULT 0,
            last_interest INTEGER DEFAULT 0,
            house_id INTEGER DEFAULT NULL,
            adopted_by INTEGER DEFAULT NULL,
            phone_contacts TEXT DEFAULT '',
            army_status INTEGER DEFAULT 0,
            school_id INTEGER DEFAULT NULL,
            class_level INTEGER DEFAULT NULL,
            university_id INTEGER DEFAULT NULL,
            deferment INTEGER DEFAULT 0,
            FOREIGN KEY (job_id) REFERENCES jobs(id),
            FOREIGN KEY (car_id) REFERENCES cars(id),
            FOREIGN KEY (school_id) REFERENCES schools(id),
            FOREIGN KEY (university_id) REFERENCES schools(id)
        )
    ''')
    # Работы
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            min_level INTEGER,
            need_passport INTEGER DEFAULT 0,
            salary INTEGER,
            exp_reward INTEGER
        )
    ''')
    # Автомобили
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT,
            model TEXT,
            price INTEGER,
            fuel_consumption REAL,
            tuning_level INTEGER DEFAULT 0,
            fuel REAL DEFAULT 50
        )
    ''')
    # Бизнесы
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS businesses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            cost INTEGER,
            income_per_hour INTEGER,
            owner_id INTEGER
        )
    ''')
    # Дома
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS houses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER UNIQUE,
            type TEXT,
            price INTEGER,
            garage_capacity INTEGER DEFAULT 1,
            FOREIGN KEY (owner_id) REFERENCES users(user_id)
        )
    ''')
    # Гаражи (для нескольких машин)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS garages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER,
            car_id INTEGER,
            FOREIGN KEY (owner_id) REFERENCES users(user_id),
            FOREIGN KEY (car_id) REFERENCES cars(id)
        )
    ''')
    # Школы и университеты
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS schools (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            type TEXT,  -- 'school' или 'university'
            min_age INTEGER,
            max_age INTEGER,
            cost_per_day INTEGER,
            exp_per_day INTEGER
        )
    ''')
    # Детдом
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orphanage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER UNIQUE,
            guardian_id INTEGER DEFAULT NULL,
            FOREIGN KEY (child_id) REFERENCES users(user_id),
            FOREIGN KEY (guardian_id) REFERENCES users(user_id)
        )
    ''')
    conn.commit()

init_db()

# Заполнение таблицы работ
def populate_jobs():
    cursor.execute("SELECT COUNT(*) FROM jobs")
    if cursor.fetchone()[0] == 0:
        jobs_data = [
            ("Грузчик", "Таскать мешки, не требует квалификации", 1, 0, 500, 10),
            ("Курьер", "Развозить заказы на велосипеде", 2, 0, 800, 15),
            ("Продавец", "Работа в магазине", 3, 0, 1000, 20),
            ("Водитель такси", "Нужны права и машина", 5, 1, 1500, 25),
            ("Программист", "Писать код", 10, 1, 3000, 50),
            ("Врач", "Лечить людей", 15, 1, 4000, 60),
            ("Полицейский", "Охранять порядок", 20, 1, 5000, 75),
            ("Пожарный", "Тушить пожары", 15, 1, 4500, 70),
            ("Военный", "Служить в армии", 25, 1, 6000, 90),
            ("Учитель", "Обучать детей", 18, 1, 3500, 50),
            ("ОМОН", "Спецподразделение (только после армии)", 30, 1, 8000, 120),
            ("Бизнесмен", "Управлять компанией", 30, 1, 10000, 100)
        ]
        for job in jobs_data:
            cursor.execute('''
                INSERT INTO jobs (name, description, min_level, need_passport, salary, exp_reward)
                VALUES (?,?,?,?,?,?)
            ''', job)
        conn.commit()

populate_jobs()

# Заполнение автомобилей
def populate_cars():
    cursor.execute("SELECT COUNT(*) FROM cars")
    if cursor.fetchone()[0] == 0:
        cars_data = [
            ('Lada', 'Granta', 800000, 7.0),
            ('Lada', 'Vesta', 1200000, 7.5),
            ('Renault', 'Logan', 900000, 6.5),
            ('Hyundai', 'Solaris', 1300000, 6.8),
            ('Kia', 'Rio', 1400000, 7.2),
            ('Volkswagen', 'Polo', 1500000, 6.5),
            ('Skoda', 'Rapid', 1600000, 6.3),
            ('Toyota', 'Camry', 2800000, 9.0),
            ('BMW', '3 Series', 3500000, 8.5),
            ('BMW', '5 Series', 5500000, 9.5),
            ('BMW', 'M5 F90', 9500000, 12.5),
            ('BMW', 'M8 G90', 12500000, 14.0),
            ('Mercedes-Benz', 'E-Class', 5500000, 9.0),
            ('Mercedes-Benz', 'S-Class', 11000000, 11.0),
            ('Mercedes-Benz', 'G-Class', 15000000, 15.0),
            ('Audi', 'A6', 5000000, 8.8),
            ('Audi', 'RS7', 12000000, 13.5),
            ('Bugatti', 'Chiron', 250000000, 25.0),
            ('Lamborghini', 'Aventador', 20000000, 20.0),
            ('Ferrari', '488', 15000000, 18.0),
            ('Porsche', '911 Turbo', 12000000, 15.0),
            ('McLaren', '720S', 18000000, 17.0)
        ]
        for car in cars_data:
            cursor.execute('''
                INSERT INTO cars (brand, model, price, fuel_consumption)
                VALUES (?,?,?,?)
            ''', car)
        conn.commit()

populate_cars()

# Заполнение школ и университетов
def populate_schools():
    cursor.execute("SELECT COUNT(*) FROM schools")
    if cursor.fetchone()[0] == 0:
        schools = [
            ("Школа №1", "school", 7, 17, 200, 10),
            ("Школа №2", "school", 7, 17, 250, 12),
            ("Московский университет", "university", 18, 25, 500, 20),
            ("Технический университет", "university", 18, 25, 600, 25)
        ]
        for s in schools:
            cursor.execute('INSERT INTO schools (name, type, min_age, max_age, cost_per_day, exp_per_day) VALUES (?,?,?,?,?,?)', s)
        conn.commit()

populate_schools()

# Главное меню
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add('👤 Профиль', '💼 Работа', '🚖 Такси')
    markup.add('🚗 Машина', '🏠 Дом', '🏛️ Мэрия')
    markup.add('🎰 Казино', '🚶 Гулять', '🏫 Школа')
    markup.add('📱 Телефон', '⚔️ Военкомат', '🏦 Банк')
    markup.add('📄 Паспорт', '🍔 Еда', '🏥 Больница')
    return markup

# Функция проверки повышения уровня
def check_level_up(user_id):
    user = cursor.execute('SELECT level, exp FROM users WHERE user_id=?', (user_id,)).fetchone()
    if not user:
        return
    level, exp = user
    exp_needed = level * 100
    if exp >= exp_needed:
        new_level = level + 1
        new_exp = exp - exp_needed
        cursor.execute('UPDATE users SET level = ?, exp = ? WHERE user_id=?', (new_level, new_exp, user_id))
        conn.commit()
        bot.send_message(user_id, f"🎉 Поздравляем! Вы достигли {new_level} уровня!")

# Запрос ФИО при первом входе
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    # Проверяем, есть ли уже пользователь
    user = cursor.execute('SELECT full_name FROM users WHERE user_id=?', (user_id,)).fetchone()
    if user and user[0] != 'Не указано':
        # Уже зарегистрирован
        bot.send_message(message.chat.id,
                         f"С возвращением в Москву, {user[0]}!\n"
                         "Используйте меню для действий.",
                         reply_markup=main_menu())
    else:
        # Новый пользователь или имя не указано
        cursor.execute('''
            INSERT OR IGNORE INTO users (user_id, balance, bank, level, exp, passport, health, hunger)
            VALUES (?, 10000, 0, 1, 0, 0, 100, 100)
        ''', (user_id,))
        conn.commit()
        # Добавляем в детдом, если возраст (уровень) меньше 18
        age = 1  # новый пользователь всегда 1 уровня
        if age < 18:
            cursor.execute('INSERT OR IGNORE INTO orphanage (child_id) VALUES (?)', (user_id,))
            conn.commit()
        bot.send_message(message.chat.id, "Добро пожаловать в Москву! Вы приехали из другого города. Для начала представьтесь: введите ваше ФИО (например, Иванов Иван Иванович):")
        bot.register_next_step_handler(message, set_full_name)

def set_full_name(message):
    user_id = message.from_user.id
    full_name = message.text.strip()
    if len(full_name) < 3:
        bot.send_message(message.chat.id, "Слишком короткое имя. Попробуйте ещё раз:")
        bot.register_next_step_handler(message, set_full_name)
        return
    cursor.execute('UPDATE users SET full_name=? WHERE user_id=?', (full_name, user_id))
    conn.commit()
    bot.send_message(message.chat.id,
                     f"Очень приятно, {full_name}!\n"
                     "Теперь вы полноценный житель Москвы. У вас 10 000 ₽ наличными. Зарабатывайте, повышайте уровень, покупайте машины и недвижимость!",
                     reply_markup=main_menu())

# Профиль
@bot.message_handler(func=lambda m: m.text == '👤 Профиль')
def profile(message):
    user_id = message.from_user.id
    user = cursor.execute('''
        SELECT full_name, balance, bank, level, exp, passport, health, hunger, job_id, car_id, married_to, house_id, army_status, school_id, class_level, university_id
        FROM users WHERE user_id=?
    ''', (user_id,)).fetchone()
    if not user:
        bot.send_message(message.chat.id, "Сначала введите /start")
        return
    full_name, balance, bank, level, exp, passport, health, hunger, job_id, car_id, married, house_id, army_status, school_id, class_level, university_id = user

    car_info = "Нет"
    if car_id:
        car = cursor.execute('SELECT brand, model FROM cars WHERE id=?', (car_id,)).fetchone()
        if car:
            car_info = f"{car[0]} {car[1]}"

    job_info = "Безработный"
    if job_id:
        job = cursor.execute('SELECT name FROM jobs WHERE id=?', (job_id,)).fetchone()
        if job:
            job_info = job[0]

    spouse_info = "Нет"
    if married:
        spouse_info = f"ID {married}"

    house_info = "Нет"
    if house_id:
        house = cursor.execute('SELECT type FROM houses WHERE id=?', (house_id,)).fetchone()
        if house:
            house_info = house[0]

    # Статус армии
    army_status_text = ["Не служил", "В армии", "Отслужил"][army_status]

    # Образование
    edu_info = "Нет"
    if school_id:
        school = cursor.execute('SELECT name FROM schools WHERE id=?', (school_id,)).fetchone()
        if school:
            edu_info = f"{school[0]}, {class_level} класс"
    elif university_id:
        uni = cursor.execute('SELECT name FROM schools WHERE id=?', (university_id,)).fetchone()
        if uni:
            edu_info = f"{uni[0]}, студент"

    exp_needed = level * 100
    exp_progress = f"{exp}/{exp_needed}"

    text = (f"👤 {full_name}\n"
            f"💰 Наличные: {balance} ₽\n"
            f"🏦 Банк: {bank} ₽\n"
            f"📊 Возраст: {level} (опыт: {exp_progress})\n"
            f"🆔 Паспорт: {'✅ Есть' if passport else '❌ Нет'}\n"
            f"❤️ Здоровье: {health}%\n"
            f"🍔 Голод: {hunger}%\n"
            f"💼 Работа: {job_info}\n"
            f"🚗 Машина: {car_info}\n"
            f"🏠 Дом: {house_info}\n"
            f"💍 Супруг(а): {spouse_info}\n"
            f"⚔️ Армия: {army_status_text}\n"
            f"📚 Образование: {edu_info}")
    bot.send_message(message.chat.id, text)

# Работа (меню)
@bot.message_handler(func=lambda m: m.text == '💼 Работа')
def work_menu(message):
    user_id = message.from_user.id
    user = cursor.execute('SELECT level, passport, job_id, last_work_time, army_status FROM users WHERE user_id=?', (user_id,)).fetchone()
    if not user:
        return
    level, passport, current_job_id, last_work, army_status = user

    if army_status == 1:
        bot.send_message(message.chat.id, "Вы в армии, нельзя работать на гражданских работах.")
        return

    jobs = cursor.execute('''
        SELECT id, name, description, salary, exp_reward
        FROM jobs
        WHERE min_level <= ?
    ''', (level,)).fetchall()

    # Фильтруем по паспорту и армии
    available = []
    for job in jobs:
        job_id, name, desc, salary, exp_reward = job
        need_passport = cursor.execute('SELECT need_passport FROM jobs WHERE id=?', (job_id,)).fetchone()[0]
        if need_passport and not passport:
            continue
        if name == 'ОМОН' and army_status != 2:
            continue
        available.append(job)

    if not available:
        bot.send_message(message.chat.id, "Нет доступных работ. Повышайте уровень или получите паспорт.")
        return

    markup = types.InlineKeyboardMarkup()
    for job in available:
        job_id, name, desc, salary, exp_reward = job
        btn_text = f"{name} (💰{salary}₽, ✨{exp_reward} exp)"
        markup.add(types.InlineKeyboardButton(btn_text, callback_data=f"job_{job_id}"))
    if current_job_id:
        markup.add(types.InlineKeyboardButton("📋 Моя работа", callback_data="my_job"))
    markup.add(types.InlineKeyboardButton("🔨 Работать сейчас", callback_data="work_now"))

    bot.send_message(message.chat.id, "Выберите профессию или действие:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('job_'))
def set_job(call):
    job_id = int(call.data.split('_')[1])
    user_id = call.from_user.id
    job = cursor.execute('SELECT min_level, need_passport FROM jobs WHERE id=?', (job_id,)).fetchone()
    if not job:
        bot.answer_callback_query(call.id, "Работа не найдена")
        return
    min_level, need_passport = job
    user = cursor.execute('SELECT level, passport FROM users WHERE user_id=?', (user_id,)).fetchone()
    if user[0] < min_level or (need_passport and not user[1]):
        bot.answer_callback_query(call.id, "Эта работа вам пока недоступна!")
        return
    cursor.execute('UPDATE users SET job_id=? WHERE user_id=?', (job_id, user_id))
    conn.commit()
    bot.answer_callback_query(call.id, "Профессия установлена!")
    bot.edit_message_text("✅ Профессия успешно выбрана!", call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda call: call.data == 'my_job')
def my_job(call):
    user_id = call.from_user.id
    user = cursor.execute('SELECT job_id, last_work_time FROM users WHERE user_id=?', (user_id,)).fetchone()
    if not user or not user[0]:
        bot.answer_callback_query(call.id, "У вас нет работы!")
        return
    job_id, last_work = user
    job = cursor.execute('SELECT name, description, salary, exp_reward FROM jobs WHERE id=?', (job_id,)).fetchone()
    if not job:
        return
    name, desc, salary, exp_reward = job
    now = int(time.time())
    if last_work and (now - last_work) < 3600:
        next_time = datetime.fromtimestamp(last_work + 3600).strftime("%H:%M:%S")
        status = f"⏳ Смена ещё не закончилась. Следующая работа доступна после {next_time}"
    else:
        status = "✅ Можно приступать к работе (команда 'Работать сейчас')"
    text = (f"📋 Ваша профессия: {name}\n"
            f"{desc}\n"
            f"💰 Зарплата за смену: {salary} ₽\n"
            f"✨ Опыт за смену: {exp_reward}\n"
            f"{status}")
    bot.send_message(call.message.chat.id, text)

# Работать сейчас (выполнить смену) — исправлено
@bot.callback_query_handler(func=lambda call: call.data == 'work_now')
def work_now(call):
    user_id = call.from_user.id
    user = cursor.execute('SELECT job_id, last_work_time, health, hunger, army_status FROM users WHERE user_id=?', (user_id,)).fetchone()
    if not user or not user[0]:
        bot.answer_callback_query(call.id, "Сначала выберите профессию!")
        return
    job_id, last_work, health, hunger, army_status = user
    now = int(time.time())

    if army_status == 1:
        bot.send_message(call.message.chat.id, "Вы в армии и не можете работать.")
        return

    if last_work and (now - last_work) < 3600:
        remaining = 3600 - (now - last_work)
        minutes = remaining // 60
        bot.answer_callback_query(call.id, f"Работать можно будет через {minutes} мин.")
        return

    if health < 20:
        bot.send_message(call.message.chat.id, "Вы слишком больны, чтобы работать! Сходите в больницу.")
        return
    if hunger < 20:
        bot.send_message(call.message.chat.id, "Вы слишком голодны! Сначала поешьте.")
        return

    job = cursor.execute('SELECT salary, exp_reward FROM jobs WHERE id=?', (job_id,)).fetchone()
    if not job:
        return
    salary, exp_reward = job

    new_health = max(0, health - random.randint(5, 15))
    new_hunger = max(0, hunger - random.randint(10, 20))

    cursor.execute('''
        UPDATE users
        SET balance = balance + ?,
            exp = exp + ?,
            last_work_time = ?,
            health = ?,
            hunger = ?
        WHERE user_id = ?
    ''', (salary, exp_reward, now, new_health, new_hunger, user_id))
    conn.commit()

    check_level_up(user_id)

    bot.send_message(call.message.chat.id, f"✅ Вы отработали смену!\n"
                                           f"💰 Заработано: {salary} ₽\n"
                                           f"✨ Получено опыта: {exp_reward}\n"
                                           f"❤️ Здоровье: {new_health}\n"
                                           f"🍔 Голод: {new_hunger}")

# Паспорт
@bot.message_handler(func=lambda m: m.text == '📄 Паспорт')
def passport_menu(message):
    user_id = message.from_user.id
    passport = cursor.execute('SELECT passport FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if passport:
        bot.send_message(message.chat.id, "У вас уже есть паспорт.")
        return
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💰 Получить паспорт (1000 ₽)", callback_data="buy_passport"))
    bot.send_message(message.chat.id, "Паспорт нужен для некоторых работ. Стоимость оформления: 1000 ₽.", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'buy_passport')
def buy_passport(call):
    user_id = call.from_user.id
    balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if balance < 1000:
        bot.answer_callback_query(call.id, "Недостаточно средств!")
        return
    cursor.execute('UPDATE users SET balance = balance - 1000, passport = 1 WHERE user_id=?', (user_id,))
    conn.commit()
    bot.answer_callback_query(call.id, "Паспорт получен!")
    bot.edit_message_text("✅ Паспорт успешно оформлен!", call.message.chat.id, call.message.message_id)

# Банк
@bot.message_handler(func=lambda m: m.text == '🏦 Банк')
def bank_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💰 Положить", callback_data="bank_deposit"))
    markup.add(types.InlineKeyboardButton("💸 Снять", callback_data="bank_withdraw"))
    markup.add(types.InlineKeyboardButton("📊 Баланс", callback_data="bank_balance"))
    markup.add(types.InlineKeyboardButton("📈 Проценты (ежедневно)", callback_data="bank_interest"))
    bot.send_message(message.chat.id, "Управление банковским счётом:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('bank_'))
def bank_handler(call):
    user_id = call.from_user.id
    action = call.data.split('_')[1]

    if action == "balance":
        bank = cursor.execute('SELECT bank FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
        bot.answer_callback_query(call.id, f"На счету: {bank} ₽")
        bot.send_message(call.message.chat.id, f"🏦 Ваш банковский счёт: {bank} ₽")

    elif action == "deposit":
        bot.send_message(call.message.chat.id, "Введите сумму для внесения на счёт:")
        bot.register_next_step_handler(call.message, process_deposit)

    elif action == "withdraw":
        bot.send_message(call.message.chat.id, "Введите сумму для снятия со счёта:")
        bot.register_next_step_handler(call.message, process_withdraw)

    elif action == "interest":
        user = cursor.execute('SELECT bank, last_interest FROM users WHERE user_id=?', (user_id,)).fetchone()
        if not user:
            return
        bank, last_interest = user
        now = datetime.now().date()
        if last_interest:
            last_date = datetime.fromtimestamp(last_interest).date()
        else:
            last_date = None

        if last_date != now:
            interest = bank // 100
            cursor.execute('UPDATE users SET bank = bank + ?, last_interest = ? WHERE user_id=?', (interest, int(time.time()), user_id))
            conn.commit()
            bot.send_message(call.message.chat.id, f"📈 Вам начислены проценты: +{interest} ₽")
        else:
            bot.send_message(call.message.chat.id, "Вы уже получали проценты сегодня.")

def process_deposit(message):
    try:
        amount = int(message.text)
        if amount <= 0:
            raise ValueError
        user_id = message.from_user.id
        balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
        if balance < amount:
            bot.send_message(message.chat.id, "Недостаточно наличных!")
            return
        cursor.execute('UPDATE users SET balance = balance - ?, bank = bank + ? WHERE user_id=?', (amount, amount, user_id))
        conn.commit()
        bot.send_message(message.chat.id, f"✅ Внесено {amount} ₽ на счёт.")
    except ValueError:
        bot.send_message(message.chat.id, "Введите корректное число.")

def process_withdraw(message):
    try:
        amount = int(message.text)
        if amount <= 0:
            raise ValueError
        user_id = message.from_user.id
        bank = cursor.execute('SELECT bank FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
        if bank < amount:
            bot.send_message(message.chat.id, "Недостаточно средств на счету!")
            return
        cursor.execute('UPDATE users SET bank = bank - ?, balance = balance + ? WHERE user_id=?', (amount, amount, user_id))
        conn.commit()
        bot.send_message(message.chat.id, f"✅ Снято {amount} ₽. Получите наличные.")
    except ValueError:
        bot.send_message(message.chat.id, "Введите корректное число.")

# Еда
@bot.message_handler(func=lambda m: m.text == '🍔 Еда')
def food_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🍕 Пицца (200 ₽, +30 голода)", callback_data="food_pizza"))
    markup.add(types.InlineKeyboardButton("🍔 Бургер (150 ₽, +25 голода)", callback_data="food_burger"))
    markup.add(types.InlineKeyboardButton("🥗 Салат (100 ₽, +20 голода)", callback_data="food_salad"))
    bot.send_message(message.chat.id, "Выберите еду:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('food_'))
def buy_food(call):
    food = call.data.split('_')[1]
    prices = {"pizza": (200, 30), "burger": (150, 25), "salad": (100, 20)}
    if food not in prices:
        return
    cost, gain = prices[food]
    user_id = call.from_user.id
    balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if balance < cost:
        bot.answer_callback_query(call.id, "Недостаточно денег!")
        return
    cursor.execute('UPDATE users SET balance = balance - ?, hunger = MIN(100, hunger + ?) WHERE user_id=?', (cost, gain, user_id))
    conn.commit()
    bot.answer_callback_query(call.id, f"Вы купили {food}! Голод восстановлен.")
    bot.edit_message_text(f"✅ Вы поели. Голод +{gain}.", call.message.chat.id, call.message.message_id)

# Больница
@bot.message_handler(func=lambda m: m.text == '🏥 Больница')
def hospital_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💊 Лечение (500 ₽, +50 здоровья)", callback_data="hospital_treat"))
    bot.send_message(message.chat.id, "Добро пожаловать в больницу.", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'hospital_treat')
def treat(call):
    user_id = call.from_user.id
    balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if balance < 500:
        bot.answer_callback_query(call.id, "Недостаточно денег!")
        return
    cursor.execute('UPDATE users SET balance = balance - 500, health = MIN(100, health + 50) WHERE user_id=?', (user_id,))
    conn.commit()
    bot.answer_callback_query(call.id, "Вы прошли лечение. Здоровье +50.")
    bot.edit_message_text("✅ Лечение завершено.", call.message.chat.id, call.message.message_id)

# Такси
@bot.message_handler(func=lambda m: m.text == '🚖 Такси')
def taxi(message):
    user_id = message.from_user.id
    user = cursor.execute('SELECT car_id, balance FROM users WHERE user_id=?', (user_id,)).fetchone()
    if not user or not user[0]:
        bot.send_message(message.chat.id, "У вас нет машины! Сначала купите её.")
        return
    car_id = user[0]
    car = cursor.execute('SELECT fuel, fuel_consumption, tuning_level FROM cars WHERE id=?', (car_id,)).fetchone()
    if not car:
        return
    fuel, consumption, tuning = car
    if fuel <= consumption * 0.1:
        bot.send_message(message.chat.id, "⚠️ Мало топлива! Заправьтесь.")
        return
    income = 500 + tuning * 100
    cursor.execute('UPDATE cars SET fuel = fuel - ? WHERE id=?', (consumption, car_id))
    cursor.execute('UPDATE users SET balance = balance + ?, exp = exp + 5 WHERE user_id=?', (income, user_id))
    conn.commit()
    check_level_up(user_id)
    bot.send_message(message.chat.id, f"✅ Поездка выполнена! Заработано {income} ₽ и 5 опыта.")

# Машина
@bot.message_handler(func=lambda m: m.text == '🚗 Машина')
def car_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Купить машину", callback_data='buy_car'))
    markup.add(types.InlineKeyboardButton("Моя машина", callback_data='my_car'))
    markup.add(types.InlineKeyboardButton("Заправить", callback_data='fuel_car'))
    markup.add(types.InlineKeyboardButton("Тюнинг", callback_data='tune_car'))
    bot.send_message(message.chat.id, "Управление автомобилем:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'buy_car')
def show_cars(call):
    cars = cursor.execute('SELECT id, brand, model, price FROM cars').fetchall()
    text = "Доступные автомобили:\n"
    for car in cars:
        text += f"{car[0]}. {car[1]} {car[2]} — {car[3]} ₽\n"
    bot.send_message(call.message.chat.id, text + "\nВведите ID машины, которую хотите купить:")
    bot.register_next_step_handler(call.message, process_buy_car)

def process_buy_car(message):
    try:
        car_id = int(message.text)
        user_id = message.from_user.id
        car = cursor.execute('SELECT price FROM cars WHERE id=?', (car_id,)).fetchone()
        if not car:
            bot.send_message(message.chat.id, "Машина с таким ID не найдена.")
            return
        price = car[0]
        balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
        if balance < price:
            bot.send_message(message.chat.id, "Недостаточно средств!")
            return
        if cursor.execute('SELECT car_id FROM users WHERE user_id=?', (user_id,)).fetchone()[0]:
            bot.send_message(message.chat.id, "У вас уже есть машина. Продажа пока не реализована.")
            return
        cursor.execute('UPDATE users SET balance = balance - ?, car_id = ? WHERE user_id=?', (price, car_id, user_id))
        conn.commit()
        bot.send_message(message.chat.id, f"Поздравляем! Вы купили машину за {price} ₽.")
    except ValueError:
        bot.send_message(message.chat.id, "Пожалуйста, введите число.")

@bot.callback_query_handler(func=lambda call: call.data == 'my_car')
def my_car(call):
    user_id = call.from_user.id
    car_id = cursor.execute('SELECT car_id FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if not car_id:
        bot.answer_callback_query(call.id, "У вас нет машины!")
        return
    car = cursor.execute('SELECT brand, model, fuel, tuning_level FROM cars WHERE id=?', (car_id,)).fetchone()
    if not car:
        return
    brand, model, fuel, tuning = car
    text = f"🚗 {brand} {model}\n⛽ Топливо: {fuel:.1f} л\n🔧 Тюнинг: {tuning} уровень"
    bot.send_message(call.message.chat.id, text)

@bot.callback_query_handler(func=lambda call: call.data == 'fuel_car')
def fuel_car(call):
    user_id = call.from_user.id
    car_id = cursor.execute('SELECT car_id FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if not car_id:
        bot.answer_callback_query(call.id, "У вас нет машины!")
        return
    car = cursor.execute('SELECT fuel FROM cars WHERE id=?', (car_id,)).fetchone()
    current_fuel = car[0]
    price_per_liter = 55
    max_fuel = 80
    needed = max_fuel - current_fuel
    if needed <= 0:
        bot.send_message(call.message.chat.id, "Бак уже полный.")
        return
    cost = needed * price_per_liter
    balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if balance < cost:
        bot.send_message(call.message.chat.id, "Недостаточно денег для полной заправки. Сколько литров заправить?")
        bot.register_next_step_handler(call.message, partial_fuel, car_id, price_per_liter)
    else:
        cursor.execute('UPDATE cars SET fuel = ? WHERE id=?', (max_fuel, car_id))
        cursor.execute('UPDATE users SET balance = balance - ? WHERE user_id=?', (cost, user_id))
        conn.commit()
        bot.send_message(call.message.chat.id, f"⛽ Заправлено {needed} л. Списанно {cost} ₽.")

def partial_fuel(message, car_id, price_per_liter):
    try:
        liters = float(message.text)
        if liters <= 0:
            bot.send_message(message.chat.id, "Некорректное значение.")
            return
        car = cursor.execute('SELECT fuel FROM cars WHERE id=?', (car_id,)).fetchone()
        max_fuel = 80
        new_fuel = min(max_fuel, car[0] + liters)
        actual_liters = new_fuel - car[0]
        if actual_liters <= 0:
            bot.send_message(message.chat.id, "Бак и так полон.")
            return
        cost = actual_liters * price_per_liter
        balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (message.from_user.id,)).fetchone()[0]
        if balance < cost:
            bot.send_message(message.chat.id, "Недостаточно средств.")
            return
        cursor.execute('UPDATE cars SET fuel = ? WHERE id=?', (new_fuel, car_id))
        cursor.execute('UPDATE users SET balance = balance - ? WHERE user_id=?', (cost, message.from_user.id))
        conn.commit()
        bot.send_message(message.chat.id, f"⛽ Заправлено {actual_liters} л. Списанно {cost} ₽.")
    except ValueError:
        bot.send_message(message.chat.id, "Введите число.")

@bot.callback_query_handler(func=lambda call: call.data == 'tune_car')
def tune_car(call):
    user_id = call.from_user.id
    car_id = cursor.execute('SELECT car_id FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if not car_id:
        bot.answer_callback_query(call.id, "У вас нет машины!")
        return
    tuning_level = cursor.execute('SELECT tuning_level FROM cars WHERE id=?', (car_id,)).fetchone()[0]
    cost = (tuning_level + 1) * 50000
    balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if balance < cost:
        bot.send_message(call.message.chat.id, "Недостаточно денег.")
        return
    cursor.execute('UPDATE cars SET tuning_level = tuning_level + 1 WHERE id=?', (car_id,))
    cursor.execute('UPDATE users SET balance = balance - ? WHERE user_id=?', (cost, user_id))
    conn.commit()
    bot.send_message(call.message.chat.id, f"✅ Тюнинг выполнен! Уровень теперь {tuning_level+1}. Потрачено {cost} ₽.")

# Дом
@bot.message_handler(func=lambda m: m.text == '🏠 Дом')
def house_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🏠 Купить дом", callback_data="buy_house"))
    markup.add(types.InlineKeyboardButton("🚗 Мой гараж", callback_data="my_garage"))
    markup.add(types.InlineKeyboardButton("🏠 Мой дом", callback_data="my_house"))
    bot.send_message(message.chat.id, "Управление недвижимостью:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'buy_house')
def buy_house_menu(call):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Квартира (1 000 000 ₽, гараж 1 место)", callback_data="buy_house_flat"))
    markup.add(types.InlineKeyboardButton("Дом (5 000 000 ₽, гараж 2 места)", callback_data="buy_house_house"))
    markup.add(types.InlineKeyboardButton("Особняк (20 000 000 ₽, гараж 4 места)", callback_data="buy_house_mansion"))
    bot.send_message(call.message.chat.id, "Выберите тип жилья:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('buy_house_'))
def process_buy_house(call):
    house_type = call.data.split('_')[2]  # flat, house, mansion
    prices = {"flat": 1000000, "house": 5000000, "mansion": 20000000}
    garage_cap = {"flat": 1, "house": 2, "mansion": 4}
    price = prices[house_type]
    user_id = call.from_user.id
    existing = cursor.execute('SELECT id FROM houses WHERE owner_id=?', (user_id,)).fetchone()
    if existing:
        bot.answer_callback_query(call.id, "У вас уже есть дом!")
        return
    balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if balance < price:
        bot.answer_callback_query(call.id, "Недостаточно средств!")
        return
    cursor.execute('INSERT INTO houses (owner_id, type, price, garage_capacity) VALUES (?,?,?,?)', 
                   (user_id, house_type, price, garage_cap[house_type]))
    cursor.execute('UPDATE users SET balance = balance - ?, house_id = last_insert_rowid() WHERE user_id=?', (price, user_id))
    conn.commit()
    bot.answer_callback_query(call.id, "Поздравляем с покупкой!")
    bot.edit_message_text(f"✅ Вы купили {house_type} за {price} ₽!", call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda call: call.data == 'my_house')
def my_house(call):
    user_id = call.from_user.id
    house = cursor.execute('SELECT type, garage_capacity FROM houses WHERE owner_id=?', (user_id,)).fetchone()
    if not house:
        bot.send_message(call.message.chat.id, "У вас нет дома.")
        return
    house_type, garage_cap = house
    bot.send_message(call.message.chat.id, f"🏠 Ваш дом: {house_type}\n🚗 Вместимость гаража: {garage_cap} машин(ы)")

@bot.callback_query_handler(func=lambda call: call.data == 'my_garage')
def my_garage(call):
    # Пока заглушка, так как несколько машин не реализовано
    bot.send_message(call.message.chat.id, "В гараже пока ничего нет (функция в разработке).")

# Казино
@bot.message_handler(func=lambda m: m.text == '🎰 Казино')
def casino_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🎲 Рулетка (красное/черное)", callback_data="casino_roulette"))
    bot.send_message(message.chat.id, "Добро пожаловать в казино! Выберите игру:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'casino_roulette')
def casino_roulette(call):
    bot.send_message(call.message.chat.id, "Введите ставку и цвет (красное/черное) в формате: ставка цвет\nНапример: 100 красное")
    bot.register_next_step_handler(call.message, process_roulette)

def process_roulette(message):
    try:
        parts = message.text.split()
        if len(parts) != 2:
            raise ValueError
        bet = int(parts[0])
        color = parts[1].lower()
        if color not in ['красное', 'черное']:
            raise ValueError
        user_id = message.from_user.id
        balance = cursor.execute('SELECT balance FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
        if bet <= 0 or bet > balance:
            bot.send_message(message.chat.id, "Неверная сумма ставки или недостаточно средств.")
            return
        # Списываем ставку
        cursor.execute('UPDATE users SET balance = balance - ? WHERE user_id=?', (bet, user_id))
        conn.commit()
        result = random.choice(['красное', 'черное'])
        if result == color:
            win = bet * 2
            cursor.execute('UPDATE users SET balance = balance + ? WHERE user_id=?', (win, user_id))
            conn.commit()
            bot.send_message(message.chat.id, f"🎲 Выпало {result}! Вы выиграли {win} ₽!")
        else:
            bot.send_message(message.chat.id, f"🎲 Выпало {result}! Вы проиграли {bet} ₽.")
    except:
        bot.send_message(message.chat.id, "Неверный формат. Попробуйте ещё раз.")

# Гулять
@bot.message_handler(func=lambda m: m.text == '🚶 Гулять')
def walk(message):
    user_id = message.from_user.id
    user = cursor.execute('SELECT last_walk_time FROM users WHERE user_id=?', (user_id,)).fetchone()
    now = int(time.time())
    if user[0] and (now - user[0]) < 3600:
        remaining = 3600 - (now - user[0])
        minutes = remaining // 60
        bot.send_message(message.chat.id, f"Вы уже гуляли недавно. Следующая прогулка через {minutes} мин.")
        return
    found = random.randint(100, 1000)
    cursor.execute('UPDATE users SET balance = balance + ?, last_walk_time = ? WHERE user_id=?', (found, now, user_id))
    conn.commit()
    bot.send_message(message.chat.id, f"🚶 Вы пошли гулять и нашли {found} ₽!")

# Школа
@bot.message_handler(func=lambda m: m.text == '🏫 Школа')
def school_menu(message):
    user_id = message.from_user.id
    age = cursor.execute('SELECT level FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    # Проверим, учится ли уже где-то
    user = cursor.execute('SELECT school_id, class_level, university_id FROM users WHERE user_id=?', (user_id,)).fetchone()
    if user[0] or user[2]:
        # Уже учится
        if user[0]:
            school = cursor.execute('SELECT name FROM schools WHERE id=?', (user[0],)).fetchone()
            text = f"Вы уже учитесь в {school[0]}, {user[1]} класс."
        else:
            uni = cursor.execute('SELECT name FROM schools WHERE id=?', (user[2],)).fetchone()
            text = f"Вы уже учитесь в {uni[0]} (студент)."
        bot.send_message(message.chat.id, text)
        return

    # Предлагаем выбрать учебное заведение
    schools = cursor.execute('SELECT id, name, type, cost_per_day, exp_per_day FROM schools WHERE min_age <= ? AND max_age >= ?', (age, age)).fetchall()
    if not schools:
        bot.send_message(message.chat.id, "Для вашего возраста нет подходящих учебных заведений.")
        return

    markup = types.InlineKeyboardMarkup()
    for s in schools:
        btn_text = f"{s[1]} ({s[3]}₽/день, {s[4]} exp)"
        markup.add(types.InlineKeyboardButton(btn_text, callback_data=f"enroll_{s[0]}"))
    bot.send_message(message.chat.id, "Выберите учебное заведение для поступления:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('enroll_'))
def enroll(call):
    school_id = int(call.data.split('_')[1])
    user_id = call.from_user.id
    school = cursor.execute('SELECT type, min_age, max_age FROM schools WHERE id=?', (school_id,)).fetchone()
    if not school:
        bot.answer_callback_query(call.id, "Ошибка")
        return
    s_type, min_age, max_age = school
    age = cursor.execute('SELECT level FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if age < min_age or age > max_age:
        bot.answer_callback_query(call.id, "Ваш возраст не подходит для этого заведения!")
        return

    if s_type == 'school':
        # Запрашиваем класс
        bot.send_message(call.message.chat.id, "Введите класс (1-11), в который хотите поступить:")
        bot.register_next_step_handler(call.message, process_school_class, school_id)
    else:  # university
        cursor.execute('UPDATE users SET university_id=? WHERE user_id=?', (school_id, user_id))
        conn.commit()
        bot.answer_callback_query(call.id, "Вы поступили в университет!")
        bot.edit_message_text("✅ Вы зачислены в университет.", call.message.chat.id, call.message.message_id)

def process_school_class(message, school_id):
    try:
        class_level = int(message.text)
        if class_level < 1 or class_level > 11:
            raise ValueError
        user_id = message.from_user.id
        cursor.execute('UPDATE users SET school_id=?, class_level=? WHERE user_id=?', (school_id, class_level, user_id))
        conn.commit()
        bot.send_message(message.chat.id, f"✅ Вы поступили в школу, {class_level} класс.")
    except:
        bot.send_message(message.chat.id, "Неверный класс. Попробуйте снова через меню.")

# Телефон
@bot.message_handler(func=lambda m: m.text == '📱 Телефон')
def phone_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📇 Мои контакты", callback_data="phone_contacts"))
    markup.add(types.InlineKeyboardButton("➕ Добавить контакт", callback_data="phone_add"))
    bot.send_message(message.chat.id, "Ваш телефон:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'phone_contacts')
def phone_contacts(call):
    user_id = call.from_user.id
    contacts = cursor.execute('SELECT phone_contacts FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if not contacts:
        bot.send_message(call.message.chat.id, "У вас нет сохранённых контактов.")
        return
    contact_list = contacts.split(',')
    text = "📇 Ваши контакты:\n"
    for cid in contact_list:
        if cid:
            name = cursor.execute('SELECT full_name FROM users WHERE user_id=?', (int(cid),)).fetchone()
            if name:
                text += f"• {name[0]} (ID: {cid})\n"
    bot.send_message(call.message.chat.id, text)

@bot.callback_query_handler(func=lambda call: call.data == 'phone_add')
def phone_add(call):
    bot.send_message(call.message.chat.id, "Введите ID пользователя, которого хотите добавить в контакты:")
    bot.register_next_step_handler(call.message, process_add_contact)

def process_add_contact(message):
    try:
        target_id = int(message.text)
        user_id = message.from_user.id
        if target_id == user_id:
            bot.send_message(message.chat.id, "Нельзя добавить самого себя.")
            return
        # Проверим, существует ли пользователь
        target = cursor.execute('SELECT user_id FROM users WHERE user_id=?', (target_id,)).fetchone()
        if not target:
            bot.send_message(message.chat.id, "Пользователь с таким ID не найден.")
            return
        # Получим текущие контакты
        contacts = cursor.execute('SELECT phone_contacts FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
        if contacts:
            contact_list = contacts.split(',')
            if str(target_id) in contact_list:
                bot.send_message(message.chat.id, "Этот контакт уже есть.")
                return
            new_contacts = contacts + f",{target_id}"
        else:
            new_contacts = str(target_id)
        cursor.execute('UPDATE users SET phone_contacts=? WHERE user_id=?', (new_contacts, user_id))
        conn.commit()
        bot.send_message(message.chat.id, f"✅ Пользователь {target_id} добавлен в контакты.")
    except ValueError:
        bot.send_message(message.chat.id, "Введите корректный ID.")

# Военкомат
@bot.message_handler(func=lambda m: m.text == '⚔️ Военкомат')
def voenkomat(message):
    user_id = message.from_user.id
    age = cursor.execute('SELECT level FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    army_status = cursor.execute('SELECT army_status FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if army_status == 2:
        bot.send_message(message.chat.id, "Вы уже отслужили.")
        return
    if army_status == 1:
        bot.send_message(message.chat.id, "Вы сейчас в армии. Осталось служить... (функция в разработке)")
        return
    if age < 18:
        bot.send_message(message.chat.id, f"Вам ещё нет 18. До призыва {18-age} лет.")
        return
    # Проверим, учится ли в университете (отсрочка)
    uni = cursor.execute('SELECT university_id FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if uni:
        bot.send_message(message.chat.id, "У вас отсрочка по учёбе в университете. Чтобы пойти в армию, сначала отчислитесь.")
        return
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ Пойти служить", callback_data="army_go"))
    bot.send_message(message.chat.id, "Вам пора служить. Выберите действие:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'army_go')
def army_go(call):
    user_id = call.from_user.id
    cursor.execute('UPDATE users SET army_status=1, job_id=NULL WHERE user_id=?', (user_id,))
    conn.commit()
    bot.edit_message_text("Вы призваны в армию! Теперь вы служите. Во время службы нельзя работать на гражданских работах, но вы будете получать довольствие (1000 ₽ в день). Чтобы уволиться, нужно отслужить 30 дней (пока не реализовано).",
                          call.message.chat.id, call.message.message_id)

# Мэрия
@bot.message_handler(func=lambda m: m.text == '🏛️ Мэрия')
def city_hall(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💍 ЗАГС (брак/развод)", callback_data="city_zags"))
    markup.add(types.InlineKeyboardButton("👮 Госслужба", callback_data="city_govjob"))
    markup.add(types.InlineKeyboardButton("👶 Детдом", callback_data="city_orphanage"))
    bot.send_message(message.chat.id, "Мэрия города:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'city_zags')
def zags_menu(call):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Предложить брак", callback_data="propose"))
    markup.add(types.InlineKeyboardButton("Развод", callback_data="divorce"))
    bot.send_message(call.message.chat.id, "Отдел ЗАГС:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'city_govjob')
def govjob(call):
    bot.send_message(call.message.chat.id, "Список государственных профессий доступен в разделе '💼 Работа'.")

@bot.callback_query_handler(func=lambda call: call.data == 'city_orphanage')
def orphanage_menu(call):
    user_id = call.from_user.id
    age = cursor.execute('SELECT level FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if age < 18:
        # Проверим, есть ли опекун
        guardian = cursor.execute('SELECT guardian_id FROM orphanage WHERE child_id=?', (user_id,)).fetchone()
        if guardian and guardian[0]:
            bot.send_message(call.message.chat.id, f"Вы находитесь под опекой пользователя {guardian[0]}.")
        else:
            bot.send_message(call.message.chat.id, "Вы ребенок и находитесь в детдоме.")
        return
    # Показываем детей без опекуна
    children = cursor.execute('''
        SELECT u.user_id, u.level FROM users u
        LEFT JOIN orphanage o ON u.user_id = o.child_id
        WHERE u.level < 18 AND (o.guardian_id IS NULL OR o.guardian_id = 0)
    ''').fetchall()
    if not children:
        bot.send_message(call.message.chat.id, "В детдоме сейчас нет детей.")
        return
    markup = types.InlineKeyboardMarkup()
    for child in children:
        markup.add(types.InlineKeyboardButton(f"Ребенок {child[0]} (возраст {child[1]})", callback_data=f"adopt_{child[0]}"))
    bot.send_message(call.message.chat.id, "Выберите ребенка для усыновления:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('adopt_'))
def adopt(call):
    child_id = int(call.data.split('_')[1])
    guardian_id = call.from_user.id
    guardian = cursor.execute('SELECT guardian_id FROM orphanage WHERE child_id=?', (child_id,)).fetchone()
    if guardian and guardian[0]:
        bot.answer_callback_query(call.id, "Этот ребенок уже усыновлен!")
        return
    cursor.execute('INSERT OR REPLACE INTO orphanage (child_id, guardian_id) VALUES (?,?)', (child_id, guardian_id))
    cursor.execute('UPDATE users SET adopted_by=? WHERE user_id=?', (guardian_id, child_id))
    conn.commit()
    bot.answer_callback_query(call.id, "Поздравляем! Вы усыновили ребенка.")
    bot.send_message(child_id, f"Вас усыновил пользователь {guardian_id}! Теперь у вас есть опекун.")
    bot.edit_message_text("✅ Усыновление оформлено.", call.message.chat.id, call.message.message_id)

# Брак
@bot.callback_query_handler(func=lambda call: call.data == 'propose')
def propose(call):
    passport = cursor.execute('SELECT passport FROM users WHERE user_id=?', (call.from_user.id,)).fetchone()[0]
    if not passport:
        bot.answer_callback_query(call.id, "Без паспорта нельзя вступить в брак!")
        return
    bot.send_message(call.message.chat.id, "Введите ID пользователя, которому хотите предложить брак:")
    bot.register_next_step_handler(call.message, process_propose)

def process_propose(message):
    try:
        target_id = int(message.text)
    except:
        bot.send_message(message.chat.id, "Введите корректный ID.")
        return
    user_id = message.from_user.id
    if target_id == user_id:
        bot.send_message(message.chat.id, "Нельзя жениться на самом себе.")
        return
    target_passport = cursor.execute('SELECT passport FROM users WHERE user_id=?', (target_id,)).fetchone()
    if not target_passport or not target_passport[0]:
        bot.send_message(message.chat.id, "У выбранного пользователя нет паспорта.")
        return
    user1 = cursor.execute('SELECT married_to FROM users WHERE user_id=?', (user_id,)).fetchone()
    user2 = cursor.execute('SELECT married_to FROM users WHERE user_id=?', (target_id,)).fetchone()
    if user1[0] or user2[0]:
        bot.send_message(message.chat.id, "Один из вас уже состоит в браке.")
        return
    cursor.execute('UPDATE users SET married_to=? WHERE user_id=?', (target_id, user_id))
    cursor.execute('UPDATE users SET married_to=? WHERE user_id=?', (user_id, target_id))
    conn.commit()
    bot.send_message(message.chat.id, f"Поздравляю! Вы в браке с {target_id}.")

@bot.callback_query_handler(func=lambda call: call.data == 'divorce')
def divorce(call):
    user_id = call.from_user.id
    spouse = cursor.execute('SELECT married_to FROM users WHERE user_id=?', (user_id,)).fetchone()[0]
    if not spouse:
        bot.answer_callback_query(call.id, "Вы не состоите в браке.")
        return
    cursor.execute('UPDATE users SET married_to=NULL WHERE user_id IN (?, ?)', (user_id, spouse))
    conn.commit()
    bot.send_message(call.message.chat.id, "Вы разведены.")

# Бизнес (заглушка)
@bot.message_handler(func=lambda m: m.text == '🏢 Бизнес')
def business(message):
    bot.send_message(message.chat.id, "Раздел бизнеса в разработке.")

# Обработка остальных сообщений
@bot.message_handler(func=lambda m: True)
def fallback(message):
    bot.send_message(message.chat.id, "Используйте кнопки меню.")

if __name__ == '__main__':
    print("Бот запущен...")
    bot.infinity_polling()