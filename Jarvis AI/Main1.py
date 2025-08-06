from Frontend.GUI import ( 
GraphicalUserInterface, 
SetAssistantStatus, 
ShowTextToScreen, 
TempDirectoryPath, 
SetMicrophoneStatus, 
AnswerModifier, 
QueryModifier, 
GetMicrophoneStatus, 
GetAssistantStatus) 
from Backend.Model import FirstLayerDMM 
from Backend.RealtimeSearchEngine import RealtimeSearchEngine 
from Backend.Automation import Automation 
from Backend.SpeechToText import SpeechRecognition 
from Backend.Chatbot import ChatBot 
from Backend.TextToSpeeach import TextToSpeech 
from dotenv import dotenv_values 
from asyncio import run 
from time import sleep 
import subprocess 
import threading 
import json 
import os 


# ... (imports)

# Assume Username and Assistantname are loaded from .env at the top
env_vars = dotenv_values(".env")
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
DefaultMessage = f'''{Username}: Hello {Assistantname}, How are you?
{Assistantname}: Welcome {Username}. I am doing well. How may i help you?'''

subprocesses = []
Functions = ["open", "close", "play", "system", "content", "google search", "Youtube"]

# --- NEW/MODIFIED UTILITY FUNCTION FOR CHAT LOG ---
def ReadChatLogJson():
    chat_log_path = os.path.join('Data', 'ChatLog.json')
    try:
        with open(chat_log_path, 'r', encoding='utf-8') as file:
            content = file.read().strip()
            if not content: # Handle empty file case
                return []
            return json.loads(content)
    except FileNotFoundError:
        return [] # Return empty list if file doesn't exist
    except json.JSONDecodeError:
        print("Warning: ChatLog.json is corrupted or empty. Starting fresh.")
        return []

def AppendChatLog(role, content):
    chat_log_path = os.path.join('Data', 'ChatLog.json')
    os.makedirs(os.path.dirname(chat_log_path), exist_ok=True) # Ensure Data directory exists

    data = ReadChatLogJson() # Read existing data
    data.append({"role": role, "content": content})

    with open(chat_log_path, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4) # Write back with new entry

# --- MODIFIED FUNCTIONS ---

def ShowDefaultChatIfNoChats():
    File_path = os.path.join('Data', 'ChatLog.json')
    os.makedirs(os.path.dirname(File_path), exist_ok=True) # Ensure Data directory exists

    try:
        with open(File_path, "r", encoding='utf-8') as file:
            content = file.read().strip()
            if len(content) < 5: # Check for effectively empty JSON (e.g. "[]")
                # Initialize ChatLog.json with an empty array if nearly empty
                with open(File_path, 'w', encoding='utf-8') as chat_file:
                    json.dump([], chat_file)

                # Initialize Responses.data with DefaultMessage
                os.makedirs(os.path.dirname(TempDirectoryPath('Database.data')), exist_ok=True)
                with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as file:
                    file.write("") # Clear database.data initially
                with open(TempDirectoryPath('Responses.data'), 'w', encoding='utf-8') as file:
                    file.write(DefaultMessage)
    except FileNotFoundError:
        # If ChatLog.json doesn't exist at all, create it and initialize
        with open(File_path, 'w', encoding='utf-8') as chat_file:
            json.dump([], chat_file)
        os.makedirs(os.path.dirname(TempDirectoryPath('Database.data')), exist_ok=True)
        with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as file:
            file.write("")
        with open(TempDirectoryPath('Responses.data'), 'w', encoding='utf-8') as file:
            file.write(DefaultMessage)
    except json.JSONDecodeError:
        print("Warning: ChatLog.json is corrupted. Reinitializing.")
        with open(File_path, 'w', encoding='utf-8') as chat_file:
            json.dump([], chat_file)


def ChatLogIntegration():
    json_data = ReadChatLogJson()
    formatted_chatlog = ""
    for entry in json_data:
        if entry["role"] == "user":
            formatted_chatlog += f"{Username}: {entry['content']}\n"
        elif entry["role"] == "assistant":
            formatted_chatlog += f"{Assistantname}: {entry['content']}\n"

    # Write to Database.data after applying AnswerModifier
    with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as file:
        file.write(AnswerModifier(formatted_chatlog))


def ShowChatsOnGUI():
    # This function now ensures that Responses.data gets the content
    # and the GUI's timer will pick it up via ShowTextToScreen.
    # No direct ShowTextToScreen call needed here if Frontend.GUI.py's loadMessages
    # is robust, as it polls Responses.data.
    try:
        with open(TempDirectoryPath('Database.data'), "r", encoding='utf-8') as file:
            Data = file.read()
            if len(Data) > 0:
                with open(TempDirectoryPath('Responses.data'), "w", encoding="utf-8") as res_file:
                    res_file.write(Data)
            else:
                # If Database.data is empty, ensure Responses.data also shows default or clear
                with open(TempDirectoryPath('Responses.data'), "w", encoding="utf-8") as res_file:
                    res_file.write(DefaultMessage) # Or "" to clear
    except FileNotFoundError:
        print(f"Error: {TempDirectoryPath('Database.data')} not found during chat display.")
        # Ensure Responses.data exists with default message
        with open(TempDirectoryPath('Responses.data'), "w", encoding="utf-8") as res_file:
            res_file.write(DefaultMessage)


