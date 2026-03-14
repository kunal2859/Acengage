from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_classic.memory import ConversationBufferMemory
import os
import json
from dotenv import load_dotenv

load_dotenv()

class ExitInterviewAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1)
        self.memory = ConversationBufferMemory(return_messages=True)
        self.questions = [
            "What is the primary reason for leaving the organization?",
            "How would you describe your overall experience with the company?",
            "What did you like most about working here?",
            "What could the company improve?",
            "How was your relationship with your manager and team?",
            "Would you recommend this company to others? Why or why not?"
        ]
        self.current_question_index = 0
        self.asked_follow_up = False
        self.system_prompt = SystemMessage(content="""
            You are a professional HR assistant conducting an exit interview. 
            Be empathetic, professional, and concise. 
            Your goal is to ask 6 structured questions sequentially.
            If an employee provides a vague or very brief answer, ask a single relevant follow-up question to gain deeper insight before moving to the next structured question.
            Do not ask multiple follow-ups. Focus on capturing high-quality feedback.
        """)

    def get_next_question(self, last_response=None):
        if last_response is None and self.current_question_index == 0:
            question = self.questions[self.current_question_index]
            self.current_question_index += 1
            return question

        if self.asked_follow_up or self.current_question_index >= len(self.questions):
            next_q = self.questions[self.current_question_index] if self.current_question_index < len(self.questions) else "Interview Finished"
            self.current_question_index += 1
            self.asked_follow_up = False    
            return next_q

        history = self.memory.load_memory_variables({})["history"]
        prompt = [
            self.system_prompt,
            *history,
            HumanMessage(content=f"Employee Response: {last_response}\n\nShould I ask a follow-up to gain more insight, or move to the next structured question: '{self.questions[self.current_question_index] if self.current_question_index < len(self.questions) else 'Interview Finished'}'?\nIf follow-up, provide only the follow-up question. If move to next, provide exactly the next structured question.")
        ]
        
        response = self.llm.invoke(prompt).content
        
        if self.current_question_index < len(self.questions) and self.questions[self.current_question_index] in response:
            self.current_question_index += 1
            self.asked_follow_up = False
        else:
            self.asked_follow_up = True
            
        self.memory.save_context({"input": last_response}, {"output": response})
        return response

    def is_finished(self):
        return self.current_question_index >= len(self.questions)

    def generate_summary(self):
        history = self.memory.load_memory_variables({})["history"]
        prompt = [
            self.system_prompt,
            *history,
            HumanMessage(content="Summarize this interview. Highlight top reasons for exit, employee sentiment, and improvement suggestions. Format as a structured summary.")
        ]
        return self.llm.invoke(prompt).content

    def get_structured_data(self):
        history = self.memory.load_memory_variables({})["history"]
        prompt = [
            self.system_prompt,
            *history,
            HumanMessage(content="Extract the key points for each of the 6 interview questions into a JSON object. Keys should be brief descriptions of the questions.")
        ]
        response = self.llm.invoke(prompt).content
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0].strip()
        return json.loads(response)
