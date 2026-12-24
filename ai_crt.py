import tkinter as tk
from tkinter import *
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


def handle_api_entry(original_command, command_bits):
    webbrowser.open_new("https://ai.hackclub.com/keys")
    action = command_bits[1].lower() if len(command_bits) >= 2 else ""

    if action == "set":
        print_to_screen = "API Key Set!"
        stateVars.termText.config(state="normal")
        stateVars.termText.insert("end", print_to_screen)
        stateVars.termText.config(state="disabled")

        if len(command_bits) < 3 or not command_bits[2].strip():
            quiz_defs.print_term("Usage: api set <API_KEY>\n")
            return

        new_api_key = command_bits[2].strip()
        if config_manager.update_config(stateVars.config, api_key=new_api_key):
            quiz_defs.print_term("API Key Updated Successfully!\n")
            stateVars.api_key = stateVars.config.get("api_key", "")
        else:
            quiz_defs.print_term("Failed to set API Key\n")
            stateVars.api_key = ""

    elif action == "clear":
        stateVars.termText.config(state="normal")
        stateVars.termText.insert("end", original_command)
        stateVars.termText.config(state="disabled")

        if config_manager.update_config(stateVars.config, api_key=""):
            quiz_defs.print_term("API Key Cleared Successfully!\n")
            stateVars.api_key = ""
        else:
            quiz_defs.print_term("Failed to clear API Key\n")
            stateVars.api_key = ""

def handle_model_entry(original_command, command_bits):
    webbrowser.open_new("https://ai.hackclub.com/models")
    action = command_bits[1].lower() if len(command_bits) >= 2 else ""

    if action == "set":
        print_to_screen = "AI Model Set!"
        stateVars.termText.config(state="normal")
        stateVars.termText.insert("end", print_to_screen)
        stateVars.termText.config(state="disabled")

        if len(command_bits) < 3 or not command_bits[2].strip():
            quiz_defs.print_term("Usage: model set <AI_MODEL_NAME>\n")
            return

        new_ai_model = command_bits[2].strip()
        if config_manager.update_config(stateVars.config, ai_model=new_ai_model):
            quiz_defs.print_term("AI Model Updated Successfully!\n")
            stateVars.ai_model = stateVars.config.get("ai_model", "gpt-5.5")
        else:
            quiz_defs.print_term("Failed to set AI Model\n")
            stateVars.ai_model = "gpt-5.5"

    elif action == "clear":
        stateVars.termText.config(state="normal")
        stateVars.termText.insert("end", original_command)
        stateVars.termText.config(state="disabled")

        if config_manager.update_config(stateVars.config, ai_model=""):
            quiz_defs.print_term("AI Model Cleared Successfully!\n")
            stateVars.ai_model = ""
        else:
            quiz_defs.print_term("Failed to clear AI Model\n")
            stateVars.ai_model = "gpt-5.5"

def handle_provider_entry(original_command, command_bits):
    webbrowser.open_new("https://ai.hackclub.com/models")
    action = command_bits[1].lower() if len(command_bits) >= 2 else ""

    if action == "set":
        print_to_screen = "AI Provider Set!"
        stateVars.termText.config(state="normal")
        stateVars.termText.insert("end", print_to_screen)
        stateVars.termText.config(state="disabled")

        if len(command_bits) < 3 or not command_bits[2].strip():
            quiz_defs.print_term("Usage: provider set <AI_PROVIDER_NAME>\n")
            return

        new_ai_provider = command_bits[2].strip()
        if config_manager.update_config(stateVars.config, ai_provider=new_ai_provider):
            quiz_defs.print_term("AI Provider Updated Successfully!\n")
            stateVars.ai_provider = stateVars.config.get("ai_provider", "openai")
        else:
            quiz_defs.print_term("Failed to set AI Provider\n")
            stateVars.ai_provider = "openai"

    elif action == "clear":
        stateVars.termText.config(state="normal")
        stateVars.termText.insert("end", original_command)
        stateVars.termText.config(state="disabled")

        if config_manager.update_config(stateVars.config, ai_provider=""):
            quiz_defs.print_term("AI Provider Cleared Successfully!\n")
            stateVars.ai_provider = ""
        else:
            quiz_defs.print_term("Failed to clear AI Provider\n")
            stateVars.ai_provider = "openai"

