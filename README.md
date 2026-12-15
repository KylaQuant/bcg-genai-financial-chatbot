# GFC Financial Chatbot – Prototype
**Author:** Mikaela Sowah | BCG GenAI Job Simulation, Task 2

## What's in this repository
| File | What it is |
|---|---|
| `chatbot.py` | The chatbot (Task 2) |
| `financial_data.csv` | Revenue, net income, assets, liabilities and operating cash flow for Apple, Microsoft and Tesla, FY2023–2025, taken from their 10-K filings (USD millions) |
| `test_results.txt` | Output from testing the chatbot with 10 questions |
| Task 1 notebook (`.ipynb`) | The analysis behind the chatbot: year-on-year growth, profit margin, debt ratio and cash conversion, with written findings |

## How it works
- Loads the Task 1 data (`financial_data.csv`: Apple, Microsoft and Tesla, FY2023–2025, USD millions) with pandas and adds growth, profit margin and debt ratio columns.
- **Rule-based logic:** the question is lower-cased and checked for keywords (company names, years, and topics such as "revenue", "net income"/"profit", "margin", "debt"). An if/elif chain picks the answer and fills it with figures from the data rather than hard-coded text.
- **State management:** the bot remembers the last company and topic, so follow-ups like "What about Tesla?" or "And in 2023?" work.
- **Error handling:** unrecognised questions get a polite message pointing to `help`; if the company is missing, it asks which one.
- **Plain-English answers:** figures are shown in $bn, margins are explained as "$ of profit per $100 of sales", and one-off tax items are flagged so the numbers aren't misleading.

## Questions it can answer
1. What is [company]'s total revenue? (with year-on-year change)
2. How has net income changed over the last year?
3. What is [company]'s profit margin?
4. How much debt does [company] have? (debt ratio)
5. Compare the companies / Which company has the best profit margin?

Add a year (2023, 2024 or 2025) to any question; the default is 2025.

## How to run
Put `chatbot.py` and `financial_data.csv` in the same folder, run `python chatbot.py` and type questions (`quit` to exit). Test output is in `test_results.txt`.  Install pandas first with `pip install -r requirements.txt`.

## Limitations
- Keyword matching, not real language understanding: unusual wording or spelling mistakes may not be recognised, and a question naming two companies only uses one.
- Only three companies, five metrics and FY2023–2025. The data is static and was entered by hand from 10-K filings, not live.
- Comparisons cover FY2025 only; follow-up questions go back to FY2025 unless a year is given.
- Fiscal years end in different months (June, September, December), so the years don't line up exactly.
- It reports figures; it is not investment advice.

## Next steps
Add NLP (e.g. intent classification) to understand free-form questions, connect to live data (e.g. the SEC EDGAR API), and build a simple web interface with Flask.


## Example conversation
```
You: What is Apple's total revenue?
Bot: Apple's total revenue in FY2025 was $416.2bn, up 6.4% on the year before.

You: How has net income changed over the last year?
Bot: Apple's net income in FY2025 was $112.0bn, up 19.5% on the year before. Note: the jump is partly because 2024 included a one-off $10.2bn tax charge.

You: What about Tesla?
Bot: Tesla's net income in FY2025 was $3.8bn, down 46.5% on the year before.

You: What's the weather like?
Bot: Sorry, I didn't understand that. I can answer about revenue, net income, profit margin, debt, or compare the companies. Type 'help' for examples.
```
