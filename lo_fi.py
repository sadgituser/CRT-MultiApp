import tkinter as tk
from tkinter import messagebox
import random
import re
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import stateVars
import quiz_defs


def natural_sort_key(filename):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r'(\d+)', filename)]


def update_lofi_header():
    if stateVars.lofi_label is not None and stateVars.lofi_label.winfo_exists():
        track_num = stateVars.lofi_track_index + 1
        total_tracks = len(stateVars.lofi_playlist)
        shuffle_tag = " [SHUFFLE]" if stateVars.lofi_shuffle else ""
        stateVars.lofi_label.config(text=f"Lo-Fi Music... [Track {track_num}/{total_tracks}]{shuffle_tag}")


def load_lofi_music(songVar):
    try:
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
        pygame.mixer.music.load(quiz_defs.resource_path(songVar))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(0)
        update_lofi_header()
    except Exception as e:
        messagebox.showerror("Music Fail", f"Failed to load music '{songVar}': {str(e)}")


def stop_lofi_music():
    try:
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
    except Exception as e:
        messagebox.showerror("Music Fail", f"Failed to stop music: {str(e)}")


def resume_if_paused():
    if stateVars.lofi_ispaused:
        stateVars.lofi_ispaused = False
        quiz_defs.resume_gif("lofi_wave")
        if stateVars.lofi_pause is not None:
            stateVars.lofi_pause.configure(text="PAUSE LOFI")


def toggle_pause(event=None):
    is_gif_paused = quiz_defs.toggle_gif_pause("lofi_wave")
    if is_gif_paused:
        stateVars.lofi_ispaused = True
        pygame.mixer.music.pause()
        if stateVars.lofi_pause is not None:
            stateVars.lofi_pause.configure(text="UNPAUSE LOFI")
    else:
        stateVars.lofi_ispaused = False
        pygame.mixer.music.unpause()
        if stateVars.lofi_pause is not None:
            stateVars.lofi_pause.configure(text="PAUSE LOFI")
    return "break"


def toggle_shuffle(event=None):
    stateVars.lofi_shuffle = not stateVars.lofi_shuffle
    if stateVars.lofi_shuffle_btn is not None:
        stateVars.lofi_shuffle_btn.configure(
            text="SHUFFLE: ON" if stateVars.lofi_shuffle else "SHUFFLE: OFF"
        )
    update_lofi_header()
    return "break"


def prev_track(event=None):
    if not stateVars.lofi_playlist:
        return "break"

    stateVars.lofi_track_index = (stateVars.lofi_track_index - 1) % len(stateVars.lofi_playlist)
    resume_if_paused()
    load_lofi_music(stateVars.lofi_playlist[stateVars.lofi_track_index])
    return "break"


def next_track(event=None):
    if not stateVars.lofi_playlist:
        return "break"

    total = len(stateVars.lofi_playlist)
    if stateVars.lofi_shuffle and total > 1:
        choices = [i for i in range(total) if i != stateVars.lofi_track_index]
        stateVars.lofi_track_index = random.choice(choices)
    else:
        stateVars.lofi_track_index = (stateVars.lofi_track_index + 1) % total

    resume_if_paused()
    load_lofi_music(stateVars.lofi_playlist[stateVars.lofi_track_index])
    return "break"


def check_lofi_song_end():
    """Polls pygame mixer and advances to the next track when the current song finishes."""
    if not stateVars.lofi_active:
        stateVars.lofi_check_after_id = None
        return

    if not stateVars.lofi_ispaused and not pygame.mixer.music.get_busy():
        next_track()

    stateVars.lofi_check_after_id = stateVars.root.after(500, check_lofi_song_end)


