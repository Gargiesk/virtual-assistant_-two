import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import os
import random
import pywhatkit
import wikipedia
import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import sys

class VirtualAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Virtual Assistant")
        self.root.geometry("600x500")
        
        # Knowledge Base
        self.knowledge_base = {
            "your name": "I'm Alex, your virtual assistant.",
            "who made you": "I was created by a Python developer.",
            "default greeting": "Hello! I can tell time, search web, play videos, and more!",
            "capabilities": "I can search web, play YouTube, tell jokes, open apps, and answer questions."
        }
        
        # Initialize voice engine
        try:
            self.engine = self.init_voice_engine()
        except Exception as e:
            messagebox.showerror("Error", f"Voice engine failed: {str(e)}")
            self.engine = None
            
        # GUI setup
        self.create_widgets()
        
        # Speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.listening = False

    def init_voice_engine(self):
        """Initialize text-to-speech engine based on OS"""
        try:
            if sys.platform == 'win32':
                engine = pyttsx3.init(driverName='sapi5')
            else:  # Linux/Mac
                engine = pyttsx3.init(driverName='espeak')
                
            voices = engine.getProperty('voices')
            engine.setProperty('voice', voices[1].id)  # Female voice
            engine.setProperty('rate', 150)
            return engine
        except:
            return None

    def create_widgets(self):
        """Create GUI components"""
        # Conversation display
        self.conversation_display = scrolledtext.ScrolledText(
            self.root, wrap=tk.WORD, width=60, height=20)
        self.conversation_display.pack(pady=10)
        self.display_message("Assistant: Say 'hello' to begin!")
        
        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        self.listen_btn = tk.Button(
            button_frame, text="Start Listening", command=self.toggle_listening)
        self.listen_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame, text="Exit", command=self.root.quit
        ).pack(side=tk.LEFT, padx=5)

    def toggle_listening(self):
        """Toggle listening state"""
        if not self.listening:
            self.listening = True
            self.listen_btn.config(text="Stop Listening")
            threading.Thread(target=self.listen_command).start()
        else:
            self.listening = False
            self.listen_btn.config(text="Start Listening")

    # ...existing code...

    def listen_command(self):
        """Listen for voice command"""
        # Use a new Microphone instance each time
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source)
            self.display_message("Assistant: Listening...")
            try:
                audio = self.recognizer.listen(source, timeout=5)
                command = self.recognizer.recognize_google(audio).lower()
                self.display_message(f"You: {command}")
                self.process_command(command)
            except sr.WaitTimeoutError:
                self.display_message("Assistant: I didn't hear anything")
            except Exception as e:
                self.display_message(f"Assistant: Error - {str(e)}")
            finally:
                if self.listening:
                    self.root.after(100, self.toggle_listening)

# ...existing code...

    def process_command(self, command):
        """Process user commands"""
        response = None
        
        # Check knowledge base first
        if command in self.knowledge_base:
            response = self.knowledge_base[command]
            
        # Time/Date commands
        elif 'time' in command:
            response = datetime.datetime.now().strftime("%I:%M %p")
        elif 'date' in command:
            response = datetime.datetime.now().strftime("%B %d, %Y")
            
        # Web commands
        elif 'search' in command:
            self.speak("What should I search for?")
            query = self.listen_for_input()
            webbrowser.open(f"https://google.com/search?q={query}")
            response = f"Searching for {query}"
            
        # System commands
        elif 'open' in command:
            if 'notepad' in command:
                os.system('notepad')
                response = "Opened Notepad"
                
        # Default responses
        elif any(greet in command for greet in ['hello', 'hi']):
            response = self.knowledge_base['default greeting']
            
        if response:
            self.speak(response)
        else:
            self.speak("I didn't understand that command")

    def speak(self, text):
        """Convert text to speech"""
        self.display_message(f"Assistant: {text}")
        if self.engine:
            self.engine.say(text)
            self.engine.runAndWait()

    def display_message(self, message):
        """Update conversation display"""
        self.conversation_display.config(state=tk.NORMAL)
        self.conversation_display.insert(tk.END, message + "\n")
        self.conversation_display.see(tk.END)
        self.conversation_display.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    assistant = VirtualAssistant(root)
    root.mainloop()