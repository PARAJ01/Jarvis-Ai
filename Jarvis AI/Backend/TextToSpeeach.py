import pygame # audio playback handeling 
import random
import asyncio # for asynchronous operation
import edge_tts # for text to speech func
import os
from dotenv import dotenv_values

env_vars = dotenv_values('.env')
AssistantVoice = env_vars.get("AssistantVoice") # get voice from env vars

# async function text to audio file
async def TextToAudioFile(text) -> None:
    file_path = r"Data\speech.mp3"

    if os.path.exists(file_path):
        os.remove(file_path) # if exists the remove to avoid overwriting errors

    # to generate speech
    communicate = edge_tts.Communicate(text, AssistantVoice,pitch='+5Hz',rate='+13%')
    await communicate.save(r'Data\speech.mp3')# save generated speech to mp3 file

# func to manage tts functions
def TTS(Text, func=lambda r=None:True):
    while True:
        try:
            #convert texxt to aud file async
            asyncio.run(TextToAudioFile(Text))

            #Inilize pygame mixer for audio playback
            pygame.mixer.init()

            # load speechfile to py game mixer
            pygame.mixer.music.load(r"Data\speech.mp3")
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                if func()==False:
                    break
                pygame.time.Clock().tick(10) # limit loop to 0 click per sec

            return True # if aud played successful
        
        except Exception as e:
            print(f"Error in TTS:{e}")
        
        finally:
            try:
                func(False)
                pygame.mixer.music.stop()# stop playback
                pygame.mixer.quit()# uit mixer
            except Exception as e:
                print(f"Error in finally block: {e}")
    
# manage tts with additional response for long text
def TextToSpeech(Text, func=lambda r=None: True):
    Data = str(Text).split(".")

    responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir.",
        "Sir, you'll find more text on the chat screen for you to see.",
        "The rest of the answer is now on the chat screen, sir.",
        "Sir, please look at the chat screen, the rest of the answer is there.",
        "You'll find the complete answer on the chat screen, sir.",
        "The next part of the text is on the chat screen, sir.",
        "Sir, please check the chat screen for more information.",
        "There's more text on the chat screen for you, sir.",
        "Sir, take a look at the chat screen for additional text.",
        "You'll find more to read on the chat screen, sir.",
        "Sir, check the chat screen for the rest of the text.",
        "The chat screen has the rest of the text, sir.",
        "There's more to see on the chat screen, sir, please look.",
        "Sir, the chat screen holds the continuation of the text.",
        "You'll find the complete answer on the chat screen, kindly check it out sir.",
        "Please review the chat screen for the rest of the text, sir.",
        "Sir, look at the chat screen for the complete answer."
    ]

    if len(Data) >4 and len(Text) >= 250:
        TTS(" ".join(Text.split(".")[0:2])+". "+random.choice(responses),func)

    else:
        TTS(Text,func)

if __name__ == "__main__":
    while True:
        TextToSpeech(input("Enter the text: "))