def checkai(_api_key, _provider, _model):
    stateVars.ai_ready = False

    if _api_key is None:
        _api_key = stateVars.config.get("api_key", "")

    if _provider is None:
        _provider = stateVars.config.get("ai_provider", "openai")

    if _model is None:
        _model = stateVars.config.get("ai_model", "gpt-5.5")

    if not _api_key.startswith("sk-hc-v1-"):
        quiz_defs.print_term("API Key Credentials Invalid!\nThey must start with 'sk-hc-v1-' as those issued by Hackclub AI (ai.hackclub.com)!")
        stateVars.ai_ready = False
        return

    try:
        client = OpenAI(base_url="https://ai.hackclub.com/proxy/v1", api_key=_api_key)
        response = client.chat.completions.create(
            model=f"{_provider}/{_model}",
            messages=[{"role": "system", "content": "ping"}],
            max_completion_tokens=5
        )
        quiz_defs.print_term("AI Connection Established Successfully!\n")
        stateVars.ai_ready = True
    except AuthenticationError:
        stateVars.ai_ready = False
        quiz_defs.print_term("AI Authentication & Connection Failed. Your credentials are invalid, please try again, making sure that your details are correct. Run 'config show' to see if they are!\n")
    except Exception as e:
        stateVars.ai_ready = False
        quiz_defs.print_term(f"Could not connect to the AI. Error Message: {getattr(e, "body", None)}\n")

def startai():
    if stateVars.ai_ready == False or stateVars.ai_window_active == True:
        quiz_defs.print_term("The AI credentials have not been validated! Run 'checkai' first!\nClose this program and try again!\n")
        return

    stateVars.ai_window_active = True
    quiz_defs.hide_terminal_for_quiz()

    stateVars.crt_canvas.itemconfigure("scanlines", state="normal")
    stateVars.crt_canvas.itemconfigure(stateVars.moving_scanline, state=("normal" if stateVars.beam_enabled else "hidden"))

    stateVars.ai_test_widget = tk.Label(stateVars.root,
        text="TEST!",
        font=stateVars.dateFont,
        bg=stateVars.background_colour,
        fg=stateVars.foreground_colour,
        justify="center"
    )
    stateVars.ai_test_widget.place(relx=0.5, rely=0.1, anchor="center")

    stateVars.titleLabel.place_forget()
    stateVars.root.bind("<Escape>", dismiss_ai_window, add="+")


def dismiss_ai_window(event=None):
    if not stateVars.ai_window_active:
        return

    stateVars.ai_window_active = False
    stateVars.root.unbind("<Escape>")

    for widget_name in ("ai_test_widget",):
        widget = getattr(stateVars, widget_name, None)
        if widget is not None:
            widget.destroy()
            setattr(stateVars, widget_name, None)

    stateVars.titleLabel.place(x=(stateVars.rootWidth // 2), y=20, anchor="n")
    quiz_defs.show_terminal_from_quiz()
    quiz_defs.restore_escape_fullscreen()
    return "break"



# This file cannot be ran, it is a Python (.py) file with all of the variables that assists main.py working in CRT-MultiApp.
# This is not a module on PyPI (Python Package Index) eitherm it is only a module that contains the variables necessary for the main function of CRT-MultiApp's main.py file to work.
# If you have stumbled across this file somehow and it is not in the same directory as main.py for CRT-MultiApp, then go to:
# https://github.com/sadgituser/CRT-MultiApp
# and download the executable from the releases page
