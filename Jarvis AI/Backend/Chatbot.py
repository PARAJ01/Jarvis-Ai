from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values

# load env var fron the .env file
env_vars = dotenv_values(".env")

#retrive specific env var dor uname,assistant name, groAPIKey
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

#Initalize the groq client using teh provided API Key
client = Groq(api_key=GroqAPIKey)

# Inilize an empty list to store chat message
messages = []

# define system message that provide context to the ai chatbot about this role and behiviour
System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***"""

#A list of system instruction for chatbot
SystemChatBot = [
    {"role":"system","content":System}
]

#attemp to load the chat log form a json file
#try:
 #   with open(r"Data\ChatLog.json","r") as f:
  #      messages=load(f) #load existing msg form chatlog
#except FileNotFoundError:
 #   # if nor exist then create empty json file to store chat logs.
  #  with open(r"Data\ChatLog.json","w") as f:
  #      dump([],f)

import os

chatlog_path = r"Data\ChatLog.json"

# Ensure the chat log file exists and is valid JSON
if not os.path.exists(chatlog_path) or os.path.getsize(chatlog_path) == 0:
    # If file does not exist or is empty, initialize with an empty list
    with open(chatlog_path, "w") as f:
        dump([], f)

# Now safely load the JSON
with open(chatlog_path, "r") as f:
    messages = load(f)


#function to get frealtime date and time info
def RealtimeInformation():
    current_date_time = datetime.datetime.now()
    day = current_date_time.strftime("%A") # day of the week
    date = current_date_time.strftime("%d") # day of month
    month = current_date_time.strftime("%B") # full month name
    year = current_date_time.strftime("%Y") # year
    hour = current_date_time.strftime("%H") # hour in 24 hr formate
    minute = current_date_time.strftime("%M") # minute    
    second = current_date_time.strftime("%S") # second

    #formate the info in string
    data = f"Please use this real-time information if needed, \n"
    data += f"Day: {day}\nDate: {date}\nMonth: {month}\nYear: {year}\n"
    data += f"Time: {hour} hours :{minute} minutes :{second} seconds.\n"
    return data

#function to modify the chatbot response for better formatting
def AnswerModifier(Answer):
    lines = Answer.split('\n') # split response in lines
    non_empty_lines = [line for line in lines if line.strip()] # remove mepty lines
    modified_answer = '\n'.join(non_empty_lines)# join cleaned lines back together
    return modified_answer

#main chatbot function to handel user query
def ChatBot(Query):
    """ This function sends the user's query to the chatbot and returns th AI response. """

    try:
        # load the existing chat log from json file
        with open(r"Data\ChatLog.json","r") as f:
            messages=load(f)

        #append the user uery to the message list.
        messages.append({"role":"user","content":f"{Query}"})

        #make request to groq api for response
        completion = client.chat.completions.create(
            model='llama3-8b-8192',#llama3-70b-8192
            messages=SystemChatBot + [{"role":"system","content":RealtimeInformation()}]+messages, # include system information , real-time info,a
            max_tokens=1024, # limit max tokens
            temperature=0.7, # adjust response randomness
            top_p=1, # use neclues sampaling to control diversity
            stream=True, # enable streaming response
            stop=None # allow model to determine when to stop
        )
        Answer=""
        # process streamed response chunks
        for chunk in completion:
            if chunk.choices[0].delta.content: # check if the content is in the current chunk
                Answer += chunk.choices[0].delta.content # append content ot ans
            
        Answer = Answer.replace("</s>","")# clean any unwanted tokens from response

        # append the chatbot response tp message list
        messages.append({"role":"assistant","content":Answer})

        #save update chatlog to jaspn file
        with open(r"Data\ChatLog.json","w") as f:
            dump(messages,f,indent=4)
        
        # return formated response
        return AnswerModifier(Answer=Answer)
    
    except Exception as e:
        print(f"Error ---> {e}")
        with open(r"Data\ChatLog.json","w") as f:
            dump([],f,indent=4)
        return ChatBot(Query) # retry the query after reseting the log.
    
if __name__ == "__main__":
    while True:
        user_input = input("How can I Assist You : ")
        print(ChatBot(user_input))