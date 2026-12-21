import pandas as pd
import os

from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Connect Gemini API
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Load dataset
df = pd.read_csv("ai_data_analyst_sales_dataset.csv")

print("AI Data Analyst Chatbot")
print("-----------------------")

print("Dataset Loaded Successfully!")
print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

print("\nAvailable Columns:")
print(df.columns.tolist())

# Function to understand user questions
def understand_question(question):

    prompt = f"""
    You are an AI Data Analyst.

    Understand the user's question about a sales dataset.

    User Question: {question}

    Identify what the user wants to know.
    Explain the required analysis in simple words.
    Do not create or assume any numbers.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# Take question from user
question = input("\nAsk your question about the sales data: ")

# Get AI understanding
answer = understand_question(question)

print("\nGemini Understanding:")
print(answer)

# Function to analyze city-wise sales
def get_city_sales():

    city_sales = df.groupby("City")["Sales"].sum()

    top_city = city_sales.idxmax()
    highest_sales = city_sales.max()

    return top_city, highest_sales


# Display result
city, sales = get_city_sales()

print("\nCity-wise Sales Analysis:")
print("Highest Revenue City:", city)
print("Total Sales:", sales)


# Function to answer sales questions
def answer_question(question):

    question_lower = question.lower()

    # Check for highest sales city
    if "highest sales" in question_lower or "top city" in question_lower:

        city_sales = df.groupby("City")["Sales"].sum()

        top_city = city_sales.idxmax()
        highest_sales = city_sales.max()

        result = f"""
        Highest Revenue City: {top_city}
        Total Sales: ₹{highest_sales:,.2f}
        """

    else:
        result = "Sorry, this question is not supported yet."

    # Send actual result to Gemini
    prompt = f"""
    You are a professional Data Analyst.

    User Question: {question}

    Actual Analysis Result:
    {result}

    Explain this result in simple English.
    Do not change or invent any numbers.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# Ask user a question
question = input("\nAsk your question about the sales data: ")

# Display final answer
final_answer = answer_question(question)

print("\nAI Data Analyst Answer:")
print(final_answer)


# Continuous Chatbot
print("\n================================")
print("Welcome to AI Data Analyst Chatbot")
print("Type 'exit' to stop the chatbot.")
print("================================")

while True:

    question = input("\nYou: ")

    if question.lower() == "exit":
        print("Chatbot: Thank you! Have a great day.")
        break

    answer = answer_question(question)

    print("\nAI Data Analyst:", answer)