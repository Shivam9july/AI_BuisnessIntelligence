

import google.generativeai as genai
import os


genai.configure(api_key="AIzaSyAjG8F3JsJP-3NTPkwHCR-_qEpu_yjuYms")

model = genai.GenerativeModel("gemini-2.5-flash")


def generate_llm_report(df, start_date, end_date):

    summary_stats = {
        "total_sales": float(df.sales_amount.sum()),
        "total_profit": float(df.profit.sum()),
        "orders": int(len(df)),
        "avg_order": float(df.sales_amount.mean())
    }

    by_region = df.groupby("region")["sales_amount"].sum().to_dict()
    by_product = df.groupby("product")["sales_amount"].sum().head(5).to_dict()
    by_channel = df.groupby("channel")["sales_amount"].sum().to_dict()

    prompt = f"""
You are a senior Business Intelligence analyst.

Generate a professional executive business report.

TIME RANGE: {start_date} to {end_date}

SUMMARY METRICS:
{summary_stats}

SALES BY REGION:
{by_region}

TOP PRODUCTS:
{by_product}

CHANNEL PERFORMANCE:
{by_channel}

Write:
- Executive Summary
- Key Insights
- Trends
- Risks
- Opportunities
- Actionable Recommendations

Style: executive, data-driven, structured.
Length: medium.
"""

    response = model.generate_content(prompt)
    return response.text
