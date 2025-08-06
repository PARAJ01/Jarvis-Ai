from Frontend.GUI import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModifier,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus
)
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

# Load environment variables
env_vars = dotenv_values(".env")
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")

# Correctly format DefaultMessage with actual names
DefaultMessage = f'''{Username}: Hello {Assistantname}, How are you?
{Assistantname}: Welcome {Username}. I am doing well. How may i help you?'''

subprocesses = []
Functions = ["open", "close", "play", "system", "content", "google search", "Youtube"]

def ShowDefaultChatIfNoChats():
    """
    Checks if ChatLog.json is empty and initializes chat files with a default message.
    """
    chat_log_path = os.path.join('Data', 'ChatLog.json')
    try:
        with open(chat_log_path, "r", encoding='utf-8') as file:
            content = file.read()
            if len(content.strip()) < 5: # Check for effectively empty content
                # Ensure the directory exists
                os.makedirs(os.path.dirname(TempDirectoryPath('Database.data')), exist_ok=True)
                with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as db_file:
                    db_file.write("")
                with open(TempDirectoryPath('Responses.data'), 'w', encoding='utf-8') as res_file:
                    res_file.write(DefaultMessage)
                # Initialize ChatLog.json if it's empty
                with open(chat_log_path, 'w', encoding='utf-8') as chat_file:
                    json.dump([], chat_file) # Start with an empty JSON array
    except FileNotFoundError:
        # If ChatLog.json doesn't exist, create it and initialize
        os.makedirs(os.path.dirname(chat_log_path), exist_ok=True)
        with open(chat_log_path, 'w', encoding='utf-8') as chat_file:
            json.dump([], chat_file)
        os.makedirs(os.path.dirname(TempDirectoryPath('Database.data')), exist_ok=True)
        with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as db_file:
            db_file.write("")
        with open(TempDirectoryPath('Responses.data'), 'w', encoding='utf-8') as res_file:
            res_file.write(DefaultMessage)


def ReadChatLogJson():
    """
    Reads the chat log from ChatLog.json.
    """
    with open(os.path.join('Data', 'ChatLog.json'), 'r', encoding='utf-8') as file:
        chatlog_data = json.load(file)
    return chatlog_data

def AppendChatLog(role, content):
    """
    Appends a new entry to the ChatLog.json.
    """
    chat_log_path = os.path.join('Data', 'ChatLog.json')
    try:
        with open(chat_log_path, 'r+', encoding='utf-8') as file:
            file.seek(0)
            data = json.load(file)
            data.append({"role": role, "content": content})
            file.seek(0) # Rewind to beginning
            file.truncate() # Clear existing content
            json.dump(data, file, indent=4)
    except FileNotFoundError:
        # If file doesn't exist, create it with the new entry
        with open(chat_log_path, 'w', encoding='utf-8') as file:
            json.dump([{"role": role, "content": content}], file, indent=4)
    except json.JSONDecodeError:
        # Handle case where file is empty or corrupted
        with open(chat_log_path, 'w', encoding='utf-8') as file:
            json.dump([{"role": role, "content": content}], file, indent=4)


def ChatLogIntegration():
    """
    Reads chat log, formats it, and writes to Database.data.
    """
    json_data = ReadChatLogJson()
    formatted_chatlog = ""
    for entry in json_data:
        if entry["role"] == "user":
            formatted_chatlog += f"{Username}: {entry['content']}\n"
        elif entry["role"] == "assistant":
            formatted_chatlog += f"{Assistantname}: {entry['content']}\n"

    # Apply AnswerModifier if it's meant to process the entire chat history
    # Otherwise, you might apply it to individual responses before appending.
    processed_chatlog = AnswerModifier(formatted_chatlog.strip()) # strip to remove trailing newline

    with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as file:
        file.write(processed_chatlog)

def ShowChatsOnGUI():
    """
    Reads from Database.data and writes to Responses.data, then displays on GUI.
    """
    database_path = TempDirectoryPath('Database.data')
    responses_path = TempDirectoryPath('Responses.data')

    try:
        with open(database_path, "r", encoding='utf-8') as db_file:
            data = db_file.read()

        if len(str(data)) > 0:
            # Write the processed data to Responses.data
            with open(responses_path, "w", encoding="utf-8") as res_file:
                res_file.write(data)
            # Update the GUI with the content of Responses.data
            ShowTextToScreen(data)
        else:
            # If Database.data is empty, ensure GUI is cleared or shows default
            ShowTextToScreen(DefaultMessage) # Or "" to clear
    except FileNotFoundError:
        print(f"Error: {database_path} or {responses_path} not found during chat display.")
        ShowTextToScreen(DefaultMessage) # Show default if files are missing


