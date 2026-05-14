from llama_cpp import Llama
import tkinter as tk
from tkinter import scrolledtext, ttk, messagebox
import json
import random
import os
from PIL import Image, ImageTk

# Initialize AI model
llm = Llama(
    model_path=r"C:\Users\Esther\Desktop\ai_models\deepseek-coder-v2-lite-instruct-q4_0.gguf",
    n_ctx=2048,
    n_threads=4
)

# Story Progression
STORY_ARC = {
    5: "A woman in a white coat put me in a capsule filled with viscous liquid... I couldn't move...",
    10: "I r-remember a robotic voice... saying: Initiating brain formatting system with Silicon Indalo.",
    15: "Flashes of the accident... a containment breach... screaming... then nothing...",
    21: "The full truth emerges - you volunteered for this. The memory wipe wasn't an accident."
}

# Memory triggers and fragments
MEMORY_TRIGGERS = {
    "white coat": {
        "fragment": "(White Coat) The woman in the white coat... she's EVIL... she's very evil...",
        "clue": "(looks furious) I remember a woman... she was wearing a doctor's uniform...",
        "hints": ["coat", "doctor", "evil", "white"],
        "keywords": ["woman", "doctor", "scientist", "uniform", "evil", "white", "coat", "lab", "experiment"]
    },
    "viscous": {
        "fragment": " (Viscous) A woman... put something viscous in my ear... it went all the way to my brain... IT HURTS... IT HURTS... IT HURTS... HELP.",
        "clue": "(looks sad) A liquid metal... thick... it was very... v-visc...? Help me with that word...",
        "hints": ["liquid", "metal", "state", "slimy"],
        "keywords": ["liquid", "ear", "brain", "hurt", "pain", "metal", "injection", "syringe", "fluid"]
    },
    "fluorescent": {
        "fragment": "(Fluorescent) The buzzing lights... they never turned off...",
        "clue": "(squints) Too bright... ALWAYS too bright...",
        "hints": ["light", "buzzing", "ceiling", "glow"],
        "keywords": ["light", "bright", "lamp", "ceiling", "hospital", "room", "glow", "eyes"]
    },
    "capsule": {
        "fragment": "(Capsule) Someone forced me into a capsule... I couldn't move...",
        "clue": "(looks sad) She put me in a very small container...",
        "hints": ["small", "enclosed", "tight", "container"],
        "keywords": ["container", "small", "tight", "claustrophobia", "trapped", "machine", "tube"]
    },
    "brain": {
        "fragment": "(Brain) SHE started touching my brain with that viscous liquid...",
        "clue": "(frowns) Brain... Damage... Forget...",
        "hints": ["think", "skull", "logic", "memory"],
        "keywords": ["mind", "head", "skull", "memory", "forget", "damage", "surgery", "operation"]
    },
    "bandage": {
        "fragment": "(Bandage) Something wrapped tight around my head... stained red...",
        "clue": "(presses face) I feel... EXTREME PAIN in my head... Something covers head...",
        "hints": ["wound", "wrap", "bleeding", "gauze"],
        "keywords": ["blood", "wound", "injury", "head", "hurt", "red", "gauze"]
    },
    "knife": {
        "fragment": "(Knife) The glint of metal... so precise... so cold...",
        "clue": "(presses face) Cutting... they were cutting... but where?",
        "hints": ["blade", "surgery", "sharp", "instrument"],
        "keywords": ["cut", "surgery", "sharp", "metal", "scalpel", "operation", "blood"]
    },
    "monitor": {
        "fragment": "(Monitor)That constant beeping... faster when I panicked...",
        "clue": "(covers ears) The sound... matching my heartbeat... why?",
        "hints": ["hospital", "beep", "heart", "machine"],
        "keywords": ["beep", "sound", "machine", "hospital", "screen", "heart", "pulse"]
    },
    "goat": {
        "fragment": "(Goat) HELP. HELP. HELP. HELP. HELP. HELP.",
        "clue": "(covers ears) GOAT... APROACHING...",
        "hints": ["animal", "big", "scream", "corpse"],
        "keywords": ["goat", "animal", "farm", "scream", "help", "fear", "terror", "hooves"]
    },
    "catalina": {
        "fragment": "(Catalina) I was trying to help... help her... I feel bad for those kids...",
        "clue": "(presses face) Cata... ina... I'm sorry... Pu**le girl...",
        "hints": ["girl", "sister", "green hair", "pale"],
        "keywords": ["sister", "family", "mother", "girl", "help", "purple", "pale", "child"]
    },
    "kids": {
        "fragment": "(Kids) They were innocent... One of them was just another experiment by the scary woman...",
        "clue": "(looks sad) Young... they were too young...",
        "hints": ["young", "innocent", "childish", "experiment"],
        "keywords": ["children", "young", "innocent", "experiment", "school", "play", "hurt"]
    },
    "purple": {
        "fragment": "(Purple) The purple girl... Ca-ta-li.. She needs my help...",
        "clue": "(looks down) I fought my sister, my friend... she is a color...",
        "hints": ["color", "power", "violet", "lavander"],
        "keywords": ["color", "sister", "fight", "power", "magic", "yellow", "lavander", "red", "blue"]
    }
}

