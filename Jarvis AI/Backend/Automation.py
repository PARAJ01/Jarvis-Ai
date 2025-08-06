from AppOpener import close, open as appopen # to open and close app
from webbrowser import open as webopen # import browser func
from pywhatkit import search, playonyt # importfor google search and ytplaybck
from dotenv import dotenv_values 
from bs4 import BeautifulSoup
from rich import print # for stuled console
from groq import Groq
import webbrowser
import requests
import subprocess
import keyboard
import asyncio
import os

# load env var fron the .env file
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

classes = ["zCubwf", "hgKElc", "LTKOO sY7ric", "ZOLcW", "gsrt vk_bk FzvWSb YwPhnf", "pclqee", "tw-Data-text tw-text-small tw-ta",
            "IZ6rdc", "05uR6d LTKOO", "vlzY6d", "webanswers-webanswers_table_webanswers-table", "dDoNo ikb4Bb gsrt", "sXLa0e", 
            "LWkfKe", "VQF4g", "qv3Wpe", "kno-rdesc", "SPZz6b"] 

#for making web request
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.6422.77 Safari/537.36"

client = Groq(api_key=GroqAPIKey)

professional_responses = [ 
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can help you with.",
    "I'm at your service for any additional questions or support you may need-don't hesitate to ask.", 
] 

messages = []

SystemChatBot = [{"role":"system","content":f"Hello, I am {os.environ['Username']}, You're a content writer. You to erite content like letter"}]

def GoogleSearch(Topic):
    search(Topic)
    return True
def Content(Topic):

    def OpenNotepad(File):
        default_text_editor = "notepad.exe"
        subprocess.Popen([default_text_editor,File])# open file in notepad

    # nested func to generate content
    def ContentWriterAI(prompt):
        messages.append({"role":"user","content":f"{prompt}"})

        completion = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=SystemChatBot + messages,# include onstruction
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
        )

        Answer = ""

        # process streamed response chunks
        for chunk in completion:
            if chunk.choices[0].delta.content: # check if the content is in the current chunk
                Answer += chunk.choices[0].delta.content # append content ot ans
            
        Answer = Answer.replace("</s>","")# clean any unwanted tokens from response

        # append the chatbot response tp message list
        messages.append({"role":"assistant","content":Answer})
        return Answer
    
    Topic: str = Topic.replace("Content ","")# remove content from topic
    ContentByAI = ContentWriterAI(Topic)

    with open(rf"Data\{Topic.lower().replace(' ','')}.txt","w",encoding="utf-8") as file:
        file.write(ContentByAI)
        file.close()

    OpenNotepad(rf"Data\{Topic.lower().replace(' ','')}.txt")# open file in notepad
    return True

def YouTubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}"
    webbrowser.open(Url4Search)
    return True
def PlayYoutube(query):
    playonyt(query)
    return True

def OpenApp(app, sess=requests.session()):

    try:
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        def extract_links(html):
            if html is None:
                return []
            soup = BeautifulSoup(html, 'html-parser')
            links = soup.find_all('a',{'jsname':'UWckNb'}) # find revelent links
            return [links.get('href') for link in links] # return the links
        
        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-Agent":user_agent}
            response = sess.get(url, headers=headers)# peform get request

            if response.status_code == 200:
                return response.text
            else:
                print("Failed to retrive search results.")
            return None
        
        html = search_google(app) # peform google search

        if html:
            link = extract_links(html)[0] # extract firsdt link frokm result
            webopen(link)
        
        return True # success
    
def CloseApp(app):
    if "chrome" in app:
        pass
    else:
        try:
            close(app,match_closest=True, output=True, throw_error=True)# attemp to close the app
            return True
        except:
            return False
        
def System(command):

    def mute():
        keyboard.press_and_release("volume mute")

    def unmute():
        keyboard.press_and_release("volume mute")

    def volume_up():
        keyboard.press_and_release("volume up")

    def volume_down():
        keyboard.press_and_release("volume down")   

    if command == 'mute':
        mute()
    elif command =="unmute":
        unmute()
    elif command =="volume up":
        volume_up()
    elif command =="volume down":
        volume_down() 
    
    return True

async def TranslateAndExecute(commands: list[str]):
    funcs = []

    for command in commands:
        if command.startswith("open "):

            if "open it" in command:
                pass
            if "open file" in command:
                pass
            else:
                fun = asyncio.to_thread(OpenApp, command.removeprefix("open "))# shedule app setting
                funcs.append(fun)
        elif command.startswith("general "):# palceholder for general commands
            pass
        elif command.startswith("realtime "):
            pass
        elif command.startswith("close "):
              fun = asyncio.to_thread(CloseApp, command.removeprefix("close "))# shedule to close app
              funcs.append(fun)

        elif command.startswith("play "):
              fun = asyncio.to_thread(PlayYoutube, command.removeprefix("play "))# shedule to close app
              funcs.append(fun)  

        elif command.startswith("content "):
              fun = asyncio.to_thread(Content, command.removeprefix("close "))# shedule to close app
              funcs.append(fun)        

        elif command.startswith("google search "):
              fun = asyncio.to_thread(GoogleSearch, command.removeprefix("close "))# shedule to close app
              funcs.append(fun)

        elif command.startswith("youtube search"):
              fun = asyncio.to_thread(YouTubeSearch, command.removeprefix("close "))# shedule to close app
              funcs.append(fun)

        elif command.startswith("system "):
              fun = asyncio.to_thread(System, command.removeprefix("close "))# shedule to close app
              funcs.append(fun)      
        
        else:
            print(f"No function found. For {command}")

    results = await asyncio.gather(*funcs)# execute all task concurrentkly
    #results = await asyncio.gather(*funcs)# execute all task concurrentkly

    for result in results:
        if isinstance(result, str):
            yield result
        else:
            yield result

async def Automation(commands: list[str]):
    async for result in TranslateAndExecute(commands):
        pass
    return True