def InitialExecution():
    SetMicrophoneStatus("False")
    # ShowTextToScreen("") # No need, InitialScreen handles its own initial status
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatsOnGUI() # This prepares Responses.data for GUI to read

# Initial call
InitialExecution()


def MainExecution():
    ImageExecution = False
    TaskExecution = False
    ImageGenerationQuery = ""

    SetAssistantStatus("Listening...")
    Query = SpeechRecognition()
    AppendChatLog("user", Query) # Save user query to chat log
    ShowTextToScreen(f"{Username}: {Query}") # Correct f-string and attribute to user

    SetAssistantStatus("Thinking...")
    Decision = FirstLayerDMM(Query)
    print(f"Decision: {Decision}") # Correct f-string for printing decision

    G = any([i for i in Decision if i.startswith("general")])
    R = any([i for i in Decision if i.startswith("realtime") or i.startswith("google search") or i.startswith("Youtube")])

    Mearged_query = " and ".join(
        [" ".join(i.split()[1:]) for i in Decision if i.startswith("general") or i.startswith("realtime") or i.startswith("google search") or i.startswith("Youtube")]
    )

    for queries in Decision:
        if "generate" in queries:
            ImageGenerationQuery = str(queries)
            ImageExecution = True

    for queries in Decision:
        if not TaskExecution: # Simplified check
            if any(queries.startswith(func) for func in Functions):
                run(Automation(list(Decision)))
                TaskExecution = True

    if ImageExecution == True:
        image_gen_data_path = TempDirectoryPath("ImageGeneratoion.data") # Using helper function
        os.makedirs(os.path.dirname(image_gen_data_path), exist_ok=True)
        with open(image_gen_data_path, "w") as file:
            file.write(f"{ImageGenerationQuery}, True") # Correct f-string
        try:
            p1 = subprocess.Popen(['python', r'Backend\ImageGeneration.py'], # Use correct relative path if needed
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  stdin=subprocess.PIPE, shell=False)
            subprocesses.append(p1)
        except Exception as e:
            print(f"Error starting ImageGeneration.py: {e}")

    if G and R or R: # If both general and realtime, or just realtime
        SetAssistantStatus("Searching...")
        Answer = RealtimeSearchEngine(QueryModifier(Mearged_query))
        AppendChatLog("assistant", Answer) # Save assistant's answer to chat log
        ShowTextToScreen(f"{Assistantname}: {Answer}") # Attribute to assistant
        SetAssistantStatus("Answering...")
        TextToSpeech(Answer)
        return True

    else:
        for Queries in Decision:
            if "general" in Queries:
                SetAssistantStatus("Thinking...")
                QueryFinal = Queries.replace("general ", "")
                Answer = ChatBot(QueryModifier(QueryFinal))
                AppendChatLog("assistant", Answer) # Save assistant's answer
                ShowTextToScreen(f"{Assistantname}: {Answer}") # Attribute to assistant
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                return True

            elif "realtime" in Queries or "google search" in Queries or "Youtube" in Queries:
                SetAssistantStatus("Searching...")
                if "google search" in Queries:
                    QueryFinal = Queries.replace("google search ", "")
                elif "Youtube" in Queries:
                    QueryFinal = Queries.replace("Youtube ", "")
                else: # Fallback for just "realtime"
                    QueryFinal = Queries.replace("realtime ", "")

                Answer = RealtimeSearchEngine(QueryModifier(QueryFinal))
                AppendChatLog("assistant", Answer) # Save assistant's answer
                ShowTextToScreen(f"{Assistantname}: {Answer}") # Attribute to assistant
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                return True

            elif "exit" in Queries:
                QueryFinal = "Okay, Bye!" # Or a more appropriate exit message
                Answer = ChatBot(QueryModifier(QueryFinal)) # Get chatbot's response
                AppendChatLog("assistant", Answer) # Save assistant's answer
                ShowTextToScreen(f"{Assistantname}: {Answer}") # Attribute to assistant
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                # No need for redundant SetAssistantStatus here
                os._exit(1) # Exit the program

def FirstThread(): 
    while True: 
        CurrentStatus =GetMicrophoneStatus() 
        if CurrentStatus == "True": 
            MainExecution() 
        else: 
            AIStatus = GetAssistantStatus() 
        if "Available..." in AIStatus: 
            sleep(0.1) 
        else: 
            SetAssistantStatus("Available... ") 


def SecondThread():
    GraphicalUserInterface()

if __name__=='__main__':
    thread2 = threading.Thread(target=FirstThread,daemon=True)
    thread2.start()
    SecondThread()    