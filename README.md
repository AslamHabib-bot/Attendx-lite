# AttendX Lite

A Hinglish attendance advisor for college students. Ask "kal OS ki class skip kar sakta hoon?" and get an answer based on your real attendance numbers.

Built for the Homingo Hack Days (LLM apps track, bring-your-own-idea).

## The problem
- **What has changed:** many Indian colleges enforce a minimum attendance (often 75%) before students can sit exams, and students mostly track it in their heads.
- **What is broken because of it:** students find out they are short too late, and cannot easily work out how many classes they can still miss.
- **What I want to exist:** an assistant that answers attendance questions in the language students actually use, with correct numbers.

## How it works
1. `core.py` calculates percentage, classes you can still miss, and classes you must attend in a row. It uses exact integer maths, no AI.
2. `advisor.py` sends those numbers plus your question to Gemini. The prompt forbids the model from doing any maths; it only explains the facts in Hinglish.
3. `app.py` is the Streamlit page: edit your subjects, see the table, chat.

**Why the maths is not done by the AI:** LLMs get arithmetic wrong. Keeping the calculation in code makes the answers reliable and checkable.

**Graceful failure:** the API sometimes returns 503 (overloaded). `advisor.py` retries with increasing waits, then falls back to a second model, then shows a friendly message instead of crashing.

## Setup
```bash
pip install -r requirements.txt
```
Get a free API key from Google AI Studio, then either:
- copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste your key, or
- set an environment variable: `export GEMINI_API_KEY="your-key"`

Run:
```bash
streamlit run app.py
```
If a model name is rejected, set `GEMINI_MODEL` (and `GEMINI_FALLBACK_MODEL`) to a name from AI Studio's model list.

## Evaluation
```bash
python eval.py
```
It asks questions about 5 sample subjects and checks each answer against the calculator's result (does the reply contain the right number, say yes/no correctly, name the lowest subject). The check is keyword-based, so treat the score as a rough measure.

**Results:** _fill in after running_ `python eval.py` _(score, and which questions failed)._

## Limitations
- Single student, no login, nothing is stored.
- Attendance is entered by hand; there is no timetable or database yet.
- Evaluation is keyword-based and covers simple questions, not multi-day planning.

## Next
Full AttendX: timetable, database, Telegram bot, absence planner.
