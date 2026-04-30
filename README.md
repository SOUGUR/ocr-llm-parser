# OCR + LLM Question Parser (FastAPI)

This project implements a minimal full-stack backend using FastAPI that processes a PDF question paper and converts it into structured JSON using OCR and an LLM. It also provides endpoints to store, retrieve, and answer these questions.

## Features

- **PDF Upload & Processing**: Accepts PDF files containing multiple-choice questions, extracts text using OCR, and parses them into structured JSON using an LLM.
- **Question Management**: Stores parsed questions in a SQLite database.
- **Answer Submission**: Allows users to select and submit answers for questions.
- **Answer Retrieval**: Fetches all answered questions with selected options.

## Tech Stack

- **Backend**: FastAPI (Python)
- **OCR**: Tesseract (via `pytesseract`)
- **LLM**: OpenAI API (or any compatible LLM)
- **Database**: SQLite (via SQLAlchemy ORM)
- **PDF Processing**: `pdf2image` for PDF to image conversion

## Setup and Installation

1.  **Clone the repository (if applicable) or navigate to the project directory:**

    ```bash
    cd /home/ubuntu/ocr-llm-parser
    ```

2.  **Install system dependencies:**

    This project requires `tesseract-ocr` and `poppler-utils`.

    ```bash
    sudo apt-get update
    sudo apt-get install -y tesseract-ocr libtesseract-dev poppler-utils
    ```

3.  **Install Python dependencies:**

    ```bash
    pip3 install -r requirements.txt
    ```

## Running the Application

1.  **Start the FastAPI application:**

    ```bash
    uvicorn main:app --host 0.0.0.0 --port 8000
    ```

    The application will be accessible at `http://0.0.0.0:8000`.

## API Endpoints

### 1. Upload & Process PDF

`POST /upload-pdf/`

Upload a PDF file containing multiple-choice questions. The system will process it using OCR and LLM, then store the questions in the database.

**Request Example (using `curl`):**

```bash
curl -X POST "http://0.0.0.0:8000/upload-pdf/" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@./sample.pdf;type=application/pdf"
```

**Expected JSON Response Format:**

```json
[
  {
    "question_text": "What is 2+2?",
    "option_a": "1",
    "option_b": "2",
    "option_c": "3",
    "option_d": "4",
    "correct_answer": "4",
    "id": 1
  }
]
```

### 2. Get All Questions

`GET /questions/`

Retrieves a list of all questions stored in the database.

**Request Example (using `curl`):**

```bash
curl -X GET "http://0.0.0.0:8000/questions/" \
     -H "accept: application/json"
```

### 3. Submit Answer

`POST /answer/`

Submits a user's answer for a specific question.

**Request Example (using `curl`):**

```bash
curl -X POST "http://0.0.0.0:8000/answer/" \
     -H "accept: application/json" \
     -H "Content-Type: application/json" \
     -d '{
           "question_id": 1,
           "selected_option": "4"
         }'
```

### 4. Get Answers

`GET /answers/`

Retrieves all answered questions along with the selected options.

**Request Example (using `curl`):**

```bash
curl -X GET "http://0.0.0.0:8000/answers/" \
     -H "accept: application/json"
```

## Project Structure

```
ocr-llm-parser/
├── main.py
├── database.py
├── schemas.py
├── requirements.txt
├── sample.md
└── sample.pdf
```

## Author

Developed as a specialized OCR + LLM parsing solution.
