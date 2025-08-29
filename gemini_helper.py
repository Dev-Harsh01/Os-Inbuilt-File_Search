import os
import google.generativeai as genai

# Configure Gemini API
genai.configure(api_key=os.environ.get("AIzaSyAtX6Hh9MvAq_RJwc218yNBT8KM7ylmmGA"))

def query_gemini(context_chunks, user_query):
    """Sends context and query to Gemini and returns the model's response."""
    model = genai.GenerativeModel("gemini-1.5-flash")
    context_text = "\n\n".join([f"From {doc.metadata.get('file_path')}:\n{doc.page_content}" for doc in context_chunks])
    prompt = f"""
You are a smart document finder.
The user asked: {user_query}

Here are the most relevant document excerpts:
{context_text}

Please:
1. Identify the most likely file(s) they are referring to.
2. Explain why it matches.
3. Provide the file path(s).
4. If relevant, summarize the content briefly.
"""
    response = model.generate_content(prompt)
    return response.text
