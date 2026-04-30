from pydantic import BaseModel
from typing import List, Optional

class QuestionBase(BaseModel):
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: Optional[str] = None

class QuestionCreate(QuestionBase):
    pass

class Question(QuestionBase):
    id: int

    class Config:
        from_attributes = True

class AnswerCreate(BaseModel):
    question_id: int
    selected_option: str

class Answer(BaseModel):
    id: int
    question_id: int
    selected_option: str

    class Config:
        from_attributes = True

class AnswerResponse(BaseModel):
    question: Question
    selected_option: str
