import pandas as pd

# Load dataset
df = pd.read_csv("ai_data_analyst_sales_dataset.csv")

print("First 5 Records:")
print(df.head())

print("\nDataset Information:")
df.info()

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns)    

 # Check missing values
print("\nMissing Values:")
print(df.isnull().sum()) 

# Check duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Statistical summary
print("\nStatistical Summary:")
print(df.describe())

# Unique values
print("\nUnique Values:")
print(df.nunique())  

df = df.dropna()

df = df.drop_duplicates()

df["Order_Date"] = pd.to_datetime(
    df["Order_Date"],
    format="%d-%m-%Y"
)

print(df.dtypes)

print("Final Dataset Shape:", df.shape)

print("Missing Values:")
print(df.isnull().sum())

print("Duplicate Records:", df.duplicated().sum())


total_sales = df["Sales"].sum()

print("Total Sales:", total_sales)

total_orders = df["Order_ID"].nunique()

print("Total Orders:", total_orders)

best_product = df.groupby("Product")["Quantity"].sum().idxmax()

print("Best Selling Product:", best_product)

city_sales = df.groupby("City")["Sales"].sum().sort_values(ascending=False)

print("\nCity-wise Sales:")
print(city_sales)

category_sales = df.groupby("Category")["Sales"].sum()

print("\nCategory-wise Sales:")
print(category_sales)

df["Month"] = df["Order_Date"].dt.month

monthly_sales = df.groupby("Month")["Sales"].sum()

print("\nMonthly Sales:")
print(monthly_sales)

import matplotlib.pyplot as plt
import seaborn as sns

category_sales = df.groupby("Category")["Sales"].sum()

plt.figure(figsize=(8, 5))
category_sales.plot(kind="bar")

plt.title("Category-wise Sales")
plt.xlabel("Category")
plt.ylabel("Total Sales")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

city_sales = df.groupby("City")["Sales"].sum().sort_values(ascending=False)

plt.figure(figsize=(10, 5))
city_sales.plot(kind="bar")

plt.title("City-wise Sales")
plt.xlabel("City")
plt.ylabel("Total Sales")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

monthly_sales = df.groupby("Month")["Sales"].sum()

plt.figure(figsize=(9, 5))
monthly_sales.plot(kind="line", marker="o")

plt.title("Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Total Sales")
plt.grid(True)
plt.tight_layout()
plt.show()

payment_sales = df.groupby("Payment_Mode")["Sales"].sum()

plt.figure(figsize=(7, 7))
payment_sales.plot(kind="pie", autopct="%1.1f%%")

plt.title("Sales by Payment Mode")
plt.ylabel("")
plt.show()



# Prepare Business Summary

total_sales = df["Sales"].sum()

total_orders = df["Order_ID"].nunique()

best_product = df.groupby("Product")["Quantity"].sum().idxmax()

top_city = df.groupby("City")["Sales"].sum().idxmax()

top_category = df.groupby("Category")["Sales"].sum().idxmax()

business_summary = f"""
Business Sales Summary:

Total Sales: {total_sales}
Total Orders: {total_orders}
Best Selling Product: {best_product}
Top Revenue City: {top_city}
Top Performing Category: {top_category}
"""

print("\nBusiness Summary:")
print(business_summary)


from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"""
    You are a professional Data Analyst.

    Analyze the following business sales summary.

    Provide:
    1. Important business insights.
    2. Sales performance analysis.
    3. Top performing areas.
    4. Business problems or opportunities.
    5. Practical business recommendations.

    Use simple English.

    Business Summary:
    {business_summary}
    """
)

print("\nAI Generated Business Insights:")
print(response.text)