def lofi_window():
    if stateVars.lofi_active:
        return

    assets_dir = os.path.dirname(quiz_defs.resource_path("lofi_song1.mp3"))
    if os.path.isdir(assets_dir):
        found_songs = sorted(
            (f for f in os.listdir(assets_dir) if f.startswith("lofi_song") and f.endswith(".mp3")),
            key=natural_sort_key
        )
        if found_songs:
            stateVars.lofi_playlist = found_songs

    if stateVars.lofi_track_index >= len(stateVars.lofi_playlist):
        stateVars.lofi_track_index = 0


    stateVars.lofi_active = True
    stateVars.lofi_ispaused = False
    quiz_defs.hide_terminal_for_quiz()

    stateVars.crt_canvas.itemconfigure("scanlines", state="normal")
    stateVars.crt_canvas.itemconfigure(stateVars.moving_scanline, state=("normal" if stateVars.beam_enabled else "hidden"))

    stateVars.lofi_label = tk.Label(stateVars.root,
        text="Lo-Fi Music...",
        font=stateVars.titleFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        justify="center",
        wraplength=(stateVars.rootWidth - 50)
    )
    stateVars.lofi_label.place(relx=0.5, rely=0.09, anchor="center")

    currentSong = stateVars.lofi_playlist[stateVars.lofi_track_index]
    load_lofi_music(currentSong)

    if stateVars.lofi_check_after_id is not None:
        stateVars.root.after_cancel(stateVars.lofi_check_after_id)
    stateVars.lofi_check_after_id = stateVars.root.after(500, check_lofi_song_end)

    stateVars.lofi_wave = tk.Label(stateVars.root, bg=stateVars.background_colour, borderwidth=0)
    stateVars.lofi_wave.place(relx=0.5, rely=0.42, anchor="center")
    quiz_defs.start_gif("lofi_wave", stateVars.lofi_wave, "lofi_wave.gif", base_size=300)

    stateVars.lofi_quit = tk.Button(stateVars.root,
        text="QUIT",
        font=stateVars.biggerButtonFont,
        bg=stateVars.background_colour,
        fg="#FF0000",
        relief="solid",
        command=dismiss_lofi_window
    )
    stateVars.lofi_quit.place(relx=0.3, rely=0.87, anchor="center")

    stateVars.lofi_prev = tk.Button(stateVars.root,
        text="PREV",
        font=stateVars.biggerButtonFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        relief="solid",
        command=prev_track,
    )
    stateVars.lofi_prev.place(relx=0.25, rely=0.77, anchor="center")

    stateVars.lofi_pause = tk.Button(stateVars.root,
        text="PAUSE LOFI",
        font=stateVars.biggerButtonFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        relief="solid",
        command=toggle_pause,
    )
    stateVars.lofi_pause.place(relx=0.7, rely=0.87, anchor="center")

    stateVars.lofi_next = tk.Button(stateVars.root,
        text="NEXT",
        font=stateVars.biggerButtonFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        relief="solid",
        command=next_track,
    )
    stateVars.lofi_next.place(relx=0.75, rely=0.77, anchor="center")

    stateVars.lofi_shuffle_btn = tk.Button(stateVars.root,
        text="SHUFFLE: ON" if stateVars.lofi_shuffle else "SHUFFLE: OFF",
        font=stateVars.biggerButtonFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        relief="solid",
        command=toggle_shuffle,
    )
    stateVars.lofi_shuffle_btn.place(relx=0.5, rely=0.77, anchor="center")

    stateVars.titleLabel.place_forget()

    stateVars.root.bind("<q>", dismiss_lofi_window, add="+")
    stateVars.root.bind("<space>", toggle_pause, add="+")
    stateVars.root.bind("<Left>", prev_track, add="+")
    stateVars.root.bind("<Right>", next_track, add="+")
    stateVars.root.bind("<s>", toggle_shuffle, add="+")


def dismiss_lofi_window(event=None):
    if not stateVars.lofi_active:
        return

    stateVars.lofi_active = False
    stateVars.lofi_ispaused = False

    if stateVars.lofi_check_after_id is not None:
        stateVars.root.after_cancel(stateVars.lofi_check_after_id)
        stateVars.lofi_check_after_id = None

    stateVars.root.unbind("<q>")
    stateVars.root.unbind("<space>")
    stateVars.root.unbind("<Left>")
    stateVars.root.unbind("<Right>")
    stateVars.root.unbind("<s>")

    quiz_defs.stop_gif("lofi_wave")

    for widget_name in ("lofi_label", "lofi_wave", "lofi_quit", "lofi_prev", "lofi_pause", "lofi_next", "lofi_shuffle_btn"):
        widget = getattr(stateVars, widget_name, None)
        if widget is not None:
            widget.destroy()
            setattr(stateVars, widget_name, None)

    stateVars.titleLabel.place(x=(stateVars.rootWidth // 2), y=20, anchor="n")

    stop_lofi_music()
    quiz_defs.bg_music_load()
    stateVars.titleLabel.place(x=(stateVars.rootWidth // 2), y=20, anchor="n")
    quiz_defs.show_terminal_from_quiz()
    return "break"


# This file cannot be ran, it is a Python (.py) file with all of the variables that assists main.py working in CRT-MultiApp.
# This is not a module on PyPI (Python Package Index) eitherm it is only a module that contains the variables necessary for the main function of CRT-MultiApp's main.py file to work.
# If you have stumbled across this file somehow and it is not in the same directory as main.py for CRT-MultiApp, then go to:
# https://github.com/sadgituser/CRT-MultiApp
# and download the executable from the releases page
