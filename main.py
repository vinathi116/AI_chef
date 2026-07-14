# vinnu_chef_final.py
import tkinter as tk
import threading, time, os
import pyttsx3, speech_recognition as sr
from playsound import playsound

# -------------------------
# TTS Setup (Updated)
# -------------------------
import queue
from gtts import gTTS
import tempfile

engine = pyttsx3.init()
engine.setProperty('rate', 150)
voices = engine.getProperty('voices')

# Map system voices (replace with your system's voices if available)
LANG_VOICE = {
    "en-US": voices[0].id,
    "hi-IN": voices[0].id,  # fallback to English if Hindi voice not installed
    "ta-IN": voices[0].id,
    "te-IN": voices[0].id
}
# Updated speak_async to properly use gTTS for non-English languages
def _speech_worker():
    while True:
        text, lang = _speech_queue.get()
        try:
            # Use pyttsx3 only if voice exists for this lang
            voice_id = LANG_VOICE.get(lang)
            if voice_id and lang == "en-US":  # only English guaranteed
                engine.setProperty('voice', voice_id)
                engine.say(text)
                engine.runAndWait()
            else:
                # fallback to gTTS for other languages
                tts_lang = lang.split("-")[0]  # 'hi', 'ta', 'te'
                with tempfile.NamedTemporaryFile(delete=True, suffix=".mp3") as fp:
                    tts = gTTS(text=text, lang=tts_lang)
                    tts.save(fp.name)
                    playsound(fp.name)
        except Exception as e:
            print("TTS error:", e)
        _speech_queue.task_done()

# Speech queue to prevent interruptions
_speech_queue = queue.Queue()

def _speech_worker():
    while True:
        text, lang = _speech_queue.get()
        try:
            # Try pyttsx3 if English or voice exists
            if lang == "en-US" or lang in LANG_VOICE:
                engine.setProperty('voice', LANG_VOICE.get(lang, voices[0].id))
                engine.say(text)
                engine.runAndWait()
            else:
                # fallback to gTTS for unsupported languages
                tts_lang = lang[:2]  # 'hi', 'ta', 'te'
                with tempfile.NamedTemporaryFile(delete=True, suffix=".mp3") as fp:
                    tts = gTTS(text=text, lang=tts_lang)
                    tts.save(fp.name)
                    playsound(fp.name)
        except Exception as e:
            print("TTS error:", e)
        _speech_queue.task_done()

# start speech thread
threading.Thread(target=_speech_worker, daemon=True).start()

def speak_async(text, lang="en-US"):
    _speech_queue.put((text, lang))


# -------------------------
# Config & Data
# -------------------------
RECIPES = {
    "tomato rice": {
        "ingredients": ["1 cup rice", "2 tomatoes", "1 onion", "1 tsp mustard seeds",
                        "Few curry leaves", "Turmeric, salt, oil, coriander leaves"],
        "steps": [
            "Wash and soak the rice for 10 to 15 minutes. Boil until just done and keep aside.",
            "Heat oil in a pan. Add mustard seeds and curry leaves.",
            "Add sliced onions and sauté until golden brown.",
            "Add chopped tomatoes and cook until soft.",
            "Add turmeric, salt and other spices to taste.",
            "Add the boiled rice and gently mix everything together.",
            "Garnish with coriander leaves and serve hot."
        ]
    },
    "egg curry": {
        "ingredients": ["4 eggs", "2 tomatoes", "1 onion", "1 tsp ginger-garlic paste",
                        "Spices, salt, oil, coriander leaves"],
        "steps": [
            "Boil the eggs, peel them, and keep aside.",
            "Heat oil and sauté sliced onions until translucent.",
            "Add ginger-garlic paste and sauté for a minute.",
            "Add chopped tomatoes and cook into a gravy.",
            "Add spices and salt, simmer for a minute.",
            "Add the boiled eggs to the gravy and cook for 5 minutes.",
            "Garnish with coriander and serve."
        ]
    }
}

ALIAS = {
    "tomato": "tomato rice", "tomatoe": "tomato rice", "rice": "tomato rice",
    "egg": "egg curry", "egg curry": "egg curry",
}

KITCHEN_SOUND = "kitchen_sound.mp3"
TALK_GIF = "chef_talking.gif"

# -------------------------
# TTS Setup
# -------------------------
engine = pyttsx3.init()
engine.setProperty('rate', 150)
voices = engine.getProperty('voices')

LANG_VOICE = {
    "en-US": voices[0].id,
    "hi-IN": voices[0].id,  # default English if Hindi voice not installed
    "ta-IN": voices[0].id,
    "te-IN": voices[0].id
}

