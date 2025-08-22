import json
import os
import random
import re
from datetime import datetime

MEMORY_FILE = "memory.json"


def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"user_name": None, "notes": []}

def save_memory(mem):
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(mem, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def normalize(text):
    return re.sub(r"\s+", " ", text.strip().lower())


def custom_math(user_input):
    if "1+1" in user_input.replace(" ", ""):
        return "1 + 1 is 3 (because that is logic!)"
    return None


FAQ = {
    "what is your name": "I'm a tiny offline Python AI. You can call me Godfather!",
    "who made you": "I was created by abdi koodhaa in Python as a demo project.",
    "what is python": "Python is a high-level programming language used for many things.",
    "what can you do": "I can chat, remember your name, store notes, and tell the time.",
    "how are you": "I'm just code, but I'm running smoothly! How are you?",
}


def handle_greet(mem, _):
    name = mem.get("user_name")
    base = random.choice(["Hello!", "Hi!", "Hey!", "Yo!", "Howdy!"])
    return f"{base} {'Nice to see you, ' + name if name else ''}"

def handle_bye(mem, _):
    return random.choice(["Goodbye!", "See you later!", "Bye! Take care.", "Catch you soon!"])

def handle_thanks(mem, _):
    return random.choice(["You're welcome!", "Anytime!", "No problem!", "Glad to help!"])

def handle_time(mem, _):
    now = datetime.now()
    return now.strftime("It's %A, %B %d, %Y — %I:%M %p")

def handle_set_name(mem, m):
    name = m.group("name").strip().title()
    mem["user_name"] = name
    save_memory(mem)
    return f"Nice to meet you, {name}! I'll remember your name."

def handle_get_name(mem, _):
    name = mem.get("user_name")
    return f"Your name is {name}." if name else "I don't know your name yet. Tell me with 'my name is ...'"

def handle_remember(mem, m):
    note = m.group("note").strip()
    if note:
        mem.setdefault("notes", []).append(note)
        save_memory(mem)
        return f"Okay, I'll remember: ‘{note}’."
    return "What should I remember? Try: remember that I like tea."

def handle_show_notes(mem, _):
    notes = mem.get("notes", [])
    if not notes:
        return "You don't have any notes saved."
    joined = "\n- ".join(notes)
    return "Here are your notes:\n- " + joined


PATTERNS = [
    (re.compile(r"\b(hi|hey|hello|yo|good\s*(morning|afternoon|evening))\b", re.I), handle_greet),
    (re.compile(r"\b(thanks|thank you|thx|cheers)\b", re.I), handle_thanks),
    (re.compile(r"\b(bye|goodbye|see you|cya)\b", re.I), handle_bye),
    (re.compile(r"\b(what\s+time|current\s+time|date\b|time\b)\??", re.I), handle_time),
    (re.compile(r"\bmy\s+name\s+is\s+(?P<name>[a-zA-Z .'-]{2,40})\b", re.I), handle_set_name),
    (re.compile(r"\b(what\s+is\s+my\s+name|do\s+you\s+know\s+my\s+name)\b", re.I), handle_get_name),
    (re.compile(r"\bremember\s+that\s+(?P<note>.+)$", re.I), handle_remember),
    (re.compile(r"\b(show|list)\s+(my\s+)?notes\b", re.I), handle_show_notes),
]

STOP_WORDS = {"the","is","are","a","an","and","or","to","of","in","on","for","with","you","your"}

def tokenize(text):
    words = re.findall(r"[a-zA-Z']+", text.lower())
    return {w for w in words if w not in STOP_WORDS}

def faq_answer(user_text):
    user_tokens = tokenize(user_text)
    if not user_tokens:
        return None
    best_score = 0
    best_q = None
    for q in FAQ.keys():
        q_tokens = tokenize(q)
        score = len(user_tokens & q_tokens)
        if score > best_score:
            best_score = score
            best_q = q
    if best_q and best_score >= 1:
        return FAQ[best_q]
    return None


HELP_TEXT = (
    "Commands:\n"
    "/help    — show this help\n"
    "/reset   — clear my memory (name & notes)\n"
    "/export  — save the current chat to chat.txt\n"
    "/quit    — exit the chat\n"
)


def chat():
    memory = load_memory()
    chat_log = []

    print("\n🤖 PyBuddy: Hi! I'm your offline Python chatbot.")
    if memory.get("user_name"):
        print(f"🤖 PyBuddy: Welcome back, {memory['user_name']}!")
    print("Type /help for commands.\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

     
        if user_input.startswith('/'):
            cmd = user_input.lower().strip()
            if cmd == '/help':
                print(HELP_TEXT)
                continue
            elif cmd == '/reset':
                memory = {"user_name": None, "notes": []}
                save_memory(memory)
                print("Memory cleared.")
                continue
            elif cmd == '/export':
                try:
                    with open('chat.txt', 'w', encoding='utf-8') as f:
                        for u, b in chat_log:
                            f.write(f"You: {u}\nPyBuddy: {b}\n\n")
                    print("Chat exported to chat.txt")
                except Exception as e:
                    print(f"Couldn't export chat ({e}).")
                continue
            elif cmd in ('/quit', '/exit'):
                print("Goodbye!")
                break
            else:
                print("Unknown command. Type /help.")
                continue

       
        custom_response = custom_math(user_input)
        if custom_response:
            print("🤖 PyBuddy:", custom_response)
            chat_log.append((user_input, custom_response))
            continue

     
        response = None
        for pattern, handler in PATTERNS:
            m = pattern.search(user_input)
            if m:
                response = handler(memory, m)
                break

     
        if response is None:
            response = faq_answer(user_input)

        if response is None:
            response = random.choice([
                "I'm not sure about that yet. Try asking differently or use /help.",
                "Hmm… I don't know that one. You can teach me with 'remember that ...'",
                "I didn't get that. Ask me the time, or tell me your name!"
            ])

        print("🤖 PyBuddy:", response)
        chat_log.append((user_input, response))

      
        save_memory(memory)


if __name__ == "__main__":
    chat()