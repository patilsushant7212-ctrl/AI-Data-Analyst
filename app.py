import streamlit as st
import pandas as pd
import os

from dotenv import load_dotenv
from google import genai

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# 2. CUSTOM DASHBOARD STYLING
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
}

h1 {
    color: #172554;
    font-size: 38px !important;
    font-weight: 700;
}

h2, h3 {
    color: #0F172A !important;
    font-weight: 800 !important;
    opacity: 1 !important;
}

.stMarkdown p {
    color: #334155;
}

[data-testid="stSubheader"] {
    color: #0F172A !important;
    font-weight: 800 !important;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
    box-shadow: 0px 2px 8px rgba(0,0,0,0.05);
}

[data-testid="stSidebar"] {
    background-color: #172554;
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: white !important;
    font-weight: 800 !important;
}

.stButton > button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 20px;
}

.stButton > button:hover {
    background-color: #1D4ED8;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. GEMINI API CONFIGURATION
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = None

if api_key:
    client = genai.Client(api_key=api_key)
else:
    client = None


# --------------------------------------------------
# 4. APPLICATION TITLE
# --------------------------------------------------

st.title("📊 AI Data Analyst")

st.subheader(
    "Your Personal AI-Powered Data Analysis Assistant"
)

st.sidebar.title("Navigation")

st.sidebar.info(
    "Upload your dataset and explore your business data."
)


# --------------------------------------------------
# 5. FILE UPLOADER
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload CSV or Excel File",
    type=["csv", "xlsx"]
)


