import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import random
from datetime import datetime

QUOTES_FILE = "quotes.json"
HISTORY_FILE = "history.json"

# ---------- Предопределённые цитаты ----------
DEFAULT_QUOTES = [
    {"text": "Будь тем изменением, которое хочешь видеть в мире.", "author": "Махатма Ганди", "topic": "Мотивация"},
    {"text": "Жизнь — это то, что происходит, пока мы строим планы.", "author": "Джон Леннон", "topic": "Жизнь"},
    {"text": "Сложности — это возможность стать лучше.", "author": "Альберт Эйнштейн", "topic": "Мотивация"},
    {"text": "Не ошибается тот, кто ничего не делает.", "author": "Теодор Рузвельт", "topic": "Ошибки"},
    {"text": "Вдохновение существует, но оно должно застать вас за работой.", "author": "Пабло Пикассо", "topic": "Творчество"},
]

# ---------- Загрузка/сохранение ----------
def load_json(filename, default):
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ---------- Главное окно ----------
root = tk.Tk()
root.title("Random Quote Generator")
root.geometry("800x650")

# Данные приложения
quotes = load_json(QUOTES_FILE, DEFAULT_QUOTES)
history = load_json(HISTORY_FILE, [])

# ---------- Фрейм генерации цитаты ----------
frame_generate = tk.LabelFrame(root, text="Случайная цитата", padx=10, pady=10)
frame_generate.pack(fill="x", padx=10, pady=5)

lbl_quote_text = tk.Label(frame_generate, text="Нажмите кнопку, чтобы сгенерировать цитату",
                          wraplength=700, font=("Arial", 12), justify="center")
lbl_quote_text.pack(pady=5)

lbl_quote_author = tk.Label(frame_generate, text="", font=("Arial", 10, "italic"))
lbl_quote_author.pack()

btn_generate = tk.Button(frame_generate, text="Сгенерировать цитату", command=lambda: generate_quote())
btn_generate.pack(pady=5)

def generate_quote():
    if not quotes:
        messagebox.showwarning("Нет цитат", "Список цитат пуст. Добавьте новые цитаты.")
        return
    quote = random.choice(quotes)
    # Добавляем в историю с отметкой времени
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.append({
        "text": quote["text"],
        "author": quote["author"],
        "topic": quote["topic"],
        "timestamp": timestamp
    })
    save_json(HISTORY_FILE, history)
    # Показываем на экране
    lbl_quote_text.config(text=f"\"{quote['text']}\"")
    lbl_quote_author.config(text=f"— {quote['author']} ({quote['topic']})")
    refresh_history()

# ---------- Фрейм истории ----------
frame_history = tk.LabelFrame(root, text="История сгенерированных цитат", padx=10, pady=10)
frame_history.pack(fill="both", expand=True, padx=10, pady=5)

# Listbox для истории с прокруткой
listbox_history = tk.Listbox(frame_history, height=12, font=("Consolas", 10))
scrollbar = tk.Scrollbar(frame_history, orient="vertical", command=listbox_history.yview)
listbox_history.configure(yscrollcommand=scrollbar.set)

listbox_history.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

def refresh_history(filtered=None):
    """Обновить отображение истории (по умолчанию все записи)."""
    listbox_history.delete(0, tk.END)
    data = filtered if filtered is not None else history
    for entry in data:
        display = f"[{entry['timestamp']}] \"{entry['text']}\" — {entry['author']} ({entry['topic']})"
        listbox_history.insert(tk.END, display)

# ---------- Фильтры ----------
frame_filter = tk.LabelFrame(root, text="Фильтрация истории", padx=10, pady=10)
frame_filter.pack(fill="x", padx=10, pady=5)

tk.Label(frame_filter, text="Автор:").grid(row=0, column=0, sticky="w")
combo_author_filter = ttk.Combobox(frame_filter, state="readonly", width=20)
combo_author_filter.grid(row=0, column=1, padx=5)

tk.Label(frame_filter, text="Тема:").grid(row=0, column=2, sticky="w")
combo_topic_filter = ttk.Combobox(frame_filter, state="readonly", width=20)
combo_topic_filter.grid(row=0, column=3, padx=5)

def update_filter_combos():
    authors = sorted({h["author"] for h in history})
    topics = sorted({h["topic"] for h in history})
    combo_author_filter["values"] = ["Все"] + authors
    combo_topic_filter["values"] = ["Все"] + topics
    combo_author_filter.current(0)
    combo_topic_filter.current(0)

def apply_filter():
    author = combo_author_filter.get()
    topic = combo_topic_filter.get()
    filtered = history
    if author and author != "Все":
        filtered = [h for h in filtered if h["author"] == author]
    if topic and topic != "Все":
        filtered = [h for h in filtered if h["topic"] == topic]
    refresh_history(filtered)

def reset_filter():
    combo_author_filter.current(0)
    combo_topic_filter.current(0)
    refresh_history()

btn_apply_filter = tk.Button(frame_filter, text="Применить фильтр", command=apply_filter)
btn_apply_filter.grid(row=0, column=4, padx=5)

btn_reset_filter = tk.Button(frame_filter, text="Сбросить", command=reset_filter)
btn_reset_filter.grid(row=0, column=5, padx=5)

# ---------- Добавление новой цитаты ----------
frame_add = tk.LabelFrame(root, text="Добавить новую цитату в коллекцию", padx=10, pady=10)
frame_add.pack(fill="x", padx=10, pady=5)

tk.Label(frame_add, text="Текст цитаты:").grid(row=0, column=0, sticky="w")
entry_new_text = tk.Entry(frame_add, width=40)
entry_new_text.grid(row=0, column=1, padx=5)

tk.Label(frame_add, text="Автор:").grid(row=0, column=2, sticky="w")
entry_new_author = tk.Entry(frame_add, width=20)
entry_new_author.grid(row=0, column=3, padx=5)

tk.Label(frame_add, text="Тема:").grid(row=0, column=4, sticky="w")
entry_new_topic = tk.Entry(frame_add, width=15)
entry_new_topic.grid(row=0, column=5, padx=5)

def add_new_quote():
    text = entry_new_text.get().strip()
    author = entry_new_author.get().strip()
    topic = entry_new_topic.get().strip()

    if not text or not author or not topic:
        messagebox.showerror("Ошибка", "Все поля (текст, автор, тема) должны быть заполнены.")
        return

    new_quote = {"text": text, "author": author, "topic": topic}
    quotes.append(new_quote)
    save_json(QUOTES_FILE, quotes)

    messagebox.showinfo("Успех", "Новая цитата добавлена в коллекцию!")
    entry_new_text.delete(0, tk.END)
    entry_new_author.delete(0, tk.END)
    entry_new_topic.delete(0, tk.END)

btn_add = tk.Button(frame_add, text="Добавить цитату", command=add_new_quote)
btn_add.grid(row=0, column=6, padx=5)

# ---------- Инициализация ----------
refresh_history()
update_filter_combos()

root.mainloop()