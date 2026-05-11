# AI Business Intelligence

AI Business Intelligence is a Python-based business analytics dashboard that helps users explore sales data, monitor KPIs, visualize trends, and generate AI-powered executive reports.

The project uses Streamlit for the dashboard, MySQL for data storage, Pandas and Matplotlib for analysis and visualization, and Google Gemini AI for generating professional business reports.

## Features

- Interactive BI dashboard
- Sales, profit, average order, and units sold KPIs
- Region, product, channel, and date filters
- Revenue trend visualization
- Segment-wise sales analysis
- Stored AI insights display
- Searchable sales records
- Filtered CSV export
- Gemini-powered executive report generation
- MySQL database setup with demo sales data

## Tech Stack

- Python
- Streamlit
- MySQL
- Pandas
- Matplotlib
- Google Gemini AI
- Faker

## Project Structure

```text
AI Business Intelligence/
│
├── app.py                 # Main Streamlit dashboard
├── ai.py                  # Gemini AI report generation logic
├── create_ai_bi_db.py      # MySQL database and demo data setup
├── .env                  # Environment variables
└── README.md
Installation
Clone the repository:
bash

git clone https://github.com/your-username/ai-business-intelligence.git
cd ai-business-intelligence
Install required dependencies:
bash

pip install streamlit pandas matplotlib mysql-connector-python google-generativeai faker python-dotenv
Configure environment variables in .env:
env

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=ai_bi_reports
GEMINI_API_KEY=your_gemini_api_key
Database Setup
Run the database setup script:

bash

python create_ai_bi_db.py
This will create the MySQL database, required tables, and seed demo sales data.

Run the App
Start the Streamlit dashboard:

bash

streamlit run app.py
Then open the local URL shown in the terminal.

AI Report Generation
The AI Report Studio allows users to select a time range and generate a structured executive business report using Gemini AI.

Generated reports include:

Executive Summary
Key Insights
Trends
Risks
Opportunities
Actionable Recommendations
Security Note
Do not commit API keys, database passwords, or .env files to GitHub. Use environment variables to keep credentials secure.

Author
Shivam Maurya




