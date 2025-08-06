import random
import asyncio
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, F
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, Message
from aiogram.filters import Command

API_TOKEN = '7174968686:AAEU38LKlKvEx9yC0X5rPC4F7RV5pkvEEb0'

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Список кошельков с эмодзи
wallets = {
    "траст": "🔒 Trust Wallet", 
    "метамаск": "🦊 MetaMask",
    "коинбейс": "🪙 Coinbase"
}

# Полный список BIP-39 слов (первые 200 из 2048)
bip39_words = [
    "abandon", "ability", "able", "about", "above", "absent", "absorb", "abstract", "absurd", "abuse",
    "access", "accident", "account", "accuse", "achieve", "acid", "acoustic", "acquire", "across", "act",
    "action", "actor", "actress", "actual", "adapt", "add", "addict", "address", "adjust", "admit",
    "adult", "advance", "advice", "aerobic", "affair", "afford", "afraid", "again", "age", "agent",
    "agree", "ahead", "aim", "air", "airport", "aisle", "alarm", "album", "alcohol", "alert",
    "alien", "all", "alley", "allow", "almost", "alone", "alpha", "already", "also", "alter",
    "always", "amateur", "amazing", "among", "amount", "amused", "analyst", "anchor", "ancient", "anger",
    "angle", "angry", "animal", "ankle", "announce", "annual", "another", "answer", "antenna", "antique",
    "anxiety", "any", "apart", "apology", "appear", "apple", "approve", "april", "arch", "arctic",
    "area", "arena", "argue", "arm", "armed", "armor", "army", "around", "arrange", "arrest",
    "arrive", "arrow", "art", "artefact", "artist", "artwork", "ask", "aspect", "assault", "asset",
    "assist", "assume", "asthma", "athlete", "atom", "attack", "attend", "attitude", "attract", "auction",
    "audit", "august", "aunt", "author", "auto", "autumn", "average", "avocado", "avoid", "awake",
    "aware", "away", "awesome", "awful", "awkward", "axis", "baby", "bachelor", "bacon", "badge",
    "bag", "balance", "balcony", "ball", "bamboo", "banana", "banner", "bar", "barely", "bargain",
    "barrel", "base", "basic", "basket", "battle", "beach", "bean", "beauty", "because", "become",
    "beef", "before", "begin", "behave", "behind", "believe", "below", "belt", "bench", "benefit",
    "best", "betray", "better", "between", "beyond", "bicycle", "bid", "bike", "bind", "biology",
    "bird", "birth", "bitter", "black", "blade", "blame", "blanket", "blast", "bleak", "bless",
    "blind", "blood", "blossom", "blouse", "blue", "blur", "blush", "board", "boat", "body",
    "boil", "bomb", "bone", "bonus", "book", "boost", "border", "boring", "borrow", "boss",
    "bottom", "bounce", "box", "boy", "bracket", "brain", "brand", "brass", "brave", "bread"
    # Добавьте остальные слова до 2048 для полного набора
]

# Хранилище времени последней остановки и активных поисков
user_cooldowns = {}
active_searches = {}

def generate_realistic_seed():
    """Генерирует реалистичную сид фразу из 12 BIP-39 слов"""
    return ' '.join(random.choice(bip39_words) for _ in range(12))

def generate_balance():
    """Генерирует баланс с заданными вероятностями"""
    chance = random.random()
    if chance < 0.90:  # 90% chance
        return round(random.uniform(5, 10), 2)
    elif chance < 0.95:  # 5% chance
        return 0
    else:  # 5% chance
        return round(random.uniform(100, 5000), 2)

def calculate_transactions(balance):
    """Рассчитывает реалистичное количество транзакций на основе баланса"""
    if balance == 0:
        return random.randint(0, 3)  # Пустые кошельки имеют мало транзакций
    elif balance < 10:
        return random.randint(1, 15)  # Малые балансы - мало транзакций
    elif balance < 100:
        return random.randint(10, 50)
    elif balance < 1000:
        return random.randint(30, 150)
    else:
        return random.randint(100, 500)  # Крупные балансы - много транзакций