# Game state
memory = {
    "unlocked": [],
    "progress": 0,
    "heard_hints": [],
    "heard_stories": []
}

# Windows 98 SE color scheme
BG_COLOR = "#c0c0c0"
TEXT_BG = "#141414"
TEXT_FG = "#ffffff"
SELECT_COLOR = "#000080"
BUTTON_COLOR = "#c0c0c0"
BUTTON_ACTIVE = "#a0a0a0"
FONT = ("Courier New", 10)

class AlinaGIFManager:
    def __init__(self, root):
        self.root = root
        self.current_gif = None
        self.label = tk.Label(root, bg=TEXT_BG)
        self.label.pack()
        
        # Load all GIFs (replace with your actual file paths)
        self.gifs = {
            # Basic states
            "default": self._load_gif("alina.gif"),
            "calm": self._load_gif("alina_calm.gif"),

            # Phisical actions
            "shivers": self._load_gif("alina_shivers.gif"),     #escalofrios
            "looks_down": self._load_gif("alina_look_down.gif"), 
            "squints": self._load_gif("alina_squints.gif"),     #entrecerrar los ojos
            "frowns": self._load_gif("alina_frowns.gif"),   #frunce las cejas
            "covers_ears": self._load_gif("alina_covers_ears.gif"),

            # Emotions
            "sad": self._load_gif("alina_sad.gif"),
            "hungry": self._load_gif("alina_hungry.gif"),
            "anxious": self._load_gif("alina_anxious.gif"),
            "pain": self._load_gif("alina_pain.gif"),
            "mad": self._load_gif("alina_mad.gif")
        }
        
        # Mapping from text triggers to GIFs
        self.action_map = {
            "(shivers)": "shivers",
            "(looks down)": "looks_down",
            "(squints)": "squints",
            "(frowns)": "frowns",
            "(covers ears)": "covers_ears",
            "(presses face)": "pain",
            "(glances around)": "default",
            "(looks furious)": "mad",
            "(smiles weakly)": "default",
            "(looks confused)": "default",
            "(looks sad)": "sad"
        }
        
        self.set_gif("default")
    
    def _load_gif(self, path, size=150):
        try:
            gif = Image.open(path)
            frames = []
            try:
                while True:
                    frame = gif.copy()
                    frame.thumbnail((size, size), Image.LANCZOS)
                    frames.append(ImageTk.PhotoImage(frame))
                    gif.seek(len(frames))
            except EOFError:
                pass
            return frames
        except Exception as e:
            print(f"Error loading GIF {path}: {e}")
            return None
    
    def set_gif(self, gif_key):
        if gif_key not in self.gifs or not self.gifs[gif_key]:
            gif_key = "default"
        
        if self.current_gif != gif_key:
            self.current_gif = gif_key
            self.frames = self.gifs[gif_key]
            self.frame_index = 0
            self.animate(100)
    
    def animate(self, delay):
        if hasattr(self, 'frames') and self.frames:
            self.label.config(image=self.frames[self.frame_index])
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.root.after(delay, lambda: self.animate(delay))
    
    def update_from_text(self, text):
        # Check for specific actions first
        for trigger, gif_key in self.action_map.items():
            if trigger in text:
                self.set_gif(gif_key)
                return
        
        # Fallback to emotion detection
        emotion_words = {
            "sad": ["sad", "cry", "tears", "depressed"],
            "hungry": ["hungry", "starving", "food", "eat"],
            "anxious": ["anxious", "nervous", "scared", "fear", "panic"],
            "pain": ["pain", "hurt", "ache", "sore", "injured"],
            "calm": ["calm", "peace", "relax", "quiet"],
            "mad": ["mad", "angry", "furious", "rage", "yell"]
        }
        
        text_lower = text.lower()
        for emotion, words in emotion_words.items():
            if any(word in text_lower for word in words):
                self.set_gif(emotion)
                return
        
        # Default if nothing matches
        self.set_gif("default")

class LoreWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Alina's Story")
        self.geometry("600x400")
        self.configure(bg=BG_COLOR)
        
        border = tk.Frame(self, bg="#808080", bd=1, relief="sunken")
        border.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        inner_frame = tk.Frame(border, bg=BG_COLOR)
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        self.text = scrolledtext.ScrolledText(
            inner_frame,
            wrap=tk.WORD,
            font=FONT,
            bg=TEXT_BG,
            fg=TEXT_FG,
            insertbackground=TEXT_FG,
            selectbackground=SELECT_COLOR,
            padx=10,
            pady=10,
            relief="flat"
        )
        self.text.pack(fill=tk.BOTH, expand=True)
        self.update_story()
    
    def update_story(self):
        self.text.config(state=tk.NORMAL)
        self.text.delete(1.0, tk.END)
        
        for milestone in sorted(STORY_ARC.keys()):
            if milestone <= memory["progress"]:
                self.text.insert(tk.END, f"=== At {milestone} memories ===\n", "title")
                self.text.insert(tk.END, STORY_ARC[milestone] + "\n\n")
        
        if memory["unlocked"]:
            self.text.insert(tk.END, "\n=== Memory Fragments ===\n", "title")
            for trigger in memory["unlocked"]:
                self.text.insert(tk.END, f"• {MEMORY_TRIGGERS[trigger]['fragment']}\n")
        
        if not memory["heard_stories"] and not memory["unlocked"]:
            self.text.insert(tk.END, "No story fragments recovered yet...")
        
        self.text.tag_config("title", foreground="#ffff00")
        self.text.config(state=tk.DISABLED)