def speak_async(text, lang="en-US"):
    def _job():
        try:
            engine.setProperty('voice', LANG_VOICE.get(lang, voices[0].id))
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("TTS error:", e)
    threading.Thread(target=_job, daemon=True).start()

recognizer = sr.Recognizer()

# -------------------------
# Background Music
# -------------------------
_bg_music_thread = None
def _bg_music_player(path):
    try:
        while True:
            playsound(path)
    except:
        pass

def start_background_music_if_exists():
    global _bg_music_thread
    if os.path.exists(KITCHEN_SOUND) and _bg_music_thread is None:
        _bg_music_thread = threading.Thread(target=_bg_music_player, args=(KITCHEN_SOUND,), daemon=True)
        _bg_music_thread.start()

# -------------------------
# Vinnu App
# -------------------------
class VinnuApp:
    def __init__(self, root):
        self.root = root
        root.title("Vinnu – Personal AI Chef")
        root.geometry("650x800")
        root.configure(bg="#ffd1dc")  # Attractive pink background

        self.recipe = None
        self.step_idx = 0
        self.selected_lang = "en-US"

        # Chef display with GIF
        self.chef_frame = tk.Frame(root, height=300, width=550, bg="#ffe0bd")
        self.chef_frame.pack(pady=10)
        self.chef_frame.pack_propagate(False)
        self.label_img = tk.Label(self.chef_frame, bg="#ffe0bd")
        self.label_img.pack()
        self.talk_frames = []
        self.load_gif(TALK_GIF)

        # Output
        self.output_var = tk.StringVar(value="Hello! I am Vinnu, your AI Chef!")
        tk.Label(root, textvariable=self.output_var, wraplength=600, font=("Arial", 14, "bold"), bg="#ffd1dc").pack(pady=8)

        # Language selection
        lang_frame = tk.Frame(root, bg="#ffd1dc")
        lang_frame.pack(pady=6)
        tk.Label(lang_frame, text="Select Language:", bg="#ffd1dc", font=("Arial",12)).grid(row=0, column=0, padx=5)
        self.lang_var = tk.StringVar(value="en-US")
        tk.OptionMenu(lang_frame, self.lang_var, "en-US", "hi-IN", "ta-IN", "te-IN").grid(row=0, column=1, padx=5)
        tk.Button(lang_frame, text="Confirm", bg="#ff6f61", fg="white", font=("Arial",10,"bold"),
                  command=self.confirm_language).grid(row=0, column=2, padx=8)

        # Dish selection
        dish_frame = tk.Frame(root, bg="#ffd1dc")
        dish_frame.pack(pady=6)
        tk.Label(dish_frame, text="Enter Dish:", bg="#ffd1dc", font=("Arial",12)).grid(row=0, column=0)
        self.dish_entry = tk.Entry(dish_frame, width=30, font=("Arial",12))
        self.dish_entry.grid(row=0, column=1, padx=6)
        tk.Button(dish_frame, text="Listen", bg="#4caf50", fg="white", font=("Arial",10,"bold"),
                  command=self.listen_and_fill_dish).grid(row=0, column=2, padx=4)
        tk.Button(dish_frame, text="Start Recipe", bg="#2196f3", fg="white", font=("Arial",10,"bold"),
                  command=self.get_recipe).grid(row=0, column=3, padx=4)

        # Steps display
        self.step_label = tk.Label(root, text="", wraplength=600, font=("Arial", 13), justify="left", bg="#ffd1dc")
        self.step_label.pack(pady=10)
        self.ready_label = tk.Label(root, text="", font=("Arial", 12, "italic"), bg="#ffd1dc")
        self.ready_label.pack()

        # Step controls
        btn_frame = tk.Frame(root, bg="#ffd1dc")
        btn_frame.pack(pady=6)
        self.next_btn = tk.Button(btn_frame, text="Next", width=14, bg="#ff9800", fg="white", command=self.next_step)
        self.listen_yes_btn = tk.Button(btn_frame, text="Listen YES", width=14, bg="#f44336", fg="white", command=self.listen_for_yes)
        self.next_btn.grid(row=0, column=0, padx=8)
        self.listen_yes_btn.grid(row=0, column=1, padx=8)

        # Continue / exit
        cont_frame = tk.Frame(root, bg="#ffd1dc")
        cont_frame.pack(pady=6)
        self.another_btn = tk.Button(cont_frame, text="Another Recipe", bg="#9c27b0", fg="white", command=self.another_recipe)
        self.exit_btn = tk.Button(cont_frame, text="Exit", bg="#607d8b", fg="white", command=self.exit_app)
        self.another_btn.grid(row=0, column=0, padx=10)
        self.exit_btn.grid(row=0, column=1, padx=10)

        start_background_music_if_exists()
        speak_async("Hello! I am Vinnu, your personal AI Chef! Please select your language.", self.selected_lang)

    # -------------------------
    # GIF Display (no flicker)
    # -------------------------
    def load_gif(self, path):
        if os.path.exists(path):
            i = 0
            try:
                while True:
                    frame = tk.PhotoImage(file=path, format=f"gif -index {i}")
                    # copy frame to avoid flicker
                    bg_frame = tk.PhotoImage(width=frame.width(), height=frame.height())
                    bg_frame.tk.call(bg_frame, 'copy', frame)
                    self.talk_frames.append(bg_frame)
                    i += 1
            except:
                pass
            if self.talk_frames:
                self.animate_gif(0)

    def animate_gif(self, idx):
        frame = self.talk_frames[idx % len(self.talk_frames)]
        self.label_img.config(image=frame, bg="#ffe0bd")  # solid bg to avoid flash
        self.root.after(150, lambda: self.animate_gif(idx+1))

    # -------------------------
    # Language
    # -------------------------
    def confirm_language(self):
        self.selected_lang = self.lang_var.get()
        lang_name = {"en-US":"English","hi-IN":"Hindi","ta-IN":"Tamil","te-IN":"Telugu"}.get(self.selected_lang,"English")
        self.output_var.set(f"Language selected: {lang_name}")
        speak_async(f"You selected {lang_name}", self.selected_lang)

    # -------------------------
    # Speech
    # -------------------------
    def listen_and_fill_dish(self):
        def cb(text):
            if text:
                self.dish_entry.delete(0, tk.END)
                self.dish_entry.insert(0, text.lower())
                self.output_var.set("Heard dish: " + text)
            else:
                self.output_var.set("No speech detected.")
        threading.Thread(target=self._listen_once, args=(cb,)).start()

    def listen_for_yes(self):
        def cb(text):
            if not text:
                self.output_var.set("Didn't hear anything.")
                return
            if any(k in text.lower() for k in ["yes","ok","next","go"]):
                self.next_step()
            else:
                self.output_var.set("Heard: " + text)
        threading.Thread(target=self._listen_once, args=(cb,)).start()

    def _listen_once(self, callback, timeout=6, phrase_time_limit=6):
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                text = recognizer.recognize_google(audio, language=self.selected_lang)
                callback(text)
        except:
            callback("")

    # -------------------------
    # Recipe Flow
    # -------------------------
    def get_recipe(self):
        raw = self.dish_entry.get().strip().lower()
        key = ALIAS.get(raw, raw)
        if key not in RECIPES:
            self.output_var.set("Sorry, I don't know that recipe.")
            speak_async("Sorry, I don't know that recipe.", self.selected_lang)
            return
        self.recipe = key
        self.step_idx = -1
        ingredients = RECIPES[self.recipe]["ingredients"]
        ing_text = "Ingredients required: " + ", ".join(ingredients)
        self.step_label.config(text=ing_text)
        speak_async(ing_text, self.selected_lang)
        self.ready_label.config(text="Ready for first step? Click Next or say YES.")

    def next_step(self):
        self.step_idx += 1
        steps = RECIPES[self.recipe]["steps"]
        if self.step_idx < len(steps):
            text = steps[self.step_idx]
            self.step_label.config(text=f"Step {self.step_idx+1}/{len(steps)}:\n{text}")
            speak_async(text, self.selected_lang)  # speak step in selected language
            self.ready_label.config(text="Ready for next step? Click Next or say YES.")
        else:
            self.step_label.config(text="Recipe complete!")
            speak_async(f"You've finished {self.recipe}. Do you want another recipe or exit?", self.selected_lang)
            self.ready_label.config(text="Choose: Another Recipe or Exit")

    def another_recipe(self):
        self.recipe = None
        self.step_idx = 0
        self.dish_entry.delete(0, tk.END)
        self.step_label.config(text="")
        self.ready_label.config(text="")
        speak_async("Okay, which recipe would you like next?", self.selected_lang)

    def exit_app(self):
        speak_async("Thank you for using Vinnu. Goodbye!", self.selected_lang)
        self.root.after(2000, self.root.quit)


# -------------------------
# Run App
# -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = VinnuApp(root)
    start_background_music_if_exists()
    root.mainloop()
