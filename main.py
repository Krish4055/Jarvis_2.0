import os, ctypes, vlc, urllib.parse, urllib.request, re, speech_recognition as sr, pyttsx3, threading, time
import yt_dlp # Make sure yt_dlp is imported

# --- CONFIGURATION ---
# VLC Setup
VLC_PATH = r"C:\Program Files\VideoLAN\VLC"
if os.path.exists(VLC_PATH):
    os.add_dll_directory(VLC_PATH)
    try:
        ctypes.CDLL(os.path.join(VLC_PATH, "libvlc.dll"))
    except OSError as e:
        print(f"ERROR: Could not load libvlc.dll from {VLC_PATH}. Please ensure VLC is installed correctly and this path is accurate. Error: {e}")
        exit()
else:
    print(f"ERROR: VLC path not found at {VLC_PATH}. Please verify the path or install VLC.")
    exit()

# Text-to-Speech
engine = pyttsx3.init()
engine.setProperty("rate", 170)

# Global Player (VLC instance)
player = None

# --- CONSOLE AESTHETICS ---
def print_jarvis_logo():
    print("\n" + "="*40)
    print("        J.A.R.V.I.S. (2.0) Assistant")
    print("                 Online")
    print("="*40 + "\n")

def print_listening_indicator():
    print("   ____")
    print("  / __ \\")
    print(" | |  | |_ _ __  _ __ ")
    print(" | |  | | '_ \\| '_ \\")
    print(" | |__| | |_) | |_) |")
    print("  \\____/| .__/| .__/")
    print("        |_|   |_|   ")
    print("🎤 Listening...")

def print_thinking_indicator():
    print("⚙️ Processing your request...")

def print_speaking_indicator():
    print("🗣️ Speaking...")

# --- YOUTUBE SONG SEARCH (FIXED YT-DLP SEARCH INVOCATION) ---
def search_youtube_video_url(query):
    """Searches YouTube using yt-dlp and returns the direct video URL (e.g., youtube.com)."""
    try:
        print(f"DEBUG: Searching YouTube for '{query}' using yt-dlp...")
        ydl_opts = {
            'quiet': True, # Keep quiet mode enabled now that we have the search fix
            'noplaylist': True,
            'extract_flat': True, # Faster for just getting video URL/metadata
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Explicitly add 'ytsearch1:' to the query to force a Youtube for the first result
            search_query_string = f"ytsearch1:{query}"
            info = ydl.extract_info(search_query_string, download=False)

            if 'entries' in info and info['entries']:
                video_url = info['entries'][0].get('url') # This should be the actual YouTube video URL
                title = info['entries'][0].get('title', 'Unknown Title')
                print(f"DEBUG: yt-dlp found video URL: {video_url} | Title: {title}")
                return video_url
            else:
                print(f"DEBUG: yt-dlp found no video entries for query: '{query}'.")
                return None
    except Exception as e:
        print(f"ERROR: Youtube with yt-dlp failed for '{query}': {e}")
        return None

def get_youtube_stream_url(video_url):
    """Extracts the direct audio stream URL from a YouTube video URL using yt-dlp."""
    try:
        print(f"DEBUG: Getting stream URL for {video_url} using yt-dlp...")
        ydl_opts = {
            'format': 'bestaudio/best', # Get the best audio format
            'quiet': True,              # Suppress stdout messages
            'noplaylist': True,         # Don't download entire playlists
            'cachedir': False,          # Disable caching for fresh info
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            stream_url = info.get('url')
            title = info.get('title', 'Unknown Title')
            print(f"DEBUG: Extracted stream URL: {stream_url} | Title: {title}")
            return stream_url, title
    except Exception as e:
        print(f"ERROR: Could not fetch stream URL or title for '{video_url}': {e}")
        return None, None

# --- PLAY SONG ---
def play_youtube_song(song_name):
    global player
    speak(f"Searching for {song_name}")

    # First, search for the YouTube video URL
    video_url = search_youtube_video_url(song_name)
    if not video_url:
        speak("Sorry, I couldn't find that song on YouTube.")
        return

    # Then, get the direct stream URL from that video URL
    stream_url, title = get_youtube_stream_url(video_url)
    if not stream_url:
        speak("Sorry, I couldn't fetch the audio stream for that song.")
        return

    try:
        if player: # Stop previous player instance if it exists
            player.stop()
            player = None # Reset player for new media
        
        instance = vlc.Instance()
        player = instance.media_player_new()
        media = instance.media_new(stream_url) # Use the direct stream URL
        player.set_media(media)
        player.play()
        speak(f"Now playing {title if title else song_name}. Enjoy your music.")
    except Exception as e:
        speak(f"Sorry, I encountered an error trying to play {song_name}.")
        print(f"VLC Playback Error: {e}")

def pause_song():
    global player
    if player and player.get_state() == vlc.State.Playing:
        player.pause()
        speak("Paused music.")
    else:
        speak("No music is currently playing to pause.")

def resume_song():
    global player
    if player and player.get_state() == vlc.State.Paused:
        player.play()
        speak("Resumed music.")
    else:
        speak("No music is currently paused to resume.")

def stop_song():
    global player
    if player and (player.get_state() == vlc.State.Playing or player.get_state() == vlc.State.Paused):
        player.stop()
        speak("Stopped music.")
    else:
        speak("No music is currently playing.")

# --- SPEAK ---
def speak(text):
    print_speaking_indicator()
    engine.say(text)
    engine.runAndWait()
    # play_sound('confirm.wav') # Example sound cue

# --- LISTEN ---
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print_listening_indicator()
        r.adjust_for_ambient_noise(source)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            print_thinking_indicator()
            command = r.recognize_google(audio)
            print(f"You said: {command}")
            return command.lower()
        except sr.WaitTimeoutError:
            print("No speech detected within the timeout period.")
            return ""
        except sr.UnknownValueError:
            print("Sorry, I didn't catch that.")
            return ""
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            speak("I'm having trouble connecting to the speech recognition service. Please check your internet connection.")
            return ""

# --- PROCESS COMMANDS ---
def process_command(command):
    # Added 'jarvis' as a wake word, so remove it from the command before processing
    command = command.replace("jarvis", "").strip()

    if "play" in command:
        song = command.replace("play", "").strip()
        if not song:
            speak("Please tell me what song you'd like to play.")
            song = listen().replace("jarvis", "").strip() # Listen again for song name
            if not song:
                speak("No song specified. Returning to listening mode.")
                return
        threading.Thread(target=play_youtube_song, args=(song,)).start()
    elif "pause" in command:
        pause_song()
    elif "resume" in command:
        resume_song()
    elif "stop" in command:
        stop_song()
    elif "exit" in command or "quit" in command:
        speak("Goodbye!")
        # Ensure VLC player is stopped on exit
        if player:
            player.stop()
        exit()
    else:
        speak("I can play, pause, resume, or stop music.")

# --- MAIN EXECUTION (CONTINUOUS LOOP RESTORED) ---
if __name__ == "__main__":
    print_jarvis_logo()
    speak("Hello! I am your Jarvis assistant. How can I help you?")
    
    while True: # This loop keeps Jarvis listening continuously
        cmd = listen()
        if cmd.strip(): # Only process if something was actually heard
            process_command(cmd)

        # Small delay to prevent CPU overuse if no speech is detected quickly
        time.sleep(0.5)