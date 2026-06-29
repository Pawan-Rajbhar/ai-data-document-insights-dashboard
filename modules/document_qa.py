import re
from typing import Dict, Any, List

def search_document_offline(pages: List[Dict[str, Any]], question: str) -> Dict[str, Any]:
    """
    Offline keyword retrieval engine. Splits document pages into paragraphs,
    ranks them by keyword overlap, and returns the top matches with source citations.
    """
    q_words = set(re.findall(r'\b\w{3,}\b', question.lower()))
    # Remove common stop words
    stopwords = {"what", "when", "where", "which", "who", "whom", "this", "that", "these", "those", "have", "with", "from", "contract", "agreement", "document", "quotation"}
    q_keywords = q_words - stopwords
    
    if not q_keywords:
        q_keywords = q_words if q_words else {"payment", "term", "value", "date", "customer"}

    scored_blocks = []
    
    for pg in pages:
        page_num = pg["page_number"]
        text = pg["text"]
        
        # Split page by paragraphs
        paragraphs = [p.strip() for p in re.split(r'\n{2,}', text) if p.strip()]
        
        # If no double-newline paragraphs, split by single newline
        if len(paragraphs) <= 1:
            paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
            
        for p_idx, p in enumerate(paragraphs):
            p_lower = p.lower()
            # Calculate overlap score
            score = sum(1 for kw in q_keywords if kw in p_lower)
            # Give boost if key terms are grouped closely
            if score > 0:
                scored_blocks.append({
                    "page": page_num,
                    "block_index": p_idx,
                    "text": p,
                    "score": score
                })
                
    # Sort by score descending
    scored_blocks.sort(key=lambda x: x["score"], reverse=True)
    
    if scored_blocks and scored_blocks[0]["score"] > 0:
        # Take top 3 blocks
        top_blocks = scored_blocks[:3]
        
        # Construct summary response
        answer = "Based on local semantic keyword matching, here are the most relevant sections found in the document:\n\n"
        for idx, block in enumerate(top_blocks):
            answer += f"**Source [Page {block['page']}]:**\n> {block['text']}\n\n"
            
        return {
            "matched": True,
            "answer": answer,
            "sources": top_blocks
        }
        
    return {
        "matched": False,
        "answer": "I couldn't find any specific paragraphs in the document that closely match your question keywords. Please try adjusting your question or enable the LLM toggle in the sidebar.",
        "sources": []
    }

def search_document_llm(full_text: str, question: str, provider: str, api_key: str) -> Dict[str, Any]:
    """
    LLM-powered document Q&A. Sends the full text of the document and the question to the LLM.
    """
    prompt = f"""
You are an expert AI document auditor. You are reviewing the following document text:

--- BEGIN DOCUMENT TEXT ---
{full_text}
--- END DOCUMENT TEXT ---

User Question: "{question}"

Answer the user's question accurately using ONLY the information provided in the document.
If the document does not contain the answer, state that it cannot be found in the text.
Quote relevant sentences where appropriate to back up your answer.
Keep your response concise, structured, and easy to read.
"""

    try:
        if provider == "Google Gemini":
            from google import genai
            
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            raw_text = response.text
        elif provider == "OpenAI":
            import openai
            
            client = openai.OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0
            )
            raw_text = response.choices[0].message.content
        else:
            return {"matched": False, "answer": f"Unknown LLM provider: {provider}"}
            
        return {
            "matched": True,
            "answer": raw_text.strip()
        }
        
    except Exception as e:
        return {
            "matched": False,
            "answer": f"Error calling {provider} API: {str(e)}. Please check your API key and connection."
        }
