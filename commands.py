import os, subprocess, webbrowser, psutil
from speech import speak

def shutdown():
    speak("Shutting down.")
    os.system("shutdown /s /t 1")

def open_app(app_name):
    paths = {
        "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        "notepad": "notepad.exe",
        "vscode": "C:\\Users\\YourUser\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"
    }
    if app_name in paths:
        speak(f"Opening {app_name}")
        subprocess.Popen([paths[app_name]])
    else:
        speak("I don't know that application.")

def search_google(query):
    speak(f"Searching Google for {query}")
    webbrowser.open(f"https://www.google.com/search?q={query}")

def system_status():
    battery = psutil.sensors_battery()
    return f"Battery at {battery.percent}%. Plugged in: {battery.power_plugged}."
