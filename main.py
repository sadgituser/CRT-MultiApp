import tkinter as tk
from tkinter import *
import sys
import os
from tkinter import font, messagebox, filedialog
import webbrowser
import random
import time
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
from PIL import Image, ImageTk, ImageSequence
import stateVars
import quiz_defs
import config_manager
from openai import OpenAI, AuthenticationError

stateVars.CONFIG_FILE = config_manager.CONFIG_FILE 
stateVars.config = config_manager.load_config()

saved_preset = stateVars.config.get("colour_preset", "green")
if saved_preset in stateVars.colour_presets:
    stateVars.current_colour_index = stateVars.colour_preset_names.index(saved_preset)
    stateVars.foreground_colour = stateVars.colour_presets[saved_preset][0]
else:
    stateVars.current_colour_index = 0
    stateVars.foreground_colour = stateVars.colour_presets["green"][0]

stateVars.typeSpeed =stateVars.config.get("type_speed", 25)


quiz_defs.load_saved_history()

app_icon = quiz_defs.resource_path("app-icon.ico")

# Music (initialise)
pygame.mixer.init()

stateVars.rootWidth = stateVars.config.get("rootWidth", stateVars.rootWidth)
stateVars.rootHeight = stateVars.config.get("rootHeight", stateVars.rootHeight)
stateVars.windowed_width = stateVars.rootWidth
stateVars.windowed_height = stateVars.rootHeight

# Initialise main window
stateVars.root=tk.Tk()
stateVars.root.title("CRT-MultiApp")
stateVars.root.geometry(f"{stateVars.rootWidth}x{stateVars.rootHeight}+50+50")
stateVars.root.resizable(True, True)
stateVars.root.configure(bg=stateVars.background_colour)
try:
    stateVars.root.iconbitmap(app_icon)
except:
    pass
stateVars.root.attributes("-fullscreen", True)


# CRT Effect
stateVars.crt_canvas = tk.Canvas(stateVars.root, width=stateVars.rootWidth, height=stateVars.rootHeight, bg=stateVars.background_colour, highlightthickness=0)
stateVars.crt_canvas.place(x=0, y=0, relwidth=1, relheight=1)

for y in range(0, stateVars.rootHeight, 3):
    stateVars.crt_canvas.create_line(0, y, stateVars.rootWidth, y, fill="#001100", stipple="gray50", tags="scanlines")

moving_scanline = stateVars.crt_canvas.create_line(0, 0, stateVars.rootWidth, 0, fill="#00FF44", width=10, stipple="gray25")
scanline_y = 0
stateVars.moving_scanline = moving_scanline



# Fonts
titleFont = font.Font(family=stateVars.mainFontFamily, size=28, underline=True, weight="bold")
descFont = font.Font(family=stateVars.mainFontFamily, size=14)
buttonFont = font.Font(family=stateVars.mainFontFamily, size=17, underline=True)
playerFont = font.Font(family=stateVars.mainFontFamily, size=48, weight="bold", underline=True)
questionFont = font.Font(family=stateVars.mainFontFamily, size=24, weight="bold")
timerFont = font.Font(family=stateVars.mainFontFamily, size=18, weight="bold")
statusFont = font.Font(family=stateVars.mainFontFamily, size=17)
winnerFont = font.Font(family=stateVars.mainFontFamily, size=48, underline=True, weight="bold")
locked_font = font.Font(family=stateVars.mainFontFamily, size=12)
clockFont = font.Font(family=stateVars.mainFontFamily, size=96, weight="bold")
dateFont = font.Font(family=stateVars.mainFontFamily, size=22)
hintFont = font.Font(family=stateVars.mainFontFamily, size=14)
nameFont = font.Font(family=stateVars.mainFontFamily, size=64, weight="bold")
biggerButtonFont = font.Font(family=stateVars.mainFontFamily, size=20, weight="bold")

stateVars.titleFont = titleFont
stateVars.playerFont = playerFont
stateVars.statusFont = statusFont
stateVars.questionFont = questionFont
stateVars.timerFont = timerFont
stateVars.winnerFont = winnerFont
stateVars.descFont = descFont
stateVars.locked_font = locked_font
stateVars.clockFont = clockFont
stateVars.dateFont = dateFont
stateVars.hintFont = hintFont
stateVars.nameFont = nameFont
stateVars.biggerButtonFont = biggerButtonFont


