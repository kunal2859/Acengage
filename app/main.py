import sys
import os
import asyncio
import uuid

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from audio import AudioModule
from agent import ExitInterviewAgent
from storage import StorageModule

async def run_interview():
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY not found in environment or .env file.")
        return

    interview_id = str(uuid.uuid4())[:8]
    audio = AudioModule()
    agent = ExitInterviewAgent()
    storage = StorageModule()

    print(f"Starting Exit Interview (ID: {interview_id})")
    print("------------------------------------------")
    
    initial_greeting = "Hello. Thank you for taking the time to speak with us today. We value your feedback as you move on to your next chapter."
    await audio.speak(initial_greeting)
    
    transcript = []
    current_question = agent.get_next_question()
    
    while current_question and "Interview Finished" not in current_question:
        print(f"AI: {current_question}")
        await audio.speak(current_question)
        
        audio_data = audio.listen_until_silence(silence_duration=5.0)
        
        employee_response = audio.transcribe(audio_data)
        print(f"Employee: {employee_response}")
        
        transcript.append({"role": "AI", "content": current_question})
        transcript.append({"role": "Employee", "content": employee_response})
        
        current_question = agent.get_next_question(last_response=employee_response)

    print("------------------------------------------")
    print("Processing summary and structured data...")
    
    summary = agent.generate_summary()
    structured_data = agent.get_structured_data()
    
    storage.save_interview(interview_id, transcript, structured_data)
    storage.save_summary(interview_id, summary)
    
    thank_you = "Thank you for your feedback. We wish you the best in your future endeavors. Goodbye."
    print(f"AI: {thank_you}")
    await audio.speak(thank_you)
    
    print(f"\nInterview Complete. Files saved to 'interviews/' directory.")
    print(f"Summary:\n{summary}")

if __name__ == "__main__":
    asyncio.run(run_interview())
