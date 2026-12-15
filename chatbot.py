# GFC Financial Chatbot - rule-based prototype (BCG GenAI Job Simulation, Task 2)
import pandas as pd

# ---------- 1. Load the Task 1 data and add the analysis columns ----------
df = pd.read_csv('financial_data.csv')
df['Revenue Growth (%)'] = df.groupby('Company')['Total Revenue'].pct_change() * 100
df['Net Income Growth (%)'] = df.groupby('Company')['Net Income'].pct_change() * 100
df['Profit Margin (%)'] = df['Net Income'] / df['Total Revenue'] * 100
df['Debt Ratio (%)'] = df['Total Liabilities'] / df['Total Assets'] * 100

COMPANIES = ['Apple', 'Microsoft', 'Tesla']
YEARS = [2023, 2024, 2025]

# State: remembers the last company and topic, so follow-ups like "What about Tesla?" work
state = {'company': None, 'topic': None}

# One-off items found in the 10-Ks, so the bot doesn't give a misleading picture
NOTES = {
    ('Apple', 2024): "Note: this includes a one-off $10.2bn tax charge (EU State Aid ruling).",
    ('Apple', 2025): "Note: the jump is partly because 2024 included a one-off $10.2bn tax charge.",
    ('Tesla', 2023): "Note: this was boosted by a one-off $5.0bn tax benefit.",
    ('Tesla', 2024): "Note: the fall looks bigger because 2023 included a one-off $5.0bn tax benefit.",
}

HELP_TEXT = """I can answer questions about Apple, Microsoft and Tesla (fiscal years 2023-2025). Try:
- What is Apple's total revenue?
- How has net income changed over the last year?
- What is Tesla's profit margin?
- How much debt does Microsoft have?
- Compare the companies
Follow-ups work too, e.g. "What about Tesla?" or "And in 2023?"."""

SORRY_TEXT = ("Sorry, I didn't understand that. I can answer about revenue, net income, "
              "profit margin, debt, or compare the companies. Type 'help' for examples.")


# ---------- 2. Small helper functions ----------
def money(millions):
    """Turn USD millions into readable text, e.g. 416161 -> $416.2bn"""
    return f"${millions / 1000:,.1f}bn"


def up_down(growth):
    """Turn a growth % into words, e.g. -2.9 -> 'down 2.9%'"""
    return f"{'up' if growth > 0 else 'down'} {abs(growth):.1f}%"


def get_row(company, year):
    """Return one company's data for one year."""
    return df[(df['Company'] == company) & (df['Year'] == year)].iloc[0]


def find_company(q):
    for c in COMPANIES:
        if c.lower() in q:
            return c
    return None


def find_year(q):
    for y in YEARS:
        if str(y) in q:
            return y
    return None


def find_topic(q):
    # Order matters: check 'margin' before 'profit'
    if 'margin' in q:
        return 'margin'
    if 'debt' in q or 'liabilit' in q:
        return 'debt'
    if 'net income' in q or 'profit' in q or 'earnings' in q:
        return 'net income'
    if 'revenue' in q or 'sales' in q:
        return 'revenue'
    return None


# ---------- 3. The chatbot (rule-based if/elif logic) ----------
def financial_chatbot(user_query):
    q = user_query.lower()

    if 'help' in q:
        return HELP_TEXT

    # Comparison questions cover all three companies, so no company is needed
    if 'compare' in q or 'which company' in q or 'best' in q:
        sort_by = 'Profit Margin (%)' if 'margin' in q else 'Revenue Growth (%)'
        latest = df[df['Year'] == 2025].sort_values(sort_by, ascending=False)
        answer = f"FY2025 comparison, ranked by {sort_by.replace(' (%)', '').lower()}:"
        for _, row in latest.iterrows():
            answer += (f"\n- {row['Company']}: revenue growth {row['Revenue Growth (%)']:.1f}%, "
                       f"profit margin {row['Profit Margin (%)']:.1f}%")
        return answer

    company = find_company(q)
    topic = find_topic(q)
    year = find_year(q)

    # Error handling: nothing recognised at all
    if company is None and topic is None and year is None:
        return SORRY_TEXT

    # State management: fill in anything missing from the previous question
    if company:
        state['company'] = company
    if topic:
        state['topic'] = topic
    company, topic = state['company'], state['topic']
    year = year or 2025  # default to the latest year

    if topic is None:
        return f"What would you like to know about {company}? Revenue, net income, profit margin or debt?"
    if company is None:
        return "Which company do you mean: Apple, Microsoft or Tesla?"

    row = get_row(company, year)

    if topic == 'revenue':
        answer = f"{company}'s total revenue in FY{year} was {money(row['Total Revenue'])}"
        growth = row['Revenue Growth (%)']
        if pd.isna(growth):
            return answer + " (my data has no earlier year to compare with)."
        return answer + f", {up_down(growth)} on the year before."

    if topic == 'net income':
        answer = f"{company}'s net income in FY{year} was {money(row['Net Income'])}"
        growth = row['Net Income Growth (%)']
        if pd.isna(growth):
            answer += " (my data has no earlier year to compare with)."
        else:
            answer += f", {up_down(growth)} on the year before."
        if (company, year) in NOTES:
            answer += " " + NOTES[(company, year)]
        return answer

    if topic == 'margin':
        m = row['Profit Margin (%)']
        return (f"{company}'s profit margin in FY{year} was {m:.1f}%, "
                f"so it kept about ${m:.0f} of profit from every $100 of sales.")

    if topic == 'debt':
        d = row['Debt Ratio (%)']
        answer = (f"{company}'s debt ratio in FY{year} was {d:.1f}%: "
                  f"for every $100 of assets it owes about ${d:.0f}.")
        if d < 50:
            answer += " That's a low, comfortable level."
        elif d < 70:
            answer += " That's a moderate level."
        else:
            answer += " That's high."
            if company == 'Apple':
                answer += " For Apple this mainly comes from large share buybacks, not money trouble."
        return answer


# ---------- 4. Chat loop for the command line ----------
def chat():
    state['company'], state['topic'] = None, None
    print("Bot: Hi! I'm the GFC financial chatbot. Ask me about Apple, Microsoft or Tesla.")
    print("Bot: Type 'help' for example questions or 'quit' to stop.")
    while True:
        user_input = input("You: ")
        if user_input.strip().lower() in ['quit', 'exit', 'bye']:
            print("Bot: Goodbye!")
            break
        print("Bot:", financial_chatbot(user_input))


if __name__ == '__main__':
    chat()
