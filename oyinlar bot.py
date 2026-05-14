"""
🎮 MEGA GAMES BOT - Aiogram 3.x
================================
O'yinlar ro'yxati:
1. 🎯 Tic Tac Toe (X va 0)
2. 🔢 Number Guessing (Raqam topish)
3. 🧮 Math Quiz (Matematika)
4. 🎰 Slot Machine (Kazino)
5. 🪨 Rock Paper Scissors (Tosh Qaychi Qog'oz)
6. 🐍 Snake (Ilon o'yini - matn)
7. 🃏 Memory Card (Xotira o'yini)
8. 💣 Minesweeper (Minalar)
9. 🎲 Dice Game (Zar o'yini)
10. 🔤 Word Scramble (So'z topish)

Barcha o'yinlar uchun:
- Global reyting tizimi
- Shaxsiy rekordlar
- Top 10 liderlar jadvali
- O'yin statistikasi
"""

import asyncio
import json
import os
import random
import time
from datetime import datetime

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ==================== SOZLAMALAR ====================
BOT_TOKEN = os.getenv("8869415375:AAFV7Q8N18c26kXzTKR1NDXZr2qPpLyisUg")
DB_FILE = "game_data.json"

# ==================== MA'LUMOTLAR BAZASI ====================
def load_db() -> dict:
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"users": {}, "global_records": {}}

def save_db(data: dict):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(user_id: int) -> dict:
    db = load_db()
    uid = str(user_id)
    if uid not in db["users"]:
        db["users"][uid] = {
            "name": "Noma'lum",
            "scores": {},
            "wins": {},
            "games_played": 0,
            "total_score": 0,
            "joined": datetime.now().isoformat(),
        }
        save_db(db)
    return db["users"][uid]

def update_user_score(user_id: int, name: str, game: str, score: int, won: bool = False):
    db = load_db()
    uid = str(user_id)
    if uid not in db["users"]:
        db["users"][uid] = {
            "name": name,
            "scores": {},
            "wins": {},
            "games_played": 0,
            "total_score": 0,
            "joined": datetime.now().isoformat(),
        }
    user = db["users"][uid]
    user["name"] = name
    user["games_played"] = user.get("games_played", 0) + 1
    user["total_score"] = user.get("total_score", 0) + score

    if game not in user["scores"] or user["scores"][game] < score:
        user["scores"][game] = score

    if won:
        user["wins"][game] = user["wins"].get(game, 0) + 1

    if "global_records" not in db:
        db["global_records"] = {}
    if game not in db["global_records"] or db["global_records"][game]["score"] < score:
        db["global_records"][game] = {"user_id": uid, "name": name, "score": score}

    save_db(db)

def get_leaderboard() -> list:
    db = load_db()
    players = []
    for uid, data in db.get("users", {}).items():
        players.append({
            "name": data.get("name", "Noma'lum"),
            "total_score": data.get("total_score", 0),
            "games_played": data.get("games_played", 0),
        })
    return sorted(players, key=lambda x: x["total_score"], reverse=True)[:10]

# ==================== STATE GURUHLARI ====================
class TicTacToeState(StatesGroup):
    playing = State()

class NumberGuessState(StatesGroup):
    guessing = State()

class MathQuizState(StatesGroup):
    answering = State()

class RPSState(StatesGroup):
    choosing = State()

class MemoryState(StatesGroup):
    playing = State()

class MinesweeperState(StatesGroup):
    playing = State()

class WordScrambleState(StatesGroup):
    guessing = State()

# ==================== YORDAMCHI FUNKSIYALAR ====================
def make_main_menu() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    games = [
        ("🎯 Tic Tac Toe", "game_ttt"),
        ("🔢 Raqam topish", "game_guess"),
        ("🧮 Matematika", "game_math"),
        ("🎰 Slot Machine", "game_slot"),
        ("🪨 Tosh Qaychi Qog'oz", "game_rps"),
        ("🃏 Xotira o'yini", "game_memory"),
        ("💣 Minesweeper", "game_mine"),
        ("🎲 Zar o'yini", "game_dice"),
        ("🔤 So'z topish", "game_word"),
        ("🏆 Reyting", "show_rating"),
        ("📊 Statistika", "my_stats"),
        ("🥇 Rekordlar", "show_records"),
    ]
    for text, data in games:
        kb.button(text=text, callback_data=data)
    kb.adjust(2)
    return kb.as_markup()

