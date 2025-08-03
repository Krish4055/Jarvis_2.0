import os, ctypes, datetime, webbrowser
import yt_dlp
import vlc
import speech_recognition as sr
import pyttsx3
import wikipedia

# --- VLC Setup ---
VLC_PATH = r"C:\Program Files\VideoLAN\VLC"
if os.path.exists(VLC_PATH):
    os.add_dll_directory(VLC_PATH)
    ctypes.CDLL(os.path.join(VLC_PATH, "libvlc.dll"))
else:
    print("ERROR: VLC not found. Install it.")
    exit()

player = None
current_song_title = ""

# --- TTS ---
engine = pyttsx3.init()
engine.setProperty('rate', 180)
def speak(text): 
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

# --- Speech Recognition ---
def listen(prompt="", timeout=5, phrase_time_limit=6):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        if prompt: speak(prompt)
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            return r.recognize_google(audio).lower()
        except: return ""

# --- YouTube Search ---
def search_youtube(query):
    try:
        ydl_opts = {'quiet': True, 'format': 'bestaudio/best', 'noplaylist': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{query}", download=False)
            if 'entries' in info and info['entries']:
                video = info['entries'][0]
                return video['url'], video.get('title', 'Unknown Title')
    except: return None, None
    return None, None

def play_song(song_name):
    global player, current_song_title
    if player: player.stop()
    speak(f"Searching for {song_name}...")
    url, title = search_youtube(song_name)
    if not url: 
        speak("I couldn't find that song.")
        return
    instance = vlc.Instance()
    player = instance.media_player_new()
    media = instance.media_new(url)
    player.set_media(media)
    player.play()
    current_song_title = title
    speak(f"Now playing {current_song_title}.")

# --- Music Controls ---
def pause_song(): 
    if player: player.pause(); speak("Paused.")
def resume_song(): 
    if player: player.play(); speak("Resumed.")
def stop_song(): 
    global current_song_title
    if player: player.stop()
    current_song_title = ""
    speak("Stopped music.")

# --- Other Features ---
def tell_time(): 
    speak("The time is " + datetime.datetime.now().strftime("%I:%M %p"))
def tell_date(): 
    speak("Today's date is " + datetime.datetime.now().strftime("%B %d, %Y"))
def search_wikipedia(query):
    try:
        result = wikipedia.summary(query, sentences=2)
        speak(result)
    except:
        speak("I couldn't find anything on Wikipedia.")
def open_website(name):
    sites = {
        "youtube": "https://youtube.com",
        "google": "https://google.com",
        "wikipedia": "https://wikipedia.org"
    }
    if name in sites:
        webbrowser.open(sites[name])
        speak(f"Opening {name}.")
    else:
        speak("I don't know that website.")

# --- MAIN ---
WAKE_WORD = "jarvis"
speak("Jarvis is online. Say 'Jarvis' to give a command.")

while True:
    command = listen(timeout=6, phrase_time_limit=6)
    if not command or WAKE_WORD not in command: continue
    command = command.replace(WAKE_WORD, "").strip()

    if "play" in command:
        song = command.replace("play", "").strip()
        if not song: song = listen("Which song?", timeout=8, phrase_time_limit=8)
        if song: play_song(song)
    elif "pause" in command: pause_song()
    elif "resume" in command: resume_song()
    elif "stop" in command: stop_song()
    elif "time" in command: tell_time()
    elif "date" in command: tell_date()
    elif "wikipedia" in command:
        topic = command.replace("wikipedia", "").strip()
        if not topic: topic = listen("What should I search on Wikipedia?")
        if topic: search_wikipedia(topic)
    elif "open" in command:
        site = command.replace("open", "").strip()
        open_website(site)
    elif "exit" in command or "quit" in command:
        speak("Goodbye!")
        stop_song()
        break
    else:
        speak("I didn't understand that.")