if uploaded_file is not None:

    try:

        # Read Dataset
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)


        # --------------------------------------------------
        # 6. INTERACTIVE DASHBOARD FILTERS
        # --------------------------------------------------

        st.sidebar.header("🔍 Dashboard Filters")

        filtered_df = df.copy()

        # City Filter
        if "City" in df.columns:

            cities = sorted(
                df["City"].dropna().unique()
            )

            selected_cities = st.sidebar.multiselect(
                "Select City",
                options=cities,
                default=cities
            )

            filtered_df = filtered_df[
                filtered_df["City"].isin(selected_cities)
            ]

        # Category Filter
        if "Category" in df.columns:

            categories = sorted(
                df["Category"].dropna().unique()
            )

            selected_categories = st.sidebar.multiselect(
                "Select Category",
                options=categories,
                default=categories
            )

            filtered_df = filtered_df[
                filtered_df["Category"].isin(selected_categories)
            ]

        df = filtered_df.copy()


        # --------------------------------------------------
        # 7. DATE-WISE SALES FILTER
        # --------------------------------------------------

        if "Order_Date" in df.columns:

            st.sidebar.subheader("📅 Date Filter")

            df["Order_Date"] = pd.to_datetime(
                df["Order_Date"],
                format="%d-%m-%Y",
                errors="coerce"
            )

            min_date = df["Order_Date"].min()
            max_date = df["Order_Date"].max()

            if pd.notna(min_date) and pd.notna(max_date):

                date_range = st.sidebar.date_input(
                    "Select Date Range",
                    value=(min_date.date(), max_date.date()),
                    min_value=min_date.date(),
                    max_value=max_date.date()
                )

                if isinstance(date_range, (tuple, list)):

                    if len(date_range) == 2:

                        start_date, end_date = date_range

                        df = df[
                            (df["Order_Date"].dt.date >= start_date) &
                            (df["Order_Date"].dt.date <= end_date)
                        ].copy()

                elif date_range:

                    df = df[
                        df["Order_Date"].dt.date == date_range
                    ].copy()

                if "Sales" in df.columns:

                    st.sidebar.metric(
                        "Filtered Sales",
                        f"₹{df['Sales'].sum():,.0f}"
                    )


        # --------------------------------------------------
        # 8. DOWNLOAD FILTERED DATASET
        # --------------------------------------------------

        st.subheader("📥 Download Filtered Dataset")

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇️ Download CSV Dataset",
            data=csv_data,
            file_name="filtered_dataset.csv",
            mime="text/csv"
        )


        # --------------------------------------------------
        # 9. DATASET PREVIEW
        # --------------------------------------------------
                 # --------------------------------------------------
        # AUTOMATIC DATA CLEANING
        # --------------------------------------------------

        st.header("🧹 Automatic Data Cleaning")

        df = df.copy()

        original_rows = len(df)

        # Remove Duplicate Records
        df = df.drop_duplicates()

        duplicates_removed = original_rows - len(df)

        # Handle Missing Values
        for column in df.columns:

            if df[column].isnull().sum() > 0:

                if pd.api.types.is_numeric_dtype(df[column]):

                    df[column] = df[column].fillna(
                        df[column].median()
                    )

                elif pd.api.types.is_datetime64_any_dtype(df[column]):

                    mode_value = df[column].mode()

                    if not mode_value.empty:
                        df[column] = df[column].fillna(mode_value.iloc[0])

                else:

                    mode_value = df[column].mode()

                    if not mode_value.empty:
                        df[column] = df[column].fillna(mode_value.iloc[0])
                    else:
                        df[column] = df[column].fillna("Unknown")

        remaining_missing = int(df.isnull().sum().sum())

        st.success("Automatic Data Cleaning Completed!")

        clean_col1, clean_col2, clean_col3 = st.columns(3)

        clean_col1.metric(
            "Original Records",
            original_rows
        )

        clean_col2.metric(
            "Duplicates Removed",
            duplicates_removed
        )

        clean_col3.metric(
            "Remaining Missing Values",
            remaining_missing
        )

        cleaned_csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Cleaned Dataset",
            data=cleaned_csv,
            file_name="cleaned_dataset.csv",
            mime="text/csv"
        )
        st.header("📋 Dataset Preview")

        st.dataframe(
            df.head(10),
            use_container_width=True
        )
        # --------------------------------------------------
        # ADVANCED DATA ANALYSIS
        # --------------------------------------------------

        st.header("🔍 Advanced Data Analysis")

        with st.expander("View Detailed Data Analysis"):

            st.subheader("1. Missing Values")

            missing_values = df.isnull().sum()

            st.dataframe(
                missing_values.reset_index().rename(
                    columns={"index": "Column", 0: "Missing Values"}
                ),
                use_container_width=True
            )

            st.subheader("2. Duplicate Records")

            duplicate_count = df.duplicated().sum()

            st.metric(
                "Total Duplicate Records",
                int(duplicate_count)
            )

            st.subheader("3. Data Types")

            data_types = pd.DataFrame({
                "Column": df.columns,
                "Data Type": df.dtypes.astype(str).values
            })

            st.dataframe(
                data_types,
                use_container_width=True
            )

            st.subheader("4. Statistical Summary")

            st.dataframe(
                df.describe(include="all").transpose(),
                use_container_width=True
            )

            st.subheader("5. Unique Values")

            unique_values = pd.DataFrame({
                "Column": df.columns,
                "Unique Values": [
                    df[column].nunique()
                    for column in df.columns
                ]
            })

            st.dataframe(
                unique_values,
                use_container_width=True
            ) 

        # --------------------------------------------------
        # 10. PROFESSIONAL KPI DASHBOARD
        # --------------------------------------------------

        st.header("📊 Business Performance Overview")

        col1, col2, col3, col4 = st.columns(4)

        # Total Sales
        if "Sales" in df.columns:

            total_sales = df["Sales"].sum()

            col1.metric(
                "💰 Total Sales",
                f"₹{total_sales:,.0f}"
            )

        else:
            col1.metric("💰 Total Sales", "N/A")


        # Total Records
        col2.metric(
            "📦 Total Records",
            len(df)
        )


        # Average Sales
        if "Sales" in df.columns:

            avg_sales = df["Sales"].mean()

            col3.metric(
                "📈 Average Sales",
                f"₹{avg_sales:,.0f}"
            )

        else:
            col3.metric("📈 Average Sales", "N/A")


        # Best Selling Product
        if (
            "Product" in df.columns
            and "Quantity" in df.columns
            and not df.empty
        ):

            product_sales = df.groupby("Product")["Quantity"].sum()

            best_product = product_sales.idxmax()

            col4.metric(
                "🏆 Best Selling Product",
                best_product
            )

        else:
            col4.metric("🏆 Best Selling Product", "N/A")


        # Dataset Information
        st.subheader("📋 Dataset Information")

        info1, info2, info3 = st.columns(3)

        info1.metric("Total Rows", df.shape[0])

        info2.metric("Total Columns", df.shape[1])

        info3.metric(
            "Missing Values",
            int(df.isnull().sum().sum())
        )


        # --------------------------------------------------
        # 11. DATA VISUALIZATION
        # --------------------------------------------------

               # --------------------------------------------------
        # 11. DYNAMIC DATA VISUALIZATION
        # --------------------------------------------------
                # --------------------------------------------------
        # AI CHART RECOMMENDATIONS
        # --------------------------------------------------

        st.header("🤖 AI Chart Recommendations")

        st.write(
            "Get intelligent chart suggestions based on your dataset."
        )

        if st.button("Generate AI Chart Recommendations"):

            if client is None:

                st.error("Gemini API Key not found.")

            elif df.empty:

                st.warning("Dataset is empty.")

            else:

                try:

                    dataset_columns = df.dtypes.astype(str).to_dict()

                    sample_data = df.head(5).to_dict(orient="records")

                    chart_prompt = f"""
                    You are an expert Data Analyst.

                    Analyze this dataset structure:

                    Columns and Data Types:
                    {dataset_columns}

                    Sample Records:
                    {sample_data}

                    Recommend 4 suitable charts for this dataset.

                    For each chart explain:
                    1. Chart Name
                    2. Chart Type
                    3. X-Axis
                    4. Y-Axis
                    5. Business Purpose

                    Suggest only charts supported by the available columns.

                    Use simple professional English.
                    """

                    with st.spinner("AI is analysing your dataset..."):

                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=chart_prompt
                        )

                    if response.text:

                        st.success("AI Chart Recommendations Generated!")

                        st.markdown(response.text)

                    else:

                        st.warning("AI did not return recommendations.")

                except Exception as e:

                    st.error(
                        f"Chart Recommendation Error: {str(e)}"
                    ) 
        st.header("📊 Interactive Data Visualization")

        st.subheader("Create Your Own Chart")

        # Select Chart Type
        chart_type = st.selectbox(
            "Select Chart Type",
            ["Bar Chart", "Line Chart", "Area Chart", "Scatter Chart"]
        )

        # Select X and Y Axis
        col1, col2 = st.columns(2)

        with col1:
            x_axis = st.selectbox(
                "Select X-Axis",
                df.columns
            )

        with col2:
            numeric_columns = df.select_dtypes(
                include="number"
            ).columns.tolist()

            if numeric_columns:
                y_axis = st.selectbox(
                    "Select Y-Axis",
                    numeric_columns
                )
            else:
                y_axis = None

        # Generate Chart
        if y_axis:

            if chart_type == "Bar Chart":

                chart_data = df.groupby(x_axis)[y_axis].sum()

                st.bar_chart(chart_data)

            elif chart_type == "Line Chart":

                chart_data = df.groupby(x_axis)[y_axis].sum()

                st.line_chart(chart_data)

            elif chart_type == "Area Chart":

                chart_data = df.groupby(x_axis)[y_axis].sum()

                st.area_chart(chart_data)

            elif chart_type == "Scatter Chart":

                st.scatter_chart(
                    df,
                    x=x_axis,
                    y=y_axis
                )

        else:

            st.warning(
                "Your dataset does not contain numeric columns for Y-Axis."
            )  


        # --------------------------------------------------
        # 12. AI CHATBOT WITH CHAT HISTORY
                # --------------------------------------------------
        # 12. SMART AI CHATBOT
        # --------------------------------------------------

        st.header("🤖 Smart AI Data Analyst Chatbot")

        st.write(
            "Ask questions about your business dataset in natural language."
        )

        # Initialize Chat History
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display Chat History
        for message in st.session_state.messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat Input
        user_question = st.chat_input(
            "Ask about sales, products, cities or business performance..."
        )

        if user_question:

            st.session_state.messages.append({
                "role": "user",
                "content": user_question
            })

            with st.chat_message("user"):
                st.markdown(user_question)

            question = user_question.lower()

            result = None

            try:

                # 1. Total Sales
                if "total sales" in question:

                    if "Sales" in df.columns:
                        result = (
                            f"Total Sales: ₹{df['Sales'].sum():,.2f}"
                        )
                    else:
                        result = "Sales column is unavailable."

                # 2. Highest Sales City
                elif "highest sales city" in question or "top city" in question:

                    if "City" in df.columns and "Sales" in df.columns and not df.empty:

                        city_sales = df.groupby("City")["Sales"].sum()

                        result = (
                            f"Top City: {city_sales.idxmax()}\n"
                            f"Total Sales: ₹{city_sales.max():,.2f}"
                        )

                    else:
                        result = "City or Sales column is unavailable."

                # 3. Compare Two Cities
                elif "compare" in question and "City" in df.columns and "Sales" in df.columns:

                    matched_cities = [
                        city for city in df["City"].dropna().unique()
                        if str(city).lower() in question
                    ]

                    if len(matched_cities) >= 2:

                        comparison = df[
                            df["City"].isin(matched_cities)
                        ].groupby("City")["Sales"].sum()

                        result = (
                            "City Sales Comparison:\n\n"
                            + comparison.to_string()
                        )

                    else:
                        result = "Please mention two valid city names."

                # 4. Top 5 Products
                elif "top 5 products" in question or "top five products" in question:

                    if "Product" in df.columns and "Quantity" in df.columns:

                        top_products = (
                            df.groupby("Product")["Quantity"]
                            .sum()
                            .nlargest(5)
                        )

                        result = (
                            "Top 5 Products by Quantity:\n\n"
                            + top_products.to_string()
                        )

                    else:
                        result = "Product or Quantity column is unavailable."

                # 5. Best Performing Month
                elif "best month" in question or "best performing month" in question:

                    if "Order_Date" in df.columns and "Sales" in df.columns:

                        monthly_sales = df.groupby(
                            df["Order_Date"].dt.month
                        )["Sales"].sum()

                        if not monthly_sales.empty:

                            best_month = monthly_sales.idxmax()

                            month_name = pd.Timestamp(
                                month=int(best_month),
                                day=1,
                                year=2026
                            ).strftime("%B")

                            result = (
                                f"Best Performing Month: {month_name}\n"
                                f"Sales: ₹{monthly_sales.max():,.2f}"
                            )

                        else:
                            result = "Monthly sales data is unavailable."

                    else:
                        result = "Order_Date or Sales column is unavailable."

                # 6. Average Sales
                elif "average sales" in question:

                    if "Sales" in df.columns and not df.empty:

                        result = (
                            f"Average Sales: ₹{df['Sales'].mean():,.2f}"
                        )

                    else:
                        result = "Sales data is unavailable."

                # 7. Highest Revenue Category
                elif "highest revenue category" in question:

                    if "Category" in df.columns and "Sales" in df.columns:

                        category_sales = df.groupby("Category")["Sales"].sum()

                        result = (
                            f"Top Category: {category_sales.idxmax()}\n"
                            f"Revenue: ₹{category_sales.max():,.2f}"
                        )

                    else:
                        result = "Category or Sales column is unavailable."

                # 8. Total Records
                elif "total orders" in question or "total records" in question:

                    result = f"Total Records: {len(df)}"

                # 9. Business Growth Suggestions
                elif "growth" in question or "recommendation" in question:

                    if "Sales" in df.columns and "City" in df.columns:

                        city_sales = df.groupby("City")["Sales"].sum()

                        result = f"""
                        Business Performance Summary:

                        Total Sales: ₹{df['Sales'].sum():,.2f}

                        Average Sales: ₹{df['Sales'].mean():,.2f}

                        Top City: {city_sales.idxmax()}

                        Lowest Sales City: {city_sales.idxmin()}

                        Total Records: {len(df)}
                        """

                    else:
                        result = "Required business columns are unavailable."

                else:

                    result = (
                        "I could not identify this question yet. "
                        "Try asking about total sales, top city, "
                        "compare cities, top 5 products, best month, "
                        "average sales or business growth."
                    )

                # Gemini Explanation
                if client and result:

                    prompt = f"""
                    You are a professional Business Data Analyst.

                    User Question:
                    {user_question}

                    Actual Pandas Analysis:
                    {result}

                    Explain the result in simple professional English.

                    Give useful business insights where appropriate.

                    Never change or invent numerical values.
                    Use only the provided analysis.
                    """

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                    if response.text:
                        answer = response.text
                    else:
                        answer = result

                else:
                    answer = result

            except Exception as e:

                answer = f"Analysis Error: {str(e)}"

            # Save Assistant Response
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            with st.chat_message("assistant"):
                st.markdown(answer)

        # Clear Chat History
        if st.button("Clear Chat History"):

            st.session_state.messages = []

            st.rerun() 


        # --------------------------------------------------
        # 13. PDF BUSINESS REPORT
        # --------------------------------------------------

        st.header("📄 Download Business Report")

        if st.button("Generate PDF Report"):

            if (
                all(
                    col in df.columns
                    for col in ["Sales", "City", "Category"]
                )
                and not df.empty
            ):

                total_sales = df["Sales"].sum()
                average_sales = df["Sales"].mean()
                total_records = len(df)

                city_sales = df.groupby("City")["Sales"].sum()
                category_sales = df.groupby("Category")["Sales"].sum()

                top_city = city_sales.idxmax()
                top_category = category_sales.idxmax()

                pdf_path = "business_report.pdf"

                pdf = canvas.Canvas(
                    pdf_path,
                    pagesize=letter
                )

                width, height = letter

                y = height - inch

                pdf.setFont("Helvetica-Bold", 20)

                pdf.drawString(
                    50,
                    y,
                    "AI Data Analyst - Business Report"
                )

                y -= 50

                pdf.setFont("Helvetica-Bold", 14)

                pdf.drawString(
                    50,
                    y,
                    "Business Performance Summary"
                )

                y -= 35

                pdf.setFont("Helvetica", 11)

                report_data = [
                    f"Total Sales: Rs. {total_sales:,.2f}",
                    f"Average Sales: Rs. {average_sales:,.2f}",
                    f"Total Records: {total_records}",
                    f"Top Performing City: {top_city}",
                    f"Top Performing Category: {top_category}"
                ]

                for item in report_data:

                    pdf.drawString(50, y, item)

                    y -= 25

                y -= 20

                pdf.setFont("Helvetica-Bold", 13)

                pdf.drawString(
                    50,
                    y,
                    "City Wise Sales"
                )

                y -= 25

                pdf.setFont("Helvetica", 10)

                for city, sales in city_sales.items():

                    if y < 60:

                        pdf.showPage()

                        y = height - inch

                        pdf.setFont("Helvetica", 10)

                    pdf.drawString(
                        50,
                        y,
                        f"{city}: Rs. {sales:,.2f}"
                    )

                    y -= 20

                y -= 20

                if y < 100:

                    pdf.showPage()

                    y = height - inch

                pdf.setFont("Helvetica-Bold", 13)

                pdf.drawString(
                    50,
                    y,
                    "Category Wise Sales"
                )

                y -= 25

                pdf.setFont("Helvetica", 10)

                for category, sales in category_sales.items():

                    if y < 60:

                        pdf.showPage()

                        y = height - inch

                        pdf.setFont("Helvetica", 10)

                    pdf.drawString(
                        50,
                        y,
                        f"{category}: Rs. {sales:,.2f}"
                    )

                    y -= 20

                pdf.save()

                with open(pdf_path, "rb") as file:

                    st.download_button(
                        label="⬇️ Download PDF Report",
                        data=file,
                        file_name="AI_Data_Analyst_Report.pdf",
                        mime="application/pdf"
                    )

                st.success(
                    "PDF Report Generated Successfully!"
                )

            else:

                st.warning(
                    "Dataset must contain Sales, City and Category columns "
                    "and must not be empty."
                )


        # --------------------------------------------------
        # 14. AI POWERED BUSINESS INSIGHTS
        # --------------------------------------------------
        

        st.header("💡 AI-Powered Business Insights")

        if st.button("Generate Business Insights"):

            if client is None:

                st.error(
                    "Gemini API Key not found. Please check your .env file."
                )

            elif not all(
                column in df.columns
                for column in ["Sales", "City", "Category"]
            ):

                st.error(
                    "Business Insights requires Sales, City and Category columns."
                )

            elif df.empty:

                st.warning(
                    "No data available. Please change your filters."
                )

            else:

                try:

                    total_sales = df["Sales"].sum()
                    average_sales = df["Sales"].mean()
                    total_records = len(df)

                    city_sales = df.groupby("City")["Sales"].sum()
                    category_sales = df.groupby("Category")["Sales"].sum()

                    top_city = city_sales.idxmax()
                    lowest_city = city_sales.idxmin()

                    top_category = category_sales.idxmax()
                    lowest_category = category_sales.idxmin()

                    business_summary = f"""
                    Total Sales: {total_sales:,.2f}
                    Average Sales: {average_sales:,.2f}
                    Total Records: {total_records}

                    Top City: {top_city}
                    Lowest Sales City: {lowest_city}

                    Top Category: {top_category}
                    Lowest Revenue Category: {lowest_category}

                    City Wise Sales:
                    {city_sales.to_dict()}

                    Category Wise Sales:
                    {category_sales.to_dict()}
                    """

                    prompt = f"""
                    You are a Senior Business Data Analyst.

                    Analyze the following business dataset:

                    {business_summary}

                    Generate a professional Business Recommendation Report.

                    Include these sections:

                    1. Overall Business Performance
                    2. Top Performing City
                    3. Low Performing City
                    4. Category Performance
                    5. Business Growth Opportunities
                    6. Actionable Recommendations

                    IMPORTANT RULES:

                    - Use only the provided dataset information.
                    - Never invent or change numerical values.
                    - Clearly mention when information is insufficient.
                    - Do not assume reasons not supported by data.
                    - Use simple professional English.
                    """

                    with st.spinner("AI is analyzing your business data..."):

                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )

                    if response.text:

                        st.success(
                            "Business Recommendations Generated Successfully!"
                        )

                        st.markdown(response.text)

                    else:

                        st.warning(
                            "AI did not return a response. Please try again."
                        )

                except Exception as e:

                    st.error(
                        f"Error generating business insights: {str(e)}"
                    )


    except Exception as e:

        st.error(
            f"Error processing dataset: {str(e)}"
        )

else:

    st.info(
        "Please upload a CSV or Excel dataset to get started."
    )
     

        