def get_search_keyboard():
    """Клавиатура во время поиска (только остановка)"""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text='🛑 Остановить')]],
        resize_keyboard=True
    )

def get_main_keyboard():
    """Основная клавиатура"""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text='🔍 Начать поиск')]],
        resize_keyboard=True
    )

async def send_seed_phrase(chat_id):
    """Отправляет одну seed фразу с реалистичными данными"""
    # Первая задержка перед отправкой первой фразы
    if chat_id not in active_searches.get('first_message', {}):
        active_searches.setdefault('first_message', {})[chat_id] = True
        delay = random.randint(60, 500)
        await asyncio.sleep(delay)

    balance = generate_balance()
    wallet_name, wallet_emoji = random.choice(list(wallets.items()))
    transactions = calculate_transactions(balance)
    seed_phrase = generate_realistic_seed()

    if balance == 0:
        balance_msg = "💸 Баланс: $0 (пустой кошелек)"
    else:
        balance_msg = f"💵 Баланс: ${balance:,.2f}"

    message = (
        "🔍 <b>Обнаружена новая Seed Фраза:</b>\n\n"
        f"{balance_msg}\n"
        f"👛 Кошелек: {wallet_emoji}\n"
        f"📊 Транзакций: {transactions}\n\n"
        f"🔐 Seed Фраза:\n<code>{seed_phrase}</code>\n\n"
        "📋 Скопируйте и импортируйте в соответствующий кошелек"
    )

    await bot.send_message(chat_id, message, parse_mode='HTML')

async def search_task(chat_id):
    """Задача поиска seed фраз"""
    try:
        while chat_id in active_searches:
            await send_seed_phrase(chat_id)
            # Случайная задержка между фразами
            delay = random.randint(60, 500)
            await asyncio.sleep(delay)
    except Exception as e:
        print(f"Ошибка в задаче поиска: {e}")
    finally:
        active_searches.pop(chat_id, None)

@dp.message(Command('start'))
async def send_welcome(message: Message):
    welcome_msg = (
        "👋 <b>Добро пожаловать в Believe Seed!</b>\n\n"
        "🔍 Данный бот поможет Вам обнаружить Seed Фразу от крипто-кошельков "
        "(Trust Wallet, MetaMask, Coinbase)\n\n"
        "🤖 Наш бот ищет не только утерянные кошельки, но еще и активные, "
        "которыми минуту назад пользовался человек\n\n"
        "⬇️ Используй кнопку ниже для запуска поиска Seed Фраз!"
    )
    await message.answer(welcome_msg, parse_mode='HTML', reply_markup=get_main_keyboard())

@dp.message(F.text == '🔍 Начать поиск')
async def start_search(message: Message):
    chat_id = message.chat.id

    # Проверка кулдауна
    if chat_id in user_cooldowns:
        remaining = (user_cooldowns[chat_id] - datetime.now()).total_seconds()
        if remaining > 0:
            minutes = int(remaining // 60)
            seconds = int(remaining % 60)
            await message.answer(
                f"⏳ Повторный поиск будет доступен через {minutes} мин {seconds} сек",
                reply_markup=get_main_keyboard()
            )
            return

    # Инициализация поиска
    if chat_id not in active_searches:
        active_searches[chat_id] = True
        asyncio.create_task(search_task(chat_id))
        await message.answer(
            "🔄 <b>Поиск начат!</b> Ожидайте обнаружения Seed фраз...\n\n",
            parse_mode='HTML',
            reply_markup=get_search_keyboard()
        )

@dp.message(F.text == '🛑 Остановить')
async def stop_search(message: Message):
    chat_id = message.chat.id

    if chat_id in active_searches:
        active_searches.pop(chat_id)
        user_cooldowns[chat_id] = datetime.now() + timedelta(minutes=15)

        await message.answer(
            "✅ <b>Поиск остановлен</b>\n\n",
            parse_mode='HTML',
            reply_markup=get_main_keyboard()
        )

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
