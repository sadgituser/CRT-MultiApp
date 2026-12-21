import tkinter as tk
from tkinter import font, messagebox, filedialog
import webbrowser
import random
import time
import os
from PIL import Image, ImageTk, ImageSequence
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import stateVars
import config_manager
import quiz_defs


def load_lofi_music(songVar):
    try:
        pygame.mixer.music.unload()
        pygame.mixer.music.load(quiz_defs.resource_path(songVar))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)
    except Exception as e:
        messagebox.showerror("Music Fail", f"Failed to load music: {str(e)}")

def stop_lofi_music():
    try:
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
    except Exception as e:
        messagebox.showerror("Music Fail", f"Failed to load background music: {str(e)}")

def toggle_pause():
    quiz_defs.toggle_gif_pause("lofi_wave")
    if stateVars.lofi_ispaused:
        stateVars.is_paused = False
        pygame.mixer.music.unpause()
        stateVars.lofi_pause.configure(text="PAUSE MUSIC")
    else:
        stateVars.lofi_ispaused = True
        pygame.mixer.music.pause()
        stateVars.lofi_pause.configure(text="UNPAUSE MUSIC")


def next_track():
    pass




def lofi_window():
    if stateVars.lofi_active:
        return

    stateVars.lofi_active = True
    quiz_defs.hide_terminal_for_quiz()

    stateVars.crt_canvas.itemconfigure("scanlines", state="normal")
    stateVars.crt_canvas.itemconfigure(stateVars.moving_scanline, state=("normal" if stateVars.beam_enabled else "hidden"))

    currentSong = stateVars.lofi_song1
    load_lofi_music(currentSong)

    stateVars.lofi_label = tk.Label(stateVars.root,
        text="Lo-Fi Music...",
        font=stateVars.titleFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        justify="center",
        wraplength=(stateVars.rootWidth - 50)
    )
    stateVars.lofi_label.place(relx=0.5, rely=0.17, anchor="center")

    stateVars.lofi_wave = tk.Label(stateVars.root, bg=stateVars.background_colour, borderwidth=0)
    stateVars.lofi_wave.place(relx=0.5, rely=0.5, anchor="center")
    quiz_defs.start_gif("lofi_wave", stateVars.lofi_wave, "lofi_wave.gif", base_size=(300, 300))


    stateVars.lofi_quit = tk.Button(stateVars.root,
        text="QUIT LOFI",
        font=stateVars.descFont,
        bg=stateVars.background_colour,
        fg="#FF0000",
        relief="solid",
        command=dismiss_lofi_window
    )
    stateVars.lofi_quit.place(relx=0.25, rely=0.85, anchor="center")

    stateVars.lofi_next = tk.Button(stateVars.root,
        text="NEXT TRACK",
        font=stateVars.descFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        relief="solid",
        command=next_track,
    )
    stateVars.lofi_next.place(relx=0.5, rely=0.85, anchor="center")

    stateVars.lofi_pause = tk.Button(stateVars.root,
        text="PAUSE LOFI",
        font=stateVars.descFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        relief="solid",
        command=toggle_pause,
    )
    stateVars.lofi_pause.place(relx=0.75, rely=0.85, anchor="center")


    stateVars.root.bind("<q>", dismiss_lofi_window, add="+")
    stateVars.root.bind("<space>", toggle_pause, add="+")


def dismiss_lofi_window(event=None):
    if not stateVars.lofi_active:
        return

    stateVars.lofi_active = False
    stateVars.root.unbind("<q>")
    stateVars.root.unbind("<space>")

    quiz_defs.stop_gif("lofi_wave")

    for widget_name in ("lofi_label", "lofi_wave", "lofi_quit", "lofi_pause"):
        widget = getattr(stateVars, widget_name, None)
        if widget is not None:
            widget.destroy()
            setattr(stateVars, widget_name, None)

    stop_lofi_music()
    quiz_defs.bg_music_load()
    stateVars.titleLabel.place(x=(stateVars.rootWidth // 2), y=20, anchor="n")
    quiz_defs.show_terminal_from_quiz()
    return "break"

