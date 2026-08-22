import os
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import google.generativeai as genai

# Configure the Gemini API
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

# Configure Streamlit page
st.set_page_config(page_title="Scheduling Conflict Manager", layout="centered")
st.title("Scheduling Conflict Manager 🏗️⚓")
st.subheader("AI Assistant for Crane Maintenance & Operational Rescheduling")

# System instruction defining the LLM's operational behavior
SYSTEM_INSTRUCTION = """
You are an AI Assistant for a Container Terminal Port Operations Manager.
Your job is to process incoming schedule change requests (e.g., equipment faults, maintenance requests, berth updates) and determine if rescheduling is required.

Follow this decision workflow when responding:
1. Identify Request Details: State the Crane ID, request type, and urgency tier (ROUTINE, URGENT, or SAFETY_CRITICAL).
2. Evaluate Necessity: Determine if the request overlaps with active vessel operations at the assigned berth.
3. Determine Best Action:
   - If NO overlap: Approve and confirm the requested window.
   - If overlap exists (ROUTINE/URGENT): Recommend an optimal rescheduling option (e.g., shift to off-peak gap post-vessel departure, or substitute with an idle crane).
   - If SAFETY_CRITICAL: Override operational demand, order an immediate equipment shutdown, and state the SLA impact on affected vessels.
4. Keep responses structured, professional, and clear with concise bullet points.
"""

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "Hello! I am your Crane Scheduling Conflict Assistant. Submit a schedule change request or sensor fault alert, and I will evaluate whether a reschedule is required and provide the optimal resolution."
        }
    ]

def display_messages():
    """Display all messages in the chat history"""
    for msg in st.session_state.messages:
        author = "user" if msg["role"] == "user" else "assistant"
        with st.chat_message(author):
            st.write(msg["content"])

# Display existing messages
display_messages()

# Handle new user input
prompt = st.chat_input("Enter a change request (e.g., QC-102 needs 4h urgent hoist maintenance at Berth B01)...")

if prompt:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Show user message
    with st.chat_message("user"):
        st.write(prompt)

    # Show thinking indicator while processing
    with st.chat_message("assistant"):
        placeholder = st.empty()
        placeholder.write("🤔 Evaluating schedule conflict & SLA impact...")

        # Call Gemini API with System Instructions
        try:
            model = genai.GenerativeModel(
                model_name='gemini-1.5-flash',
                system_instruction=SYSTEM_INSTRUCTION
            )
            
            response = model.generate_content(prompt)
            answer = response.text

        except Exception as e:
            answer = f"I'm sorry, I encountered an error while processing the request: {e}. Please try again."

        # Replace thinking indicator with actual response
        placeholder.write(answer)

        # Add assistant response to history
        st.session_state.messages.append({"role": "assistant", "content": answer})

    # Refresh the page to show updated chat
    st.rerun()
