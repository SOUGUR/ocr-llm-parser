import os
import json
from typing import List
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import pytesseract
from pdf2image import convert_from_bytes
from openai import OpenAI

from database import init_db, get_db, Question as DBQuestion, Answer as DBAnswer
import schemas

app = FastAPI(title="OCR + LLM Question Parser")

# Initialize DB
init_db()

# Initialize OpenAI Client
# Note: The environment variables OPENAI_API_KEY and OPENAI_BASE_URL are pre-configured in the sandbox
client = OpenAI()

def process_ocr(pdf_content: bytes) -> str:
    images = convert_from_bytes(pdf_content)
    full_text = ""
    for image in images:
        text = pytesseract.image_to_string(image)
        full_text += text + "\n"
    return full_text

def parse_with_llm(text: str) -> List[dict]:
    prompt = f"""
    Extract multiple choice questions from the following text. 
    Each question must have exactly 4 options. 
    Return strictly valid JSON as a list of objects with fields: 
    "question", "options" (array of exactly 4 strings), and "correct_answer" (if available, otherwise null). 
    Do not include explanations or any other text outside the JSON.

    Text:
    {text}
    """
    
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that extracts structured data from text."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"}
    )
    
    content = response.choices[0].message.content
    data = json.loads(content)
    
    # Handle cases where LLM might wrap the list in a key like "questions"
    if isinstance(data, dict) and "questions" in data:
        return data["questions"]
    elif isinstance(data, list):
        return data
    else:
        # If it's a single object, wrap it in a list
        return [data]

@app.post("/upload-pdf/", response_model=List[schemas.Question])
async def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    content = await file.read()
    
    # 1. OCR
    raw_text = process_ocr(content)
    
    # 2. LLM Parsing
    try:
        parsed_questions = parse_with_llm(raw_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM parsing failed: {str(e)}")
    
    # 3. Save to DB
    db_questions = []
    for q in parsed_questions:
        options = q.get("options", ["", "", "", ""])
        # Ensure we have 4 options
        while len(options) < 4:
            options.append("")
            
        db_q = DBQuestion(
            question_text=q.get("question", ""),
            option_a=options[0],
            option_b=options[1],
            option_c=options[2],
            option_d=options[3],
            correct_answer=q.get("correct_answer")
        )
        db.add(db_q)
        db_questions.append(db_q)
    
    db.commit()
    for q in db_questions:
        db.refresh(q)
        
    return db_questions

@app.get("/questions/", response_model=List[schemas.Question])
def get_questions(db: Session = Depends(get_db)):
    return db.query(DBQuestion).all()

@app.post("/answer/", response_model=schemas.Answer)
def submit_answer(answer: schemas.AnswerCreate, db: Session = Depends(get_db)):
    # Verify question exists
    question = db.query(DBQuestion).filter(DBQuestion.id == answer.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    db_answer = DBAnswer(
        question_id=answer.question_id,
        selected_option=answer.selected_option
    )
    db.add(db_answer)
    db.commit()
    db.refresh(db_answer)
    return db_answer

@app.get("/answers/", response_model=List[schemas.AnswerResponse])
def get_answers(db: Session = Depends(get_db)):
    answers = db.query(DBAnswer).all()
    results = []
    for ans in answers:
        results.append({
            "question": ans.question,
            "selected_option": ans.selected_option
        })
    return results

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
