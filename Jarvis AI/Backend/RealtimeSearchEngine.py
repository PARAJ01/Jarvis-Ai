from googlesearch import search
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

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which has real-time up-to-date information from the internet.
*** Provide Answers In a Professional Way, make sure to add full stops, commas, question marks, and use proper grammar.***
*** Just answer the question from the provided data in a professional way. ***"""


try:
    with open(r"Data\ChatLog.json",'r') as f:
        messages = load(f)
except:
    with open(r"Data\ChatLog.json",'w') as f:
        dump([],f)

def GoogleSearch(query):
    results = list(search(query, advanced=True,  num_results=5))
    Answer = f"The search results for '{query} are :\n[start]\n"

    for i in results:
        Answer+= f"Title: {i.title}\nDescription: {i.description}\n\n"
    
    Answer+="[end]"
    return Answer

def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer

SystemChatBot=[
    {'role':"system","content":System},
    {'role':"user","content":"Hi"},
    {'role':"assistant","content":"Hello, how can I help you?"}
]

#function to get frealtime date and time info
def Information():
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

def RealtimeSearchEngine(prompt):
    global SystemChatBot, messages

    #load chatlog from json file
    with open(r"Data\ChatLog.json","r") as f:
        messages=load(f)
    messages.append({"role":"user","content":GoogleSearch(prompt)})

    # add google search result to the chat bot
    SystemChatBot.append({'role':"system","content":GoogleSearch(prompt)})

    #generate a res using groq client
    completion = client.chat.completions.create(
            model='llama3-70b-8192',
            messages=SystemChatBot + [{"role":"system","content":Information()}]+messages, # include system information , real-time info,a
            max_tokens=2048, # limit max tokens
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
    
    # clean response
    Answer = Answer.strip().replace('</s>',"")
    messages.append({"role":"assistant","content":Answer})

    #save update chatlog to jaspn file
    with open(r"Data\ChatLog.json","w") as f:
        dump(messages,f,indent=4)
        
    # return formated response
    SystemChatBot.pop()
    return AnswerModifier(Answer=Answer)
            
if __name__ == "__main__":
    while True:
        user_input = input("Enter your query : ")
        print(RealtimeSearchEngine(user_input))