import tkinter as tk
from tkinter import font, messagebox, filedialog
import webbrowser
import random
import time
import os
from PIL import Image, ImageTk
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import stateVars
import config_manager
import quiz_defs

# stateVars variables: lofi_active, lofi_wave, lofi_label, lofi_quit, lofi_pause, lofi_song1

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
        pygame.mixer.music.unload()
    except Exception as e:
        messagebox.showerror("Music Fail", f"Failed to load background music: {str(e)}")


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


    stateVars.root.bind("<q>", dismiss_lofi_window, add="+")    




def dismiss_lofi_window(event=None):
    if not stateVars.greet_active:
        return

    stateVars.greet_active = False
    stateVars.root.unbind("<q>")

    for widget_name in ("lofi_wave", "lofi_quit", "lofi_pause"):
        widget = getattr(stateVars, widget_name, None)
        if widget is not None:
            widget.destroy()
            setattr(stateVars, widget_name, None)


    stateVars.titleLabel.place(x=(stateVars.rootWidth // 2), y=20, anchor="n")
    quiz_defs.show_terminal_from_quiz()
    return "break"