# Widgets
titleLabel = tk.Label(stateVars.root,
    text="CRT-MultiApp",
    font=titleFont,
    bg=stateVars.background_colour,
    fg=stateVars.foreground_colour,
    wraplength=(stateVars.rootWidth-25),
    justify="center"
)
titleLabel.place(x=(stateVars.rootWidth // 2), y=20, anchor="n")
stateVars.titleLabel = titleLabel


clockLabel = tk.Label(stateVars.root,
    font=descFont,
    bg=stateVars.background_colour,
    fg=stateVars.foreground_colour
)
clockLabel.place(x=(stateVars.rootWidth - 15), y=20, anchor="ne")
stateVars.clockLabel = clockLabel


termText = tk.Text(stateVars.root, 
    bg="#000500", 
    fg=stateVars.foreground_colour, 
    insertbackground=stateVars.foreground_colour, 
    font=descFont, 
    relief="flat"
)
termText.place(x=15, y=80, width=(stateVars.rootWidth - 30), height=(stateVars.rootHeight - 150))
termText.insert("end", f"CRT OS v{stateVars.versionNum}\nType 'help' for commands. \n\n> ")
termText.config(state="disabled")
stateVars.termText = termText


promptLabel = tk.Label(stateVars.root, 
    text=">",
    font=descFont,
    bg=stateVars.background_colour,
    fg=stateVars.foreground_colour
)
promptLabel.place(x=15, y=(stateVars.rootHeight - 55))
stateVars.promptLabel = promptLabel

termEntry = tk.Entry(stateVars.root,
    bg=stateVars.background_colour,
    fg=stateVars.foreground_colour,
    insertbackground=stateVars.foreground_colour,
    font=descFont,
    relief="flat",
    highlightthickness=1,
    highlightbackground=stateVars.foreground_colour
)
termEntry.place(x=35, y=(stateVars.rootHeight - 55), width=(stateVars.rootWidth - 50), height=30)
termEntry.focus()
stateVars.termEntry = termEntry

termEntry.bind("<Up>", quiz_defs.history_up)
termEntry.bind("<Down>", quiz_defs.history_down)

quizPlayerLabel = tk.Label(stateVars.root, 
    font=playerFont, 
    bg=stateVars.background_colour, 
    fg=stateVars.foreground_colour, 
    justify="center"
)
stateVars.quizPlayerLabel = quizPlayerLabel

quizQuestionLabel = tk.Label(stateVars.root, 
    font=questionFont, 
    bg=stateVars.background_colour, 
    fg=stateVars.foreground_colour, 
    wraplength=(stateVars.rootWidth - 50), 
    justify="center"
)
stateVars.quizQuestionLabel = quizQuestionLabel

quizTimerLabel = tk.Label(stateVars.root, 
    font=timerFont, 
    bg=stateVars.background_colour, 
    fg=stateVars.foreground_colour, 
    justify="center"
)
stateVars.quizTimerLabel = quizTimerLabel

quizStatusLabel = tk.Label(stateVars.root, 
    font=statusFont, 
    bg=stateVars.background_colour, 
    fg=stateVars.foreground_colour, 
    justify="center"
)
stateVars.quizStatusLabel = quizStatusLabel


quizPauseButton = tk.Button(stateVars.root,
    text="PAUSE",
    font=descFont,
    bg=stateVars.background_colour,
    fg=stateVars.foreground_colour,
    relief="solid",
    command=quiz_defs.toggle_pause
)
stateVars.quizPauseButton = quizPauseButton

quizQuitButton = tk.Button(stateVars.root,
    text="QUIT QUIZ",
    font=descFont,
    bg=stateVars.background_colour,
    fg="#FF0000",
    relief="solid",
    command=quiz_defs.force_quit_quiz
)
stateVars.quizQuitButton = quizQuitButton

# Music Logic
quiz_defs.bg_music_load()

# Initialise main window
quiz_defs.apply_crt_flicker()
quiz_defs.animate_crt_beam()
quiz_defs.update_clock()
quiz_defs.redraw_scanlines(stateVars.rootWidth, stateVars.rootHeight)

termEntry.bind("<Return>", quiz_defs.execute_command)
stateVars.root.bind("<Escape>", lambda e: quiz_defs.set_fullscreen(False))
stateVars.root.bind("<Configure>", quiz_defs.on_resize)
stateVars.is_fullscreen = stateVars.config.get("fullscreen", True)
stateVars.root.attributes("-fullscreen", stateVars.is_fullscreen)
stateVars.font_scale = stateVars.config.get("font_scale", 1.0)
quiz_defs.apply_font_scale()
stateVars.flicker_enabled = stateVars.config.get("flicker_enabled", True)
stateVars.beam_enabled = stateVars.config.get("beam_enabled", True)
stateVars.secrets_enabled = stateVars.config.get("secrets", False)
stateVars.username = stateVars.config.get("username", "CRT_SYSADMIN")

quiz_defs.set_beam(stateVars.beam_enabled)
if stateVars.flicker_enabled:
    quiz_defs.apply_crt_flicker()
quiz_defs.update_clock()
quiz_defs.redraw_scanlines(stateVars.rootWidth, stateVars.rootHeight)
quiz_defs.randomScares()


if not stateVars.config.get("locked", False):
    quiz_defs.show_startup_clock_screen()

# Lock keybind
stateVars.root.bind(
    "<KeyPress-semicolon>",
    quiz_defs.lock_app,
    add="+"
)

# Restore the lock screen
if stateVars.config.get("locked", False):
    quiz_defs.lock_app()

stateVars.root.mainloop()