# ==================== ASOSIY HANDLERLAR ====================
router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user
    get_user(user.id)
    db = load_db()
    db["users"][str(user.id)]["name"] = user.full_name
    save_db(db)

    text = (
        f"🎮 <b>MEGA GAMES BOT</b>ga xush kelibsiz, {user.first_name}!\n\n"
        "🕹 <b>10 ta qiziqarli o'yin</b> sizni kutmoqda:\n"
        "• Tic Tac Toe, Raqam topish\n"
        "• Matematika, Slot Machine\n"
        "• Tosh/Qaychi/Qog'oz, Xotira\n"
        "• Minesweeper, Zar, So'z topish\n\n"
        "🏆 Har o'yinda <b>ball to'plab</b> reytingga chiq!\n\n"
        "Qaysi o'yinni o'ynashni xohlaysiz? 👇"
    )
    await message.answer(text, reply_markup=make_main_menu(), parse_mode="HTML")

@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🎮 <b>Asosiy menyu:</b>", reply_markup=make_main_menu(), parse_mode="HTML")

@router.callback_query(F.data == "main_menu")
async def cb_main_menu(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.message.edit_text("🎮 <b>Asosiy menyu:</b>", reply_markup=make_main_menu(), parse_mode="HTML")

# ==================== REYTING ====================
@router.callback_query(F.data == "show_rating")
async def show_rating(cb: CallbackQuery):
    board = get_leaderboard()
    medals = ["🥇", "🥈", "🥉"] + ["🏅"] * 7
    text = "🏆 <b>TOP 10 O'YINCHILAR</b>\n\n"
    if not board:
        text += "Hali hech kim o'ynamagan!"
    for i, p in enumerate(board):
        text += f"{medals[i]} <b>{p['name']}</b>\n"
        text += f"   💰 {p['total_score']} ball | 🎮 {p['games_played']} o'yin\n\n"

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga", callback_data="main_menu")
    await cb.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")

@router.callback_query(F.data == "my_stats")
async def my_stats(cb: CallbackQuery):
    user = get_user(cb.from_user.id)
    text = f"📊 <b>Sizning statistikangiz</b>\n\n"
    text += f"👤 Ism: <b>{user.get('name', 'Noma\'lum')}</b>\n"
    text += f"🎮 Jami o'yinlar: <b>{user.get('games_played', 0)}</b>\n"
    text += f"💰 Jami ball: <b>{user.get('total_score', 0)}</b>\n\n"

    scores = user.get("scores", {})
    wins = user.get("wins", {})
    if scores:
        text += "🏆 <b>Rekordlaringiz:</b>\n"
        game_names = {
            "ttt": "Tic Tac Toe", "guess": "Raqam topish",
            "math": "Matematika", "slot": "Slot Machine",
            "rps": "Tosh/Qaychi/Qog'oz", "memory": "Xotira",
            "mine": "Minesweeper", "dice": "Zar", "word": "So'z topish"
        }
        for game, score in scores.items():
            name = game_names.get(game, game)
            w = wins.get(game, 0)
            text += f"  🎯 {name}: <b>{score}</b> ball ({w} g'alaba)\n"

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga", callback_data="main_menu")
    await cb.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")

@router.callback_query(F.data == "show_records")
async def show_records(cb: CallbackQuery):
    db = load_db()
    records = db.get("global_records", {})
    game_names = {
        "ttt": "🎯 Tic Tac Toe", "guess": "🔢 Raqam topish",
        "math": "🧮 Matematika", "slot": "🎰 Slot Machine",
        "rps": "🪨 Tosh/Qaychi/Qog'oz", "memory": "🃏 Xotira",
        "mine": "💣 Minesweeper", "dice": "🎲 Zar", "word": "🔤 So'z topish"
    }
    text = "🥇 <b>JAHON REKORLARI</b>\n\n"
    if not records:
        text += "Hali rekord o'rnatilmagan!"
    for game, rec in records.items():
        name = game_names.get(game, game)
        text += f"{name}\n👑 <b>{rec['name']}</b> — {rec['score']} ball\n\n"

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga", callback_data="main_menu")
    await cb.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")

# ==================== 1. TIC TAC TOE ====================
def ttt_board_markup(board: list, game_id: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    symbols = {0: "⬜", 1: "❌", 2: "⭕"}
    for i in range(9):
        kb.button(text=symbols[board[i]], callback_data=f"ttt_{game_id}_{i}")
    kb.adjust(3)
    kb.row(InlineKeyboardButton(text="🔙 Chiqish", callback_data="main_menu"))
    return kb.as_markup()

def ttt_check_winner(board: list) -> int:
    wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
    for a,b,c in wins:
        if board[a] == board[b] == board[c] != 0:
            return board[a]
    if 0 not in board:
        return -1
    return 0

def ttt_bot_move(board: list) -> int:
    wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
    for player in [2, 1]:
        for a,b,c in wins:
            combo = [board[a], board[b], board[c]]
            if combo.count(player) == 2 and combo.count(0) == 1:
                return [a,b,c][combo.index(0)]
    if board[4] == 0:
        return 4
    corners = [i for i in [0,2,6,8] if board[i] == 0]
    if corners:
        return random.choice(corners)
    return random.choice([i for i in range(9) if board[i] == 0])

@router.callback_query(F.data == "game_ttt")
async def start_ttt(cb: CallbackQuery, state: FSMContext):
    board = [0] * 9
    game_id = str(cb.from_user.id)
    await state.set_state(TicTacToeState.playing)
    await state.update_data(board=board, game_id=game_id, start_time=time.time())
    text = "🎯 <b>TIC TAC TOE</b>\n\nSiz ❌, Bot ⭕\nBosing va o'ynang!"
    await cb.message.edit_text(text, reply_markup=ttt_board_markup(board, game_id), parse_mode="HTML")

@router.callback_query(TicTacToeState.playing, F.data.startswith("ttt_"))
async def ttt_move(cb: CallbackQuery, state: FSMContext):
    parts = cb.data.split("_")
    cell = int(parts[2])
    data = await state.get_data()
    board = data["board"]
    game_id = data["game_id"]

    if board[cell] != 0:
        await cb.answer("Bu katak band!", show_alert=True)
        return

    board[cell] = 1
    winner = ttt_check_winner(board)

    if winner == 0 and 0 in board:
        bot_cell = ttt_bot_move(board)
        board[bot_cell] = 2
        winner = ttt_check_winner(board)

    await state.update_data(board=board)

    if winner != 0:
        await state.clear()
        elapsed = int(time.time() - data.get("start_time", time.time()))
        score = max(0, 100 - elapsed * 2) if winner == 1 else 10
        if winner == 1:
            update_user_score(cb.from_user.id, cb.from_user.full_name, "ttt", score, True)
            text = f"🎉 <b>G'ALDINGIZ!</b> +{score} ball\n⏱ Vaqt: {elapsed}s"
        elif winner == 2:
            update_user_score(cb.from_user.id, cb.from_user.full_name, "ttt", 5)
            text = "😔 <b>Bot g'alaba qildi!</b> +5 ball (qatnashganingiz uchun)"
        else:
            update_user_score(cb.from_user.id, cb.from_user.full_name, "ttt", 25)
            text = "🤝 <b>Durrang!</b> +25 ball"

        kb = InlineKeyboardBuilder()
        kb.button(text="🔄 Qayta o'ynash", callback_data="game_ttt")
        kb.button(text="🔙 Menyu", callback_data="main_menu")
        board_display = "".join(["⬜❌⭕"[b] for b in board])
        await cb.message.edit_text(
            text + "\n\n" + board_display,
            reply_markup=kb.as_markup(), parse_mode="HTML"
        )
    else:
        await cb.message.edit_reply_markup(reply_markup=ttt_board_markup(board, game_id))
    await cb.answer()

# ==================== 2. RAQAM TOPISH ====================
@router.callback_query(F.data == "game_guess")
async def start_guess(cb: CallbackQuery, state: FSMContext):
    number = random.randint(1, 100)
    await state.set_state(NumberGuessState.guessing)
    await state.update_data(number=number, attempts=0, start_time=time.time())

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Bekor qilish", callback_data="main_menu")

    await cb.message.edit_text(
        "🔢 <b>RAQAM TOPISH O'YINI</b>\n\n"
        "Men 1 dan 100 gacha raqam o'yladim.\n"
        "Topishga harakat qiling! 🎯\n\n"
        "Raqamni yozing:",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

@router.message(NumberGuessState.guessing)
async def guess_number(message: Message, state: FSMContext):
    try:
        guess = int(message.text)
    except ValueError:
        await message.answer("❌ Iltimos, raqam kiriting!")
        return

    data = await state.get_data()
    number = data["number"]
    attempts = data["attempts"] + 1
    await state.update_data(attempts=attempts)

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Bekor qilish", callback_data="main_menu")

    if guess == number:
        elapsed = int(time.time() - data.get("start_time", time.time()))
        score = max(10, 200 - attempts * 15 - elapsed)
        update_user_score(message.from_user.id, message.from_user.full_name, "guess", score, True)
        await state.clear()
        kb2 = InlineKeyboardBuilder()
        kb2.button(text="🔄 Qayta o'ynash", callback_data="game_guess")
        kb2.button(text="🔙 Menyu", callback_data="main_menu")
        await message.answer(
            f"🎉 <b>TO'G'RI!</b> Raqam {number} edi!\n"
            f"📊 Urinishlar: {attempts}\n"
            f"⏱ Vaqt: {elapsed}s\n"
            f"💰 Ball: +{score}",
            reply_markup=kb2.as_markup(),
            parse_mode="HTML"
        )
    elif guess < number:
        await message.answer(
            f"⬆️ Kattaroq! (Urinish #{attempts})",
            reply_markup=kb.as_markup()
        )
    else:
        await message.answer(
            f"⬇️ Kichikroq! (Urinish #{attempts})",
            reply_markup=kb.as_markup()
        )

# ==================== 3. MATEMATIKA ====================
def gen_math_question(level: int) -> tuple:
    if level <= 3:
        a, b = random.randint(1, 10), random.randint(1, 10)
        op = random.choice(["+", "-", "*"])
    elif level <= 6:
        a, b = random.randint(10, 50), random.randint(1, 20)
        op = random.choice(["+", "-", "*"])
    else:
        a, b = random.randint(10, 100), random.randint(2, 15)
        op = random.choice(["+", "-", "*", "//"])

    if op == "+":
        ans = a + b
    elif op == "-":
        ans = a - b
    elif op == "*":
        ans = a * b
    else:
        ans = a // b
        a = ans * b + random.randint(0, b-1)
        op = "/"

    return f"{a} {op} {b}", ans

@router.callback_query(F.data == "game_math")
async def start_math(cb: CallbackQuery, state: FSMContext):
    question, answer = gen_math_question(1)
    await state.set_state(MathQuizState.answering)
    await state.update_data(answer=answer, score=0, level=1, correct=0, start_time=time.time())

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Bekor qilish", callback_data="main_menu")

    await cb.message.edit_text(
        f"🧮 <b>MATEMATIKA TESTI</b>\n\n"
        f"⏱ 10 ta savol, tez javob bering!\n\n"
        f"❓ <b>{question} = ?</b>",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

@router.message(MathQuizState.answering)
async def math_answer(message: Message, state: FSMContext):
    try:
        user_ans = int(message.text)
    except ValueError:
        await message.answer("❌ Faqat raqam yozing!")
        return

    data = await state.get_data()
    correct_ans = data["answer"]
    score = data["score"]
    level = data["level"]
    correct = data["correct"]

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Bekor qilish", callback_data="main_menu")

    if user_ans == correct_ans:
        score += level * 10
        correct += 1
        result = f"✅ <b>To'g'ri!</b> +{level * 10} ball"
    else:
        result = f"❌ <b>Noto'g'ri!</b> Javob: {correct_ans}"

    if level >= 10:
        update_user_score(message.from_user.id, message.from_user.full_name, "math", score, correct >= 7)
        await state.clear()
        kb2 = InlineKeyboardBuilder()
        kb2.button(text="🔄 Qayta o'ynash", callback_data="game_math")
        kb2.button(text="🔙 Menyu", callback_data="main_menu")
        await message.answer(
            f"{result}\n\n"
            f"🏁 <b>TEST TUGADI!</b>\n"
            f"✅ To'g'ri: {correct}/10\n"
            f"💰 Jami ball: {score}",
            reply_markup=kb2.as_markup(),
            parse_mode="HTML"
        )
        return

    new_level = level + 1
    question, answer = gen_math_question(new_level)
    await state.update_data(answer=answer, score=score, level=new_level, correct=correct)

    await message.answer(
        f"{result}\n\n"
        f"📝 Savol {new_level}/10 | 💰 Ball: {score}\n\n"
        f"❓ <b>{question} = ?</b>",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

# ==================== 4. SLOT MACHINE ====================
SLOT_SYMBOLS = ["🍒", "🍋", "🍊", "🍇", "⭐", "💎", "7️⃣"]
SLOT_WEIGHTS = [30, 25, 20, 15, 6, 3, 1]

SLOT_WINS = {
    ("7️⃣", "7️⃣", "7️⃣"): 1000,
    ("💎", "💎", "💎"): 500,
    ("⭐", "⭐", "⭐"): 200,
    ("🍇", "🍇", "🍇"): 100,
    ("🍊", "🍊", "🍊"): 75,
    ("🍋", "🍋", "🍋"): 50,
    ("🍒", "🍒", "🍒"): 30,
}

@router.callback_query(F.data == "game_slot")
async def play_slot(cb: CallbackQuery):
    reels = random.choices(SLOT_SYMBOLS, weights=SLOT_WEIGHTS, k=3)
    combo = tuple(reels)

    win = SLOT_WINS.get(combo, 0)
    if win == 0:
        for sym in SLOT_SYMBOLS:
            if combo.count(sym) == 2:
                win = 5
                break

    update_user_score(cb.from_user.id, cb.from_user.full_name, "slot", win, win > 0)

    display = f"┌─────────────┐\n│ {reels[0]}  {reels[1]}  {reels[2]} │\n└─────────────┘"

    if win >= 1000:
        result = f"🎊 <b>JACKPOT!!!</b> +{win} ball"
    elif win >= 100:
        result = f"🎉 <b>KATTA G'ALABA!</b> +{win} ball"
    elif win > 0:
        result = f"🎁 <b>G'ALABA!</b> +{win} ball"
    else:
        result = "😔 Omad yo'q bu safar..."

    kb = InlineKeyboardBuilder()
    kb.button(text="🎰 Yana o'ynash", callback_data="game_slot")
    kb.button(text="🔙 Menyu", callback_data="main_menu")

    await cb.message.edit_text(
        f"🎰 <b>SLOT MACHINE</b>\n\n"
        f"<code>{display}</code>\n\n"
        f"{result}\n\n"
        f"💎=500 | ⭐=200 | 🍇=100",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

# ==================== 5. TOSH QAYCHI QOG'OZ ====================
RPS_ITEMS = {"🪨": "Tosh", "✂️": "Qaychi", "📄": "Qog'oz"}
RPS_WINS = {"🪨": "✂️", "✂️": "📄", "📄": "🪨"}

@router.callback_query(F.data == "game_rps")
async def start_rps(cb: CallbackQuery):
    kb = InlineKeyboardBuilder()
    for emoji in RPS_ITEMS:
        kb.button(text=emoji, callback_data=f"rps_{emoji}")
    kb.adjust(3)
    kb.row(InlineKeyboardButton(text="🔙 Menyu", callback_data="main_menu"))

    await cb.message.edit_text(
        "🪨 <b>TOSH QAYCHI QOG'OZ</b>\n\nTanlang:",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

@router.callback_query(F.data.startswith("rps_"))
async def play_rps(cb: CallbackQuery):
    player = cb.data.split("_")[1]
    bot_choice = random.choice(list(RPS_ITEMS.keys()))

    if player == bot_choice:
        result = "🤝 <b>Durrang!</b>"
        score = 15
        won = False
    elif RPS_WINS[player] == bot_choice:
        result = "🎉 <b>Siz g'alaba qildingiz!</b>"
        score = 30
        won = True
    else:
        result = "😔 <b>Bot g'alaba qildi!</b>"
        score = 5
        won = False

    update_user_score(cb.from_user.id, cb.from_user.full_name, "rps", score, won)

    kb = InlineKeyboardBuilder()
    kb.button(text="🔄 Qayta o'ynash", callback_data="game_rps")
    kb.button(text="🔙 Menyu", callback_data="main_menu")

    await cb.message.edit_text(
        f"🪨 <b>TOSH QAYCHI QOG'OZ</b>\n\n"
        f"👤 Siz: {player} ({RPS_ITEMS[player]})\n"
        f"🤖 Bot: {bot_choice} ({RPS_ITEMS[bot_choice]})\n\n"
        f"{result} +{score} ball",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

# ==================== 6. XOTIRA O'YINI ====================
MEMORY_EMOJIS = ["🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐸", "🐯"]

def make_memory_board(revealed: list, board: list, first: int = -1) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for i in range(16):
        if revealed[i]:
            kb.button(text=board[i], callback_data=f"mem_ok_{i}")
        elif i == first:
            kb.button(text=board[i], callback_data=f"mem_ok_{i}")
        else:
            kb.button(text="🟦", callback_data=f"mem_{i}")
    kb.adjust(4)
    kb.row(InlineKeyboardButton(text="🔙 Chiqish", callback_data="main_menu"))
    return kb.as_markup()

@router.callback_query(F.data == "game_memory")
async def start_memory(cb: CallbackQuery, state: FSMContext):
    emojis = MEMORY_EMOJIS * 2
    random.shuffle(emojis)
    revealed = [False] * 16
    await state.set_state(MemoryState.playing)
    await state.update_data(board=emojis, revealed=revealed, first=-1, moves=0, pairs=0, start_time=time.time())

    await cb.message.edit_text(
        "🃏 <b>XOTIRA O'YINI</b>\n\nJuft kartalarni toping! 8 juft bor.",
        reply_markup=make_memory_board(revealed, emojis),
        parse_mode="HTML"
    )

@router.callback_query(MemoryState.playing, F.data.startswith("mem_"))
async def memory_flip(cb: CallbackQuery, state: FSMContext):
    if cb.data.startswith("mem_ok"):
        await cb.answer()
        return

    cell = int(cb.data.split("_")[1])
    data = await state.get_data()
    board = data["board"]
    revealed = data["revealed"]
    first = data["first"]
    moves = data["moves"]
    pairs = data["pairs"]

    if revealed[cell]:
        await cb.answer("Bu allaqachon ochiq!")
        return

    if first == -1:
        await state.update_data(first=cell)
        await cb.message.edit_reply_markup(reply_markup=make_memory_board(revealed, board, cell))
    else:
        moves += 1
        if board[first] == board[cell]:
            revealed[first] = True
            revealed[cell] = True
            pairs += 1
            await state.update_data(revealed=revealed, first=-1, moves=moves, pairs=pairs)

            if pairs == 8:
                elapsed = int(time.time() - data.get("start_time", time.time()))
                score = max(50, 400 - moves * 10 - elapsed)
                update_user_score(cb.from_user.id, cb.from_user.full_name, "memory", score, True)
                await state.clear()
                kb = InlineKeyboardBuilder()
                kb.button(text="🔄 Qayta", callback_data="game_memory")
                kb.button(text="🔙 Menyu", callback_data="main_menu")
                await cb.message.edit_text(
                    f"🎉 <b>BARCHA JUFTLAR TOPILDI!</b>\n"
                    f"📊 Harakatlar: {moves}\n⏱ Vaqt: {elapsed}s\n💰 Ball: +{score}",
                    reply_markup=kb.as_markup(), parse_mode="HTML"
                )
                return
            await cb.message.edit_reply_markup(reply_markup=make_memory_board(revealed, board))
        else:
            await state.update_data(first=-1, moves=moves)
            await cb.message.edit_reply_markup(reply_markup=make_memory_board(revealed, board, cell))
            await asyncio.sleep(1)
            await cb.message.edit_reply_markup(reply_markup=make_memory_board(revealed, board))
    await cb.answer()

# ==================== 7. MINESWEEPER ====================
def create_mine_board(size: int = 5, mines: int = 5) -> tuple:
    board = [[0] * size for _ in range(size)]
    mine_positions = set()
    while len(mine_positions) < mines:
        r, c = random.randint(0, size-1), random.randint(0, size-1)
        mine_positions.add((r, c))
        board[r][c] = -1

    for r in range(size):
        for c in range(size):
            if board[r][c] == -1:
                continue
            count = 0
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < size and 0 <= nc < size and board[nr][nc] == -1:
                        count += 1
            board[r][c] = count
    return board, mine_positions

def make_mine_markup(board: list, opened: list, game_over: bool = False) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    size = len(board)
    nums = ["0️⃣","1️⃣","2️⃣","3️⃣","4️⃣","5️⃣","6️⃣","7️⃣","8️⃣"]
    for r in range(size):
        for c in range(size):
            if opened[r][c] or game_over:
                val = board[r][c]
                if val == -1:
                    text = "💣"
                elif val == 0:
                    text = "⬜"
                else:
                    text = nums[val]
            else:
                text = "🟦"
            kb.button(text=text, callback_data=f"mine_{r}_{c}")
    kb.adjust(size)
    kb.row(InlineKeyboardButton(text="🔙 Chiqish", callback_data="main_menu"))
    return kb.as_markup()

@router.callback_query(F.data == "game_mine")
async def start_mine(cb: CallbackQuery, state: FSMContext):
    board, mines = create_mine_board(5, 5)
    opened = [[False] * 5 for _ in range(5)]
    await state.set_state(MinesweeperState.playing)
    await state.update_data(
        board=board, opened=opened,
        mines=list(mines), safe_count=0, start_time=time.time()
    )

    await cb.message.edit_text(
        "💣 <b>MINESWEEPER</b>\n\n"
        "5x5 maydon, 5 mina!\n"
        "Barcha xavfsiz katakchalarni oching!",
        reply_markup=make_mine_markup(board, opened),
        parse_mode="HTML"
    )

@router.callback_query(MinesweeperState.playing, F.data.startswith("mine_"))
async def mine_click(cb: CallbackQuery, state: FSMContext):
    parts = cb.data.split("_")
    r, c = int(parts[1]), int(parts[2])
    data = await state.get_data()
    board = data["board"]
    opened = data["opened"]
    safe_count = data["safe_count"]

    if opened[r][c]:
        await cb.answer("Bu katak allaqachon ochiq!")
        return

    opened[r][c] = True

    if board[r][c] == -1:
        update_user_score(cb.from_user.id, cb.from_user.full_name, "mine", safe_count * 5)
        await state.clear()
        kb = InlineKeyboardBuilder()
        kb.button(text="🔄 Qayta", callback_data="game_mine")
        kb.button(text="🔙 Menyu", callback_data="main_menu")
        await cb.message.edit_text(
            f"💥 <b>PORTLADI!</b>\n"
            f"Ochilgan xavfsiz kataklar: {safe_count}\n"
            f"💰 Ball: +{safe_count * 5}",
            reply_markup=kb.as_markup(), parse_mode="HTML"
        )
        return

    safe_count += 1
    total_safe = 5 * 5 - 5

    if safe_count == total_safe:
        elapsed = int(time.time() - data.get("start_time", time.time()))
        score = max(100, 500 - elapsed * 3)
        update_user_score(cb.from_user.id, cb.from_user.full_name, "mine", score, True)
        await state.clear()
        kb = InlineKeyboardBuilder()
        kb.button(text="🔄 Qayta", callback_data="game_mine")
        kb.button(text="🔙 Menyu", callback_data="main_menu")
        await cb.message.edit_text(
            f"🎉 <b>BARCHA XAVFSIZ KATAKLAR OCHILDI!</b>\n"
            f"⏱ Vaqt: {elapsed}s\n💰 Ball: +{score}",
            reply_markup=kb.as_markup(), parse_mode="HTML"
        )
        return

    await state.update_data(opened=opened, safe_count=safe_count)
    await cb.message.edit_reply_markup(reply_markup=make_mine_markup(board, opened))
    await cb.answer(f"✅ Xavfsiz! ({safe_count}/{total_safe})")

# ==================== 8. ZAR O'YINI ====================
@router.callback_query(F.data == "game_dice")
async def start_dice(cb: CallbackQuery):
    kb = InlineKeyboardBuilder()
    for bet in [1, 2, 3, 4, 5, 6]:
        kb.button(text=f"🎲 {bet}", callback_data=f"dice_bet_{bet}")
    kb.adjust(3)
    kb.row(InlineKeyboardButton(text="🔙 Menyu", callback_data="main_menu"))

    await cb.message.edit_text(
        "🎲 <b>ZAR O'YINI</b>\n\n"
        "Qaysi raqam tushishini bashorat qiling!\n"
        "To'g'ri bo'lsa: +100 ball\n"
        "Yaqin (±1): +30 ball\n\n"
        "Raqam tanlang (1-6):",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

@router.callback_query(F.data.startswith("dice_bet_"))
async def play_dice(cb: CallbackQuery):
    bet = int(cb.data.split("_")[2])
    result = random.randint(1, 6)

    dice_faces = ["", "1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"]

    if bet == result:
        score = 100
        text = f"🎉 <b>TOPDINGIZ!</b> +{score} ball"
        won = True
    elif abs(bet - result) == 1:
        score = 30
        text = f"👍 <b>Yaqin!</b> +{score} ball"
        won = False
    else:
        score = 0
        text = "😔 Omad yo'q!"
        won = False

    if score > 0:
        update_user_score(cb.from_user.id, cb.from_user.full_name, "dice", score, won)

    kb = InlineKeyboardBuilder()
    kb.button(text="🔄 Qayta", callback_data="game_dice")
    kb.button(text="🔙 Menyu", callback_data="main_menu")

    await cb.message.edit_text(
        f"🎲 <b>ZAR O'YINI</b>\n\n"
        f"🎯 Sizning taxminingiz: {dice_faces[bet]}\n"
        f"🎲 Zar natijasi: {dice_faces[result]}\n\n"
        f"{text}",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

# ==================== 9. SO'Z TOPISH ====================
WORD_LIST = [
    ("PYTHON", "Dasturlash tili 🐍"),
    ("TELEGRAM", "Messenjer ilovasi 📱"),
    ("KOMPYUTER", "Elektron hisoblash mashinasi 💻"),
    ("INTERNET", "Global tarmoq 🌐"),
    ("DASTUR", "Kompyuter uchun kod 💾"),
    ("ROBOT", "Avtomatik mashina 🤖"),
    ("KITOB", "O'qish uchun nashr 📚"),
    ("MUZIKA", "Ohang va sur'at 🎵"),
    ("FUTBOL", "Top o'yini ⚽"),
    ("MAKTAB", "Ta'lim muassasasi 🏫"),
    ("SHAMOL", "Havo harakati 💨"),
    ("DENGIZ", "Katta suv havzasi 🌊"),
    ("OLMA", "Qizil meva 🍎"),
    ("BAHOR", "Yil fasli 🌸"),
    ("YULDUZ", "Koinotdagi nur ⭐"),
]

def scramble_word(word: str) -> str:
    letters = list(word)
    random.shuffle(letters)
    while "".join(letters) == word:
        random.shuffle(letters)
    return "".join(letters)

@router.callback_query(F.data == "game_word")
async def start_word(cb: CallbackQuery, state: FSMContext):
    word, hint = random.choice(WORD_LIST)
    scrambled = scramble_word(word)
    await state.set_state(WordScrambleState.guessing)
    await state.update_data(word=word, attempts=0, start_time=time.time(), hint_used=False)

    kb = InlineKeyboardBuilder()
    kb.button(text="💡 Ko'rsatma", callback_data="word_hint")
    kb.button(text="🔙 Bekor qilish", callback_data="main_menu")

    await cb.message.edit_text(
        f"🔤 <b>SO'Z TOPISH</b>\n\n"
        f"Aralashtirilgan harflar:\n"
        f"<code>{'  '.join(scrambled)}</code>\n\n"
        f"📝 Izoh: {hint}\n\n"
        f"So'zni yozing:",
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "word_hint", WordScrambleState.guessing)
async def word_hint(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    word = data["word"]
    hint_letter = word[0]
    await state.update_data(hint_used=True)
    await cb.answer(f"💡 Birinchi harf: {hint_letter}", show_alert=True)

@router.message(WordScrambleState.guessing)
async def check_word(message: Message, state: FSMContext):
    data = await state.get_data()
    word = data["word"]
    attempts = data["attempts"] + 1
    hint_used = data.get("hint_used", False)
    await state.update_data(attempts=attempts)

    kb = InlineKeyboardBuilder()
    kb.button(text="💡 Ko'rsatma", callback_data="word_hint")
    kb.button(text="🔙 Bekor qilish", callback_data="main_menu")

    if message.text.upper() == word:
        elapsed = int(time.time() - data.get("start_time", time.time()))
        score = max(10, 100 - attempts * 10 - elapsed - (20 if hint_used else 0))
        update_user_score(message.from_user.id, message.from_user.full_name, "word", score, True)
        await state.clear()
        kb2 = InlineKeyboardBuilder()
        kb2.button(text="🔄 Qayta", callback_data="game_word")
        kb2.button(text="🔙 Menyu", callback_data="main_menu")
        await message.answer(
            f"🎉 <b>TO'G'RI!</b> So'z: <b>{word}</b>\n"
            f"📊 Urinishlar: {attempts} | ⏱ {elapsed}s\n"
            f"💰 Ball: +{score}",
            reply_markup=kb2.as_markup(),
            parse_mode="HTML"
        )
    else:
        await message.answer(
            f"❌ Noto'g'ri! Yana urinib ko'ring. (#{attempts})",
            reply_markup=kb.as_markup()
        )

# ==================== ISHGA TUSHIRISH ====================
async def main():
    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    dp.include_router(router)

    print("🎮 MEGA GAMES BOT ishga tushdi!")
    print("📊 O'yinlar: TicTacToe, Raqam, Matematika, Slot, RPS, Xotira, Minesweeper, Zar, So'z")
    print("🏆 Reyting va rekord tizimi faol")

    await dp.start_polling(bot, skip_updates=True)

if __name__ == "__main__":
    asyncio.run(main())