class MemoryGallery(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("Memory Reconstruction")
        self.geometry("600x500")
        self.configure(bg=BG_COLOR)
        
        border = tk.Frame(self, bg="#808080", bd=1, relief="sunken")
        border.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        inner_frame = tk.Frame(border, bg=BG_COLOR)
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        self.notebook = ttk.Notebook(inner_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        style = ttk.Style()
        style.configure("TNotebook", background=BG_COLOR)
        style.configure("TNotebook.Tab", background=BUTTON_COLOR, font=FONT)
        
        # Fragments Tab
        self.mem_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.mem_frame, text="Fragments")
        
        # Scrollbars for Fragments
        mem_vscroll = tk.Scrollbar(self.mem_frame, orient="vertical")
        mem_hscroll = tk.Scrollbar(self.mem_frame, orient="horizontal")
        
        self.mem_list = tk.Listbox(
            self.mem_frame,
            font=FONT,
            bg=TEXT_BG,
            fg=TEXT_FG,
            selectbackground=SELECT_COLOR,
            selectforeground=TEXT_FG,
            relief="sunken",
            borderwidth=1,
            yscrollcommand=mem_vscroll.set,
            xscrollcommand=mem_hscroll.set
        )
        mem_vscroll.config(command=self.mem_list.yview)
        mem_hscroll.config(command=self.mem_list.xview)
        
        self.mem_list.grid(row=0, column=0, sticky="nsew")
        mem_vscroll.grid(row=0, column=1, sticky="ns")
        mem_hscroll.grid(row=1, column=0, sticky="ew")
        
        self.mem_frame.grid_rowconfigure(0, weight=1)
        self.mem_frame.grid_columnconfigure(0, weight=1)
        
        # Hints Tab
        self.hints_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.hints_frame, text="Hints")
        
        # Scrollbars for Hints
        hints_vscroll = tk.Scrollbar(self.hints_frame, orient="vertical")
        hints_hscroll = tk.Scrollbar(self.hints_frame, orient="horizontal")
        
        self.hints_list = tk.Listbox(
            self.hints_frame,
            font=FONT,
            bg=TEXT_BG,
            fg=TEXT_FG,
            selectbackground=SELECT_COLOR,
            selectforeground=TEXT_FG,
            relief="sunken",
            borderwidth=1,
            yscrollcommand=hints_vscroll.set,
            xscrollcommand=hints_hscroll.set
        )
        hints_vscroll.config(command=self.hints_list.yview)
        hints_hscroll.config(command=self.hints_list.xview)
        
        self.hints_list.grid(row=0, column=0, sticky="nsew")
        hints_vscroll.grid(row=0, column=1, sticky="ns")
        hints_hscroll.grid(row=1, column=0, sticky="ew")
        
        self.hints_frame.grid_rowconfigure(0, weight=1)
        self.hints_frame.grid_columnconfigure(0, weight=1)
        
        self.progress_label = ttk.Label(
            inner_frame,
            text=f"Recovered: {memory['progress']}/{len(MEMORY_TRIGGERS)}",
            font=FONT,
            background=BG_COLOR
        )
        self.progress_label.pack(pady=5)
        
        tk.Button(
            inner_frame,
            text="View Full Story", 
            command=self.show_story,
            font=FONT,
            bg=BUTTON_COLOR,
            activebackground=BUTTON_ACTIVE,
            relief="raised",
            borderwidth=2
        ).pack(pady=5)
        
        self.auto_refresh()
    
    def show_story(self):
        LoreWindow(self)
    
    def auto_refresh(self):
        current_tab = self.notebook.index("current")
        
        self.mem_list.delete(0, tk.END)
        for trigger in memory["unlocked"]:
            self.mem_list.insert(tk.END, f"• {MEMORY_TRIGGERS[trigger]['fragment']}")
        
        if not memory["unlocked"]:
            self.mem_list.insert(tk.END, "No memories recovered yet...")
        
        self.hints_list.delete(0, tk.END)
        for hint in memory["heard_hints"]:
            self.hints_list.insert(tk.END, f"- {hint}")
        
        self.progress_label.config(
            text=f"Recovered: {memory['progress']}/{len(MEMORY_TRIGGERS)}"
        )
        
        self.notebook.select(current_tab)
        
        if memory["progress"] == len(MEMORY_TRIGGERS):
            if not hasattr(self, 'completion_label'):
                self.completion_label = ttk.Label(
                    self.mem_frame,
                    text="ALL MEMORIES RECOVERED!",
                    font=("Arial", 12, "bold"),
                    foreground="#ffff00",
                    background=TEXT_BG
                )
                self.completion_label.pack()
        
        self.after(300, self.auto_refresh)

