import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import pyttsx3
import speech_recognition as sr
import pyautogui
import time
import datetime
import wikipedia
import webbrowser
import pyjokes
import psutil
import requests
import threading
import pywhatkit
import cv2
import numpy as np
import geocoder
import json
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# Initialize speech engine
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  # Female voice

apps = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
}

FRIENDS_FILE = "friends_memory.json"

def speak(text):
    engine.say(text)
    engine.runAndWait()

def wishMe():
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12:
        speak("Good Morning!")
    elif 12 <= hour < 18:
        speak("Good Afternoon!")
    else:
        speak("Good Evening!")
    speak("I am your assistant. How can I help you today?")

def takeCommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1
        audio = r.listen(source)
    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        print(f"User said: {query}")
    except Exception:
        speak("Sorry, I didn't catch that. Please say again.")
        return "None"
    return query.lower()

def get_weather(city="Chittoor"):
    api_key = "66c16fa61744c93de945c7b48f006d3f"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    response = requests.get(url).json()
    if response.get("cod") == 200:
        temp = response["main"]["temp"]
        desc = response["weather"][0]["description"]
        speak(f"The weather in {city} is {desc} with temperature {temp} degrees Celsius.")
    else:
        speak("City not found.")

def get_news():
    api_key = "8347dd0c10de4b5c9fd6efa8efdae991"
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={api_key}"
    response = requests.get(url).json()
    articles = response.get("articles", [])[:5]
    if articles:
        speak("Here are the top 5 news headlines:")
        for i, article in enumerate(articles, 1):
            speak(f"News {i}: {article['title']}")
    else:
        speak("Sorry, I could not fetch news at this time.")

def set_volume(level):
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    volume.SetMasterVolumeLevelScalar(level / 100.0, None)
    speak(f"Volume set to {level} percent")

def translate_to_hindi(text):
    try:
        url = f"https://api.mymemory.translated.net/get?q={text}&langpair=en|hi"
        response = requests.get(url).json()
        translated = response['responseData']['translatedText']
        print("Translated:", translated)
        speak(f"The translation in Hindi is: {translated}")
    except Exception as e:
        print("Translation failed:", e)
        speak("Sorry, I could not translate the text.")

def reminder_after_delay(seconds, task):
    time.sleep(seconds)
    speak(f"Reminder: {task}")

def send_whatsapp(number, message):
    try:
        speak("Opening WhatsApp Web to send your message...")
        pywhatkit.sendwhatmsg_instantly(phone_no=number, message=message, wait_time=10, tab_close=False)
        time.sleep(10)
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        screenshot_path = f"whatsapp_sent_{timestamp}.png"
        pyautogui.screenshot(screenshot_path)
        os.startfile(screenshot_path)
        with open("whatsapp_history.txt", "a") as log:
            log.write(f"[{timestamp}] To: {number} | Message: {message}\n")
        speak(f"Message sent successfully. Screenshot saved and log updated.")
    except Exception as e:
        print("Error:", e)
        speak("Sorry, the message could not be sent.")

def capture_and_sketch():
    cam = cv2.VideoCapture(0)
    ret, frame = cam.read()
    cam.release()
    if ret:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        inv = 255 - gray
        blur = cv2.GaussianBlur(inv, (21,21), 0)
        sketch = cv2.divide(gray, 255 - blur, scale=256)
        cv2.imwrite("sketch.png", sketch)
        speak("Sketch created and saved as sketch.png")
    else:
        speak("Failed to access the webcam.")

def detect_face():
    cam = cv2.VideoCapture(0)
    speak("Looking for your face, please look at the camera.")
    ret, frame = cam.read()
    cam.release()
    if ret:
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        if len(faces) > 0:
            speak(f"I see {len(faces)} face(s). Hello!")
        else:
            speak("No faces detected.")
    else:
        speak("Failed to access the webcam.")

