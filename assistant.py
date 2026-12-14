
import streamlit as st
from groq import Groq


def get_ai_response(messages):
    try:
        api_key = st.secrets["GROQ_API_KEY"]
        client = Groq(api_key=api_key)

        conversation = [
            {
                "role": "system",
                "content": (
                    "You are EcoSort AI, an intelligent waste management "
                    "and recycling assistant. Help users understand waste "
                    "classification, segregation, recycling, disposal, "
                    "and environmental protection. Give clear, practical "
                    "answers. For hazardous, chemical, medical, and "
                    "electronic waste, advise users to follow local "
                    "authorized disposal guidelines. Stay focused on "
                    "waste management and environmental topics."
                )
            }
        ]

        conversation.extend(messages)

        response = client.chat.completions.create(
           model="openai/gpt-oss-120b",
            messages=conversation,
            temperature=0.5,
            max_tokens=700
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"AI Assistant Error: {str(e)}"