class AriaChatApp:
    def __init__(self, root):
        self.root = root
        self.setup_ui()
        self.load_progress()
        self.display_message("Alina", self.generate_hint())
    
    def setup_ui(self):
        self.root.title("Alina - Memory Reconstruction")
        self.root.geometry("855x550")
        self.root.configure(bg=BG_COLOR)
        
        main_border = tk.Frame(self.root, bg="#000000", bd=1, relief="sunken")
        main_border.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        main_frame = tk.Frame(main_border, bg=BG_COLOR)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        container = tk.Frame(main_frame, bg=BG_COLOR)
        container.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)
        
        self.conversation = scrolledtext.ScrolledText(
            container,
            wrap=tk.WORD,
            width=20,
            height=25,
            font=FONT,
            bg=TEXT_BG,
            fg=TEXT_FG,
            insertbackground=TEXT_FG,
            selectbackground=SELECT_COLOR,
            selectforeground=TEXT_FG,
            relief="sunken",
            borderwidth=1
        )
        self.conversation.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.conversation.tag_config("unlock", foreground="#ffff00")
        self.conversation.tag_config("hint", foreground="#00ff00")
        self.conversation.config(state=tk.DISABLED)
        
        image_container = tk.Frame(
            container,
            bg="#252525",
            bd=1,
            relief="sunken"
        )
        image_container.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 0))
        
        image_frame = tk.Frame(
            image_container,
            bg=BG_COLOR,
            width=220,
            height=220,
            padx=1,
            pady=20
        )
        image_frame.pack(fill=tk.BOTH, expand=True)
        image_frame.pack_propagate(False)
        
        self.gif_manager = AlinaGIFManager(image_frame)
        
        input_frame = tk.Frame(main_frame, bg=BG_COLOR)
        input_frame.pack(pady=5, fill=tk.X)
        
        self.user_input = tk.Entry(
            input_frame,
            width=70,
            font=FONT,
            bg=TEXT_BG,
            fg=TEXT_FG,
            insertbackground=TEXT_FG,
            selectbackground=SELECT_COLOR,
            selectforeground=TEXT_FG,
            relief="sunken",
            borderwidth=1
        )
        self.user_input.pack(side=tk.LEFT, padx=5)
        self.user_input.bind("<Return>", self.send_message)
        
        tk.Button(
            input_frame,
            text="Send",
            command=self.send_message,
            font=FONT,
            bg=BUTTON_COLOR,
            activebackground=BUTTON_ACTIVE,
            relief="raised",
            borderwidth=2
        ).pack(side=tk.LEFT)
        
        control_frame = tk.Frame(main_frame, bg=BG_COLOR)
        control_frame.pack(pady=5)
        
        tk.Button(
            control_frame,
            text="Memory Gallery",
            command=self.show_gallery,
            font=FONT,
            bg=BUTTON_COLOR,
            activebackground=BUTTON_ACTIVE,
            relief="raised",
            borderwidth=2
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            control_frame,
            text="View Story",
            command=lambda: LoreWindow(self.root),
            font=FONT,
            bg=BUTTON_COLOR,
            activebackground=BUTTON_ACTIVE,
            relief="raised",
            borderwidth=2
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            control_frame,
            text="Reset Progress",
            command=self.reset_progress,
            font=FONT,
            bg=BUTTON_COLOR,
            activebackground=BUTTON_ACTIVE,
            relief="raised",
            borderwidth=2
        ).pack(side=tk.LEFT)
    
    def generate_hint(self, user_input=None):
        undiscovered = [t for t in MEMORY_TRIGGERS if t not in memory["unlocked"]]
        
        if not undiscovered:
            return "(smiles weakly) I remember... everything now..."
        
        if user_input:
            input_lower = user_input.lower()
            matching_triggers = [
                t for t in undiscovered 
                if any(kw in input_lower for kw in MEMORY_TRIGGERS[t].get("keywords", []))
            ]
            
            if matching_triggers:
                trigger = random.choice(matching_triggers)
                hint = MEMORY_TRIGGERS[trigger]["clue"]
                if hint not in memory["heard_hints"]:
                    memory["heard_hints"].append(hint)
                    self.save_progress()
                    self.refresh_gallery()
                return hint
        
        unhinted_triggers = [
            t for t in undiscovered 
            if MEMORY_TRIGGERS[t]["clue"] not in memory["heard_hints"]
        ]
        
        triggers_to_use = unhinted_triggers if unhinted_triggers else undiscovered
        
        trigger = random.choice(triggers_to_use)
        hint = MEMORY_TRIGGERS[trigger]["clue"]
        
        if hint not in memory["heard_hints"]:
            memory["heard_hints"].append(hint)
            self.save_progress()
            self.refresh_gallery()
        
        return hint
        
    def ask_ai(self, prompt):
        for trigger, data in MEMORY_TRIGGERS.items():
            if trigger in prompt.lower() and trigger not in memory["unlocked"]:
                memory["unlocked"].append(trigger)
                memory["progress"] += 1
                self.save_progress()
                self.refresh_gallery()
                
                if memory["progress"] in STORY_ARC:
                    LoreWindow(self.root)
                
                return f"(covers ears) {data['fragment']}", True
        
        if (random.random() < 0.3 - (memory['progress'] * 0.02)) and \
        memory['progress'] < len(MEMORY_TRIGGERS):
            return self.generate_hint(prompt), False
        
        full_prompt = f"""<<SYS>>
You are Alina, suffering from severe amnesia. Respond with:
- 3-7 word fragments
- Trailing ellipses
- Never discuss the memory system
- Never offer to help
Current memories: {memory['progress']}/{len(MEMORY_TRIGGERS)}
<</SYS>>

[User] {prompt}
[Alina]"""
        
        response = llm(
            prompt=full_prompt,
            max_tokens=25,
            stop=["\n", "[User]"],
            temperature=0.4
        )
        
        text = response['choices'][0]['text'].strip()
        
        if len(text.split()) > 7:
            text = " ".join(text.split()[:5]) + "..."
        if not text.endswith("..."):
            text += "..."
        if not text.startswith(("(", "(anxiety)")):
            text = f"(glances around) {text}"
            
        return text, False
    
    def send_message(self, event=None):
        user_text = self.user_input.get()
        if not user_text:
            return
        
        self.display_message("You", user_text)
        self.user_input.delete(0, tk.END)
        
        response, is_unlock = self.ask_ai(user_text)
        self.display_message("Alina", response, is_unlock)
    
    def display_message(self, sender, message, is_unlock=False):
        self.conversation.config(state=tk.NORMAL)
        self.conversation.insert(tk.END, f"{sender}: ", "unlock" if is_unlock else None)
        self.conversation.insert(tk.END, f"{message}\n\n")
        self.conversation.config(state=tk.DISABLED)
        self.conversation.see(tk.END)
        
        if sender == "Alina":
            self.gif_manager.update_from_text(message)
    
    def show_gallery(self):
        MemoryGallery(self.root)
    
    def refresh_gallery(self):
        for child in self.root.winfo_children():
            if isinstance(child, MemoryGallery):
                child.after(0, child.auto_refresh)
    
    def reset_progress(self):
        if messagebox.askyesno("Confirm Reset", "Erase all progress?"):
            memory["unlocked"] = []
            memory["progress"] = 0
            memory["heard_hints"] = []
            memory["heard_stories"] = []
            self.save_progress()
            self.display_message("System", "Memory reconstruction reset")
            self.display_message("Alina", "(looks confused) Where... where am I?")
            self.refresh_gallery()
    
    def load_progress(self):
        try:
            if os.path.exists("memories.json"):
                with open("memories.json", "r") as f:
                    data = json.load(f)
                    memory.update(data)
        except Exception as e:
            print(f"Load error: {e}")
    
    def save_progress(self):
        with open("memories.json", "w") as f:
            json.dump(memory, f)

if __name__ == "__main__":
    root = tk.Tk()
    app = AriaChatApp(root)
    root.mainloop()