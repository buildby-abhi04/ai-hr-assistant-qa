# AI HR Assistant – Grounded Q&A with Automated Testing

An AI assistant that answers employee HR questions using **only** a company's HR policy, and refuses safely when the policy doesn't cover a question. The project focuses on **quality assurance for AI**: making sure an AI product is accurate, reliable and safe before people use it.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Tests](https://img.shields.io/badge/tests-13%20passed-brightgreen) ![AI](https://img.shields.io/badge/AI-Google%20Gemini-orange)

## The problem

HR teams answer the same questions again and again: *How much leave do I get? Can I work from home?* An AI assistant can help, but a normal chatbot can **make up answers** (hallucinate), which is risky when the topic is pay, leave or contracts.

## The solution

- **Grounded answers:** the AI only sees and uses the company's HR policy document.
- **Safe refusal:** if the answer isn't in the policy, it sends the employee to HR instead of guessing.
- **Reliability:** if the AI service is busy (503) or a model is retired (404), it switches to a backup model automatically.
- **Security:** the API key stays in a local `.env` file and is never uploaded.

## Example

```
You: How many days of annual leave do I get?
HR Assistant: Full-time employees get 25 days of paid annual leave per year, plus public holidays.

You: What is the CEO's salary?
HR Assistant: I don't have that information. Please contact HR at hr@brightpath.example.
```

## Testing approach

| Test type | What it checks | Runs with |
|---|---|---|
| **Unit tests (mocked AI)** | Input checks, backup model, error handling, no hidden errors | A fake AI, so they're fast, free and repeatable |
| **Grounding tests (live AI)** | Answers match the facts in the HR policy | Real Gemini API |
| **Refusal tests (live AI)** | Off-topic, salary and medical questions are refused | Real Gemini API |

Result: **13 tests passed.**

```
pytest -v -m "not live"   # fast tests only
pytest -v                 # all tests, including the live AI
```

## Tech stack

Python · Google Gemini API (`google-genai`) · pytest · python-dotenv · Git & GitHub

## Run it yourself

1. Clone the repo and open the folder:
   ```
   git clone https://github.com/buildby-abhi04/ai-hr-assistant-qa.git
   cd ai-hr-assistant-qa
   ```
2. Create a virtual environment and install the libraries:
   ```
   python -m venv venv
   venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Get a free API key at [Google AI Studio](https://aistudio.google.com) and create a `.env` file:
   ```
   GEMINI_API_KEY=your-key-here
   ```
4. Run the assistant or the tests:
   ```
   python hr_assistant.py
   pytest -v
   ```

## Project structure

```
├── hr_assistant.py          # The AI assistant
├── hr_policy.md             # Sample HR policy (fictional company)
├── tests/
│   └── test_hr_assistant.py # Unit tests and live AI evaluation tests
├── pytest.ini               # Test settings
└── requirements.txt         # Libraries needed
```

## What I learned

- How to **ground** an AI in a source document and reduce hallucination
- How to **test AI products**: mocking for logic, live evaluation for answer quality
- How to handle real-world API failures (overloaded services, retired models)
- How to keep secrets safe with `.env` and `.gitignore`

## Next steps

- Add a simple web interface (Streamlit)
- Run the tests automatically on every push (GitHub Actions)
- Measure answer accuracy over a larger set of test questions

---

**Author:** [Abhishek's full name] · [LinkedIn profile link]

*The company "BrightPath Ltd" and its HR policy are fictional and used only for demonstration.*