def InitialExecution():
    """
    Performs initial setup for the assistant.
    """
    SetMicrophoneStatus("False")
    # ShowTextToScreen("") # No need to clear initially, as ShowDefaultChatIfNoChats will handle it
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatsOnGUI()

InitialExecution()

def MainExecution():
    """
    Main execution loop for the assistant's operations.
    """
    ImageExecution = False
    TaskExecution = False
    ImageGenerationQuery = ""

    SetAssistantStatus("Listening...")
    Query = SpeechRecognition()
    AppendChatLog("user", Query) # Log user query
    ShowTextToScreen(f"{Username}: {Query}") # Corrected f-string

    SetAssistantStatus("Thinking...")
    Decision = FirstLayerDMM(Query)
    print(f"Decision: {Decision}") # Corrected f-string

    G = any([i for i in Decision if i.startswith("general")])
    R = any([i in Decision for i in ["realtime", "google search", "Youtube"]]) # Included search functions

    Mearged_query = " and ".join(
        [" ".join(i.split()[1:]) for i in Decision if i.startswith("general") or i.startswith("realtime") or i.startswith("google search") or i.startswith("Youtube")]
    )

    for queries in Decision:
        if "generate" in queries:
            ImageGenerationQuery = str(queries)
            ImageExecution = True

    for queries in Decision:
        if TaskExecution == False:
            # Check if any of the functions are present in the decision
            if any(func in queries for func in Functions):
                run(Automation(list(Decision))) # Pass the full decision list to Automation
                TaskExecution = True

    if ImageExecution == True:
        image_gen_data_path = r"Frontend\Files\ImageGeneratoion.data"
        os.makedirs(os.path.dirname(image_gen_data_path), exist_ok=True) # Ensure directory exists
        with open(image_gen_data_path, "w") as file:
            file.write(f"{ImageGenerationQuery}, True") # Corrected f-string
        try:
            p1 = subprocess.Popen(['python', r'Backend\ImageGeneration.py'], # Corrected path
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  stdin=subprocess.PIPE, shell=False)
            subprocesses.append(p1)
        except Exception as e:
            print(f"Error starting ImageGeneration.py: {e}")

    if G and R or R: # If both general and realtime, or just realtime
        SetAssistantStatus("Searching...")
        Answer = RealtimeSearchEngine(QueryModifier(Mearged_query))
        AppendChatLog("assistant", Answer) # Log assistant's answer
        ShowTextToScreen(f"{Assistantname}: {Answer}")
        SetAssistantStatus("Answering...")
        TextToSpeech(Answer)
        return True

    else:
        for Queries in Decision:
            if "general" in Queries:
                SetAssistantStatus("Thinking...")
                QueryFinal = Queries.replace("general ", "")
                Answer = ChatBot(QueryModifier(QueryFinal))
                AppendChatLog("assistant", Answer) # Log assistant's answer
                ShowTextToScreen(f"{Assistantname}: {Answer}")
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                return True

            elif "realtime" in Queries or "google search" in Queries or "Youtube" in Queries:
                SetAssistantStatus("Searching...")
                # Handle specific search queries
                if "google search" in Queries:
                    QueryFinal = Queries.replace("google search ", "")
                elif "Youtube" in Queries:
                    QueryFinal = Queries.replace("Youtube ", "")
                else:
                    QueryFinal = Queries.replace("realtime ", "")

                Answer = RealtimeSearchEngine(QueryModifier(QueryFinal))
                AppendChatLog("assistant", Answer) # Log assistant's answer
                ShowTextToScreen(f"{Assistantname}: {Answer}")
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                return True

            elif "exit" in Queries:
                QueryFinal = "Okay, Bye!"
                Answer = ChatBot(QueryModifier(QueryFinal))
                AppendChatLog("assistant", Answer) # Log assistant's answer
                ShowTextToScreen(f"{Assistantname}: {Answer}")
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                # No need for redundant SetAssistantStatus here
                os._exit(1)

def FirstThread():
    """
    Manages the assistant's listening and status.
    """
    while True:
        CurrentStatus = GetMicrophoneStatus()
        if CurrentStatus == "True":
            MainExecution()
        else:
            AIStatus = GetAssistantStatus()
            if "Available..." not in AIStatus: # Only update if not already available
                SetAssistantStatus("Available... ")
            sleep(0.1) # Small delay to prevent busy-waiting

def SecondThread():
    """
    Runs the Graphical User Interface.
    """
    GraphicalUserInterface()

if __name__ == '__main__':
    # Ensure necessary directories exist before starting
    os.makedirs('Data', exist_ok=True)
    os.makedirs(os.path.dirname(TempDirectoryPath('')), exist_ok=True) # For temp files
    os.makedirs(r'Frontend\Files', exist_ok=True) # For image generation file

    thread1 = threading.Thread(target=FirstThread, daemon=True) # Changed to thread1 for clarity
    thread1.start()
    SecondThread()