def snapchat_capture():
    filters = ['normal', 'grayscale', 'sepia', 'negative', 'sketch']
    speak("Which filter would you like to apply? You can say: normal, grayscale, sepia, negative, or sketch.")
    filter_choice = takeCommand()
    if filter_choice not in filters:
        speak("Filter not recognized. Using normal filter.")
        filter_choice = 'normal'

    cam = cv2.VideoCapture(0)
    speak("Get ready! Taking your snap in 3 seconds.")
    time.sleep(3)
    ret, frame = cam.read()
    cam.release()

    if not ret:
        speak("Failed to capture from webcam.")
        return

    # Apply filter
    if filter_choice == 'grayscale':
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        filename = "snap_grayscale.png"
    elif filter_choice == 'sepia':
        kernel = np.array([[0.272, 0.534, 0.131],
                           [0.349, 0.686, 0.168],
                           [0.393, 0.769, 0.189]])
        frame = cv2.transform(frame, kernel)
        frame = np.clip(frame, 0, 255)
        filename = "snap_sepia.png"
    elif filter_choice == 'negative':
        frame = cv2.bitwise_not(frame)
        filename = "snap_negative.png"
    elif filter_choice == 'sketch':
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        inv = 255 - gray
        blur = cv2.GaussianBlur(inv, (21,21), 0)
        frame = cv2.divide(gray, 255 - blur, scale=256)
        filename = "snap_sketch.png"
    else:
        filename = "snap_normal.png"

    cv2.imwrite(filename, frame)
    speak(f"Snap taken with {filter_choice} filter and saved as {filename}")

def get_location():
    g = geocoder.ip('me')
    city = g.city or "unknown city"
    state = g.state or "unknown state"
    country = g.country or "unknown country"
    speak(f"Your approximate location is {city}, {state}, {country}")

def get_detailed_location():
    g = geocoder.ip('me')
    if g.ok and g.latlng:
        latlng = g.latlng
        city = g.city or "unknown city"
        state = g.state or "unknown state"
        country = g.country or "unknown country"
        speak(f"You are currently at latitude {latlng[0]} and longitude {latlng[1]}")
        speak(f"Approximate location: {city}, {state}, {country}")
    else:
        speak("Sorry, I couldn't find your location.")

def take_photo():
    cam = cv2.VideoCapture(0)
    speak("Taking your photo in 3 seconds. Please look at the camera.")
    time.sleep(3)
    ret, frame = cam.read()
    cam.release()
    if ret:
        filename = "photo.png"
        cv2.imwrite(filename, frame)
        speak(f"Photo taken and saved as {filename}")
    else:
        speak("Failed to capture photo from the webcam.")

# --- FRIEND MEMORY HANDLING ---

def load_friends():
    try:
        with open(FRIENDS_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_friends(friends):
    with open(FRIENDS_FILE, "w") as f:
        json.dump(friends, f, indent=4)

def add_friend():
    speak("What is your friend's name?")
    name = takeCommand()
    speak(f"What should I remember about {name}?")
    info = takeCommand()
    friends = load_friends()
    friends[name] = info
    save_friends(friends)
    speak(f"Okay, I will remember that about {name}.")

def recall_friend():
    speak("Whose information do you want me to recall?")
    name = takeCommand()
    friends = load_friends()
    info = friends.get(name)
    if info:
        speak(f"Here is what you told me about {name}: {info}")
    else:
        speak(f"I have no information about {name}.")

def forget_friend():
    speak("Whose information do you want me to delete?")
    name = takeCommand()
    friends = load_friends()
    if name in friends:
        del friends[name]
        save_friends(friends)
        speak(f"I have deleted the information about {name}.")
    else:
        speak(f"I don't have any information about {name}.")

# ================= MAIN LOOP =================

if __name__ == "__main__":
    wishMe()
    while True:
        query = takeCommand()

        if 'none' in query:
            continue

        if 'wikipedia' in query:
            speak("Searching Wikipedia...")
            query = query.replace("wikipedia", "")
            try:
                results = wikipedia.summary(query, sentences=2)
                speak("According to Wikipedia")
                print(results)
                speak(results)
            except Exception:
                speak("Sorry, I couldn't find any results.")

        elif 'tell me a joke' in query:
            joke = pyjokes.get_joke()
            print(joke)
            speak(joke)

        elif 'open' in query:
            app_name = query.replace('open', '').strip()
            if app_name in apps:
                os.system(f"start {apps[app_name]}")
                speak(f"Opening {app_name}")
            else:
                speak(f"Sorry, I don't know how to open {app_name}")

        elif 'play music' in query:
            webbrowser.open("https://music.youtube.com/")
            time.sleep(5)
            pyautogui.press('space')

        elif 'the time' in query:
            str_time = datetime.datetime.now().strftime("%H:%M:%S")
            speak(f"The current time is {str_time}")

        elif 'the date' in query:
            str_date = datetime.datetime.now().strftime("%A, %d %B %Y")
            speak(f"Today's date is {str_date}")

        elif 'search google for' in query:
            search = query.replace('search google for', '')
            webbrowser.open(f"https://www.google.com/search?q={search}")

        elif 'search youtube for' in query:
            search = query.replace('search youtube for', '')
            webbrowser.open(f"https://www.youtube.com/results?search_query={search}")

        elif 'send whatsapp to' in query:
            speak("Please tell me the full phone number with country code")
            number = takeCommand().replace(" ", "")
            speak("What is the message?")
            message = takeCommand()
            send_whatsapp(number, message)

        elif 'read whatsapp history' in query:
            try:
                with open("whatsapp_history.txt", "r") as log:
                    history = log.readlines()[-5:]
                    speak("Here are the last WhatsApp messages you sent.")
                    for line in history:
                        print(line.strip())
                        speak(line.strip())
            except FileNotFoundError:
                speak("You don't have any WhatsApp history saved yet.")

        elif 'take screenshot' in query:
            pyautogui.screenshot().save("screenshot.png")
            speak("Screenshot saved as screenshot.png")

        elif 'remember that' in query:
            speak("What should I remember?")
            memory = takeCommand()
            with open("memory.txt", "w") as f:
                f.write(memory)
            speak("Memory saved.")

        elif 'what do you remember' in query:
            try:
                with open("memory.txt", "r") as f:
                    memory = f.read()
                speak(f"You told me to remember: {memory}")
            except FileNotFoundError:
                speak("I don't remember anything.")

        elif 'battery' in query:
            percent = psutil.sensors_battery().percent
            speak(f"Battery is at {percent} percent")

        elif 'lock the system' in query:
            os.system("rundll32.exe user32.dll,LockWorkStation")
            speak("System locked")

        elif 'shutdown' in query:
            os.system("shutdown /s /t 1")

        elif 'restart' in query:
            os.system("shutdown /r /t 1")

        elif 'exit' in query or 'quit' in query:
            speak("Goodbye! Have a great day.")
            break

        elif 'weather' in query:
            speak("For which city?")
            city = takeCommand()
            get_weather(city)

        elif 'news' in query:
            speak("Fetching latest news headlines.")
            get_news()

        elif 'set volume to' in query:
            try:
                vol = int([int(s) for s in query.split() if s.isdigit()][0])
                set_volume(vol)
            except Exception:
                speak("Could not set volume.")

        elif 'translate to hindi' in query:
            speak("What should I translate?")
            phrase = takeCommand()
            translate_to_hindi(phrase)

        elif 'take a break' in query:
            speak("Taking a 5-minute break.")
            time.sleep(300)
            speak("I'm back. How can I help?")

        elif 'remind me to' in query:
            speak("In how many seconds?")
            delay = int(takeCommand())
            task = query.replace("remind me to", "").strip()
            threading.Thread(target=reminder_after_delay, args=(delay, task)).start()
            speak(f"I will remind you to {task} in {delay} seconds")

        elif 'draw sketch' in query or 'create sketch' in query:
            capture_and_sketch()

        elif 'snapchat capture' in query or 'snapchat image' in query or 'take snap' in query:
            snapchat_capture()

        elif 'detect face' in query:
            detect_face()

        elif 'where am i' in query or 'my location' in query:
            get_location()

        elif 'get gps location' in query or 'my gps' in query:
            get_detailed_location()

        elif 'take photo' in query:
            take_photo()

        # Friend memory commands
        elif 'remember friend' in query or 'add friend' in query:
            add_friend()

        elif 'recall friend' in query or 'what about friend' in query or 'friend info' in query:
            recall_friend()

        elif 'forget friend' in query or 'delete friend' in query:
            forget_friend()

        else:
            speak("Sorry, I didn't understand that. Please try again.")