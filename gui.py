import tkinter as tk
from tkinter import font as tkfont
from PIL import Image, ImageTk
from config import Config

# Color Palette
BG_COLOR = "#000000"     # Pure Black high contrast
SURFACE_COLOR = "#121212"
ACCENT_COLOR = "#00E5FF" # Electric Cyan
TEXT_COLOR = "#FFFFFF"
ERROR_COLOR = "#FF5252"

class SimpleGUI:
    def __init__(self, root, callbacks):
        self.root = root
        self.callbacks = callbacks
        
        self.setup_window()
        self.setup_fonts()
        self.create_widgets()

    def setup_window(self):
        self.root.title(Config.APP_TITLE)
        self.root.geometry(Config.WINDOW_SIZE)
        self.root.configure(bg=BG_COLOR)

    def setup_fonts(self):
        self.title_font = tkfont.Font(family="Segoe UI", size=24, weight="bold")
        self.btn_font = tkfont.Font(family="Segoe UI", size=14, weight="bold")
        self.status_font = tkfont.Font(family="Consolas", size=11)

    def create_widgets(self):
        # --- Header ---
        header_frame = tk.Frame(self.root, bg=BG_COLOR, pady=15)
        header_frame.pack(fill="x")
        
        lbl_title = tk.Label(header_frame, text=Config.APP_TITLE.upper(), font=self.title_font, 
                             bg=BG_COLOR, fg=ACCENT_COLOR)
        lbl_title.pack()

        # --- Video Feed Area ---
        self.video_frame = tk.Frame(self.root, bg=SURFACE_COLOR, padx=2, pady=2)
        self.video_frame.pack(expand=True, padx=20, pady=10)
        
        self.video_label = tk.Label(self.video_frame, text="Initializing Camera...", 
                                    bg="black", fg="gray", font=self.status_font)
        self.video_label.pack(fill="both", expand=True)
        self.video_frame.pack_propagate(False)
        self.video_frame.config(width=650, height=490)

        # --- Controls (Footer) ---
        control_frame = tk.Frame(self.root, bg=BG_COLOR, pady=25)
        control_frame.pack(fill="x", side="bottom")

        # Status Bar
        self.status_var = tk.StringVar(value="System Ready")
        self.lbl_status = tk.Label(control_frame, textvariable=self.status_var, 
                                   font=self.status_font, bg=BG_COLOR, fg=TEXT_COLOR)
        self.lbl_status.pack(side="top", pady=(0, 20))

        # Buttons
        btn_container = tk.Frame(control_frame, bg=BG_COLOR)
        btn_container.pack()

        buttons = [
            ("VOICE: OFF", "voice_toggle", SURFACE_COLOR),
            ("DESCRIBE", "describe", ACCENT_COLOR),
            ("READ TEXT", "read", ACCENT_COLOR),
            ("EXIT", "exit", ERROR_COLOR)
        ]

        self.btn_widgets = {}

        for text, cmd_key, color in buttons:
            # Determine text color based on button bg
            fg_color = TEXT_COLOR
            if color == ACCENT_COLOR:
                fg_color = "black"
            
            btn = tk.Button(btn_container, text=text, font=self.btn_font,
                            bg=color, fg=fg_color,
                            activebackground="white", activeforeground="black",
                            relief="flat", borderwidth=0, padx=25, pady=12,
                            cursor="hand2",
                            command=self.callbacks.get(cmd_key))
            btn.pack(side="left", padx=15)
            self.btn_widgets[cmd_key] = btn

    def update_video(self, cv_image):
        """Updates the video label with a new OpenCV image."""
        if cv_image is None: return

        img = Image.fromarray(cv_image)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk)

    def update_status(self, text, is_error=False):
        self.status_var.set(f"> {text}")
        self.lbl_status.config(fg=ERROR_COLOR if is_error else TEXT_COLOR)

    def set_voice_state(self, is_listening):
        btn = self.btn_widgets.get("voice_toggle")
        if btn:
            if is_listening:
                btn.config(text="VOICE: ON", bg=ACCENT_COLOR, fg="black")
            else:
                btn.config(text="VOICE: OFF", bg=SURFACE_COLOR, fg="white")
