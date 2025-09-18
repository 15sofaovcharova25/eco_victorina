import telebot
from config import token

# Создаем бота
bot = telebot.TeleBot(token)

# Список вопросов и ответов
questions = [
    {
        "question": "Что по вашему мнению лежит в основе науки экологии?",
        "options": ["1. Связь живых организмов с окружающей средой", "2. Защита микроорганизмов", "3. Экономичное потребление воды", "4. Связь человека с животными"],
        "correct_answer": 1
    },
    {
        "question": "Как промышленность сказывается на окружающей среде?",
        "options": ["1. Положительно", "2. Нейтрально", "3. Негативно", "4. Никак не влияет"],
        "correct_answer": 3
    },
    {
        "question": "Как называется документ, в котором представлен список редких и находящихся на грани исчезновения животных, растений и грибов?",
        "options": ["1. Чёрная книга", "2. Красная книга", "3. Зелёная книга", "4. Жёлтая книга"],
        "correct_answer": 2
    },
    {
        "question": "Какой предмет из перечисленных полностью не разлагается в природе?",
        "options": ["1. Туалетная бумага", "2. Алюминиевая банка", "3. Чай в пакетиках", "4. Влажные салфетки"],
        "correct_answer": 3
    },
    {
        "question": "Какая страна является самой загрязнённой во всём мире?",
        "options": ["1. Индия", "2. Бангладеш", "3. Мексика", "4. Болгария"],
        "correct_answer": 2
    }
]

# Словарь для хранения прогресса пользователей
user_progress = {}

# Обработчик команды /start
@bot.message_handler(commands=['start'])
def start_message(message):
    user_id = message.from_user.id
    user_progress[user_id] = {
        'current_question': 0,
        'score': 0
    }
    
    bot.send_message(message.chat.id, 
        "Привет! 🎯\n"
        "Я бот-викторина. Отвечай на вопросы цифрами 1-4.\n"
        "Начнем!\n\n"
        "Напиши /test чтобы начать тест"
    )

# Обработчик команды /test
@bot.message_handler(commands=['test'])
def start_test(message):
    user_id = message.from_user.id
    
    if user_id not in user_progress:
        user_progress[user_id] = {
            'current_question': 0,
            'score': 0
        }
    
    # Начинаем с первого вопроса
    user_progress[user_id]['current_question'] = 0
    user_progress[user_id]['score'] = 0
    
    send_question(message)

def send_question(message):
    user_id = message.from_user.id
    current_q = user_progress[user_id]['current_question']
    
    if current_q >= len(questions):
        finish_test(message)
        return
    
    question = questions[current_q]
    text = f"❓ Вопрос {current_q + 1}/{len(questions)}:\n\n"
    text += f"{question['question']}\n\n"
    text += "\n".join(question['options'])
    text += "\n\nВведите номер ответа (1-4):"
    
    bot.send_message(message.chat.id, text)

def finish_test(message):
    user_id = message.from_user.id
    score = user_progress[user_id]['score']
    total = len(questions)
    
    result_text = f"🎉 Тест завершен! 🎉\n\n"
    result_text += f"Правильных ответов: {score}/{total}\n"
    
    if score == total:
        result_text += "🏆 Отлично! Все ответы верные! 🏆"
    elif score >= total * 0.7:
        result_text += "👍 Хороший результат!"
    else:
        result_text += "💪 Попробуйте еще раз!"
    
    result_text += "\n\nНапишите /test чтобы начать заново!"
    
    bot.send_message(message.chat.id, result_text)

# Обработчик всех текстовых сообщений
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    
    # Если пользователь не начал тест
    if user_id not in user_progress:
        bot.send_message(message.chat.id, "Напишите /start чтобы начать!")
        return
    
    current_q = user_progress[user_id]['current_question']
    
    # Если тест завершен
    if current_q >= len(questions):
        bot.send_message(message.chat.id, "Тест завершен. Напишите /test чтобы начать заново!")
        return
    
    # Проверяем ответ
    try:
        answer = int(message.text.strip())
        if answer < 1 or answer > 4:
            raise ValueError
    except:
        bot.send_message(message.chat.id, "Пожалуйста, введите число от 1 до 4!")
        return
    
    # Проверяем правильность ответа
    correct_answer = questions[current_q]['correct_answer']
    
    if answer == correct_answer:
        user_progress[user_id]['score'] += 1
        bot.send_message(message.chat.id, "✅ Верно! 🎉")
    else:
        correct_option = questions[current_q]['options'][correct_answer - 1]
        bot.send_message(message.chat.id, f"❌ Неверно. Правильный ответ: {correct_option}")
    
    # Переходим к следующему вопросу
    user_progress[user_id]['current_question'] += 1
    
    # Отправляем следующий вопрос
    send_question(message)

# Запуск бота
print("Бот запущен!")
bot.polling()
