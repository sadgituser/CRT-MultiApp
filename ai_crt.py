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
            stateVars.ai_model = stateVars.config.get("ai_model", "gpt-4o")
        else:
            quiz_defs.print_term("Failed to set AI Model\n")
            stateVars.ai_model = "gpt-4o"

    elif action == "clear":
        stateVars.termText.config(state="normal")
        stateVars.termText.insert("end", original_command)
        stateVars.termText.config(state="disabled")

        if config_manager.update_config(stateVars.config, ai_model="gpt-4o"):
            quiz_defs.print_term("AI Model Cleared Successfully!\n")
            stateVars.ai_model = ""
        else:
            quiz_defs.print_term("Failed to clear AI Model\n")
            stateVars.ai_model = "gpt-4o"

