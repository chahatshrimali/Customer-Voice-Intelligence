# Customer Voice Intelligence

### NLP-Based Customer Feedback Analysis | Python • SQL • Power BI

An end-to-end data analytics project that transforms Amazon Electronics customer reviews into actionable business insights using Python, NLP-based sentiment analysis, aspect identification, MySQL, and Power BI.

## 1. Project Overview

Customer reviews contain valuable information about product quality, customer satisfaction, and recurring problems. However, extracting meaningful insights from thousands of unstructured reviews manually is time-consuming.

This project analyses 30,000 Amazon Electronics reviews to understand customer sentiment, identify frequently discussed product aspects, and discover recurring customer complaints.

The project follows an end-to-end analytics workflow:

- Data extraction and preprocessing using Python
- Sentiment classification using VADER
- Keyword-based aspect identification
- Data storage and analysis using MySQL
- Interactive business intelligence dashboards using Power BI

## 2. Project Objectives

- Analyse customer feedback at scale.
- Classify reviews as Positive, Negative, or Neutral.
- Examine the relationship between product ratings and text sentiment.
- Identify frequently discussed product aspects.
- Discover recurring customer pain points.
- Compare verified and non-verified purchase feedback.
- Convert analytical findings into actionable business insights.

## 3. Technology Stack

| Technology | Application |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data cleaning and manipulation |
| VADER | Rule-based sentiment analysis |
| MySQL | Data storage and SQL analysis |
| Power BI | Interactive dashboards |
| VS Code | Development environment |
| Git & GitHub | Version control |

## 4. Dataset

**Source:** [Amazon Reviews 2023 – McAuley Lab](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023)

**Category:** Electronics  
**Original dataset coverage:** May 1996 – September 2023  
**Source dataset:** Electronics customer reviews in JSONL format  
**Project sample size:** 30,000 reviews

### Sampling Method

The project uses reservoir sampling to select 30,000 reviews from the first 100,000 valid records.

A fixed random seed (42) ensures reproducibility. Each record within the scanned portion has an equal chance of selection. However, the sample may not represent the entire Electronics dataset.

**Important:** The sample's exact review-date range should be calculated from the sampled records; it may differ from the full dataset's coverage.

## 5. Data Processing

The original sample contained 30,000 records.

| Data cleaning step | Records |
|---|---:|
| Original records | 30,000 |
| Duplicate records removed | 8 |
| Missing/empty review texts removed | 9 |
| **Final cleaned records** | **29,983** |

Additional preprocessing included:

- Rating validation
- Review text normalization
- Whitespace cleaning
- Review-length calculation
- Preparation of text for sentiment analysis

## 6. Sentiment Analysis

VADER (Valence Aware Dictionary and sEntiment Reasoner) was used to calculate sentiment scores from the combined review title and review text.

### Classification thresholds

| Compound score | Classification |
|---|---|
| >= 0.05 | Positive |
| <= -0.05 | Negative |
| Between -0.05 and 0.05 | Neutral |

### Overall Sentiment Results

| Sentiment | Reviews | Percentage |
|---|---:|---:|
| Positive | 25,174 | 83.96% |
| Negative | 3,306 | 11.03% |
| Neutral | 1,503 | 5.01% |
| **Total** | **29,983** | **100%** |

### Rating vs. Sentiment Analysis

An interesting finding was that customer star ratings and text sentiment did not always agree.

| Rating | Total Reviews | VADER Negative | VADER Positive |
|---|---:|---:|---:|
| 1 star | 2,372 | 1,305 | 786 |
| 2 stars | 1,278 | 591 | 581 |
| 3 stars | 2,115 | 569 | 1,369 |
| 4 stars | 4,537 | 329 | 4,019 |
| 5 stars | 19,681 | 512 | 18,419 |

**Key observation:** VADER classified 786 one-star reviews as Positive, representing approximately 33.14% of all one-star reviews. This illustrates why star ratings and text-based sentiment should be analysed separately.

## 7. Aspect-Based Customer Feedback Analysis

A keyword-based approach was implemented to identify product aspects mentioned in customer reviews.

### Aspects analysed

1. Battery
2. Camera
3. Display
4. Performance
5. Sound
6. Build Quality
7. Price
8. Delivery
9. Customer Support
10. Heating

### Aspect Analysis Results

| Aspect | Total Mentions | Negative Mentions | Negative Rate |
|---|---:|---:|---:|
| Price | 4,471 | 297 | 6.64% |
| Sound | 3,273 | 288 | 8.80% |
| Battery | 2,977 | 349 | 11.72% |
| Display | 2,159 | 240 | 11.12% |
| Camera | 1,842 | 183 | 9.93% |
| Delivery | 1,047 | 102 | 9.74% |
| Customer Support | 1,003 | 197 | 19.64% |
| Build Quality | 760 | 122 | 16.05% |
| Performance | 611 | 60 | 9.82% |
| Heating | 91 | 12 | 13.19% |

### Key Business Findings

- **Customer Support:** Highest negative feedback rate at 19.64%, approximately 1.78 times the overall negative sentiment baseline of 11.03%.
- **Battery:** Highest negative feedback volume, with 349 negative mentions.
- **Price:** Most frequently discussed aspect, with 4,471 mentions.
- **Build Quality:** Elevated negative feedback rate of 16.05%.

### Aspect Coverage and Interpretation

- Total cleaned reviews: 29,983.
- Reviews with at least one identified aspect: 12,729 (approximately 42.46%).
- Reviews without an identified aspect: 17,254.
- Total aspect mentions: 18,234.

**Methodological caveat:** Aspect identification is keyword-based. The sentiment attached to an aspect mention is the overall VADER sentiment of its review, not independently calculated aspect-level sentiment. Therefore, these figures indicate patterns in reviews mentioning each aspect and should not be interpreted as ground-truth aspect sentiment.

Heating has only 91 mentions. Its 13.19% negative rate is based on a relatively small number of observations and should be interpreted cautiously.

## 8. SQL Analysis

The processed review and aspect datasets were imported into MySQL.

SQL was used to investigate:

- Overall sentiment distribution
- Rating-wise sentiment distribution
- Product-wise negative feedback
- Verified versus non-verified purchase feedback
- Aspect-wise negative feedback rates
- Most frequently mentioned aspects
- Most helpful negative customer reviews

### Verified Purchase Comparison

| Purchase Type | Total Reviews | Negative Reviews | Negative Rate |
|---|---:|---:|---:|
| Verified | 23,798 | 2,832 | 11.90% |
| Non-verified | 6,185 | 474 | 7.66% |

Verified purchases showed a higher negative review rate in this sample. This is an observed association, not evidence that verification causes negative feedback.

### Example SQL Query

```sql
SELECT
    aspects,
    COUNT(*) AS total_mentions,
    SUM(CASE
        WHEN sentiment = 'Negative' THEN 1
        ELSE 0
    END) AS negative_mentions,
    ROUND(
        100.0 * SUM(CASE
            WHEN sentiment = 'Negative' THEN 1
            ELSE 0
        END) / COUNT(*),
        2
    ) AS negative_rate
FROM customer_aspect_analysis
GROUP BY aspects
ORDER BY negative_rate DESC;
```

### SQL Files

| File | Purpose |
|---|---|
| `customer_reviews_analysis.sql` | Overall sentiment, rating, product and purchase analysis |
| `customer_voice_insights.sql` | Database and table validation |
| `customer_voice_intelligence.sql` | Aspect analysis and helpful negative reviews |

## 9. Power BI Dashboard

The Power BI report contains three interactive pages.

**Note:** The processed CSV files are not included in this repository. Generate the required datasets by running the Python scripts before importing the data into MySQL. Ensure the MySQL database is populated and the Power BI data source is configured before refreshing the report.

### Page 1 – Executive Overview

- Total reviews and average rating
- Positive, negative and neutral sentiment
- Customer rating distribution
- Negative feedback by customer aspect
- Customer sentiment trend over time
- Key customer insights

### Page 2 – Aspect Analytics

- Highest negative rate
- Highest negative feedback volume
- Total aspect mentions
- Reviews containing identified aspects
- Sentiment breakdown by aspect
- Key business insights

### Page 3 – Customer Reviews Explorer

- Sentiment filter
- Rating filter
- Verified purchase filter
- Reviews displayed KPI
- Detailed customer review table

## 10. Project Structure
```text
Customer-Voice-Intelligence/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── powerbi/
│   └── ai_customer_voice_intelligence_final.pbix
│
├── SQL/
│   ├── customer_reviews_analysis.sql
│   ├── customer_voice_insights.sql
│   └── customer_voice_intelligence.sql
│
├── src/
│   ├── sample_reviews.py
│   ├── clean_data.py
│   ├── explore_data.py
│   ├── sentiment_analysis.py
│   ├── pain_point_analysis.py
│   ├── create_dashboard_data.py
│   ├── negative_review_analysis.py
│   ├── import_to_mysql.py
│   └── import_aspects_to_mysql.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

## 11. Installation and Setup

### Prerequisites

- Python 3.10 or later
- MySQL Server and MySQL Workbench
- Power BI Desktop
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/chahatshrimali/customer-voice-intelligence.git
cd customer-voice-intelligence
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the environment

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source venv/bin/activate
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Download and prepare the dataset

Download the Electronics review file from the Amazon Reviews 2023 dataset source and place it in:

```text
data/raw/Electronics.jsonl.gz
```

### Step 6: Run the Python scripts

Run the scripts from the project root in the following order:

```bash
python src/sample_reviews.py
python src/explore_data.py
python src/clean_data.py
python src/sentiment_analysis.py
python src/pain_point_analysis.py
python src/create_dashboard_data.py
```

The `negative_review_analysis.py` script is an additional analysis script and can be run when its output is required.

### Step 7: Configure MySQL

1. Start your local MySQL Server.
2. Create the `customer_voice_intelligence` database.
3. Configure your local database credentials securely.
4. Import the processed review data:

```bash
python src/import_to_mysql.py
```

5. Import the aspect analysis data:

```bash
python src/import_aspects_to_mysql.py
```

6. Execute the SQL files using MySQL Workbench.

**Important:** The review import script recreates the `customer_reviews` table. The aspect import script truncates and reloads `customer_aspect_analysis`. Review these scripts before rerunning them.

### Step 8: Open the Power BI report

Open the `.pbix` file in the `powerbi/` directory.

Configure the MySQL connection and credentials in Power BI if required, then refresh the data.

## 12. Limitations

- VADER is a lexicon- and rule-based sentiment analysis tool, not a machine-learning model trained specifically on Amazon Electronics reviews.
- Keyword-based aspect identification may miss relevant mentions or identify some mentions incorrectly.
- Aspect sentiment is inherited from the overall review sentiment.
- Only approximately 42.46% of cleaned reviews matched at least one of the ten predefined aspects.
- The 30,000-record sample is not a random sample and may not represent the entire Electronics dataset.
- Results describe observed patterns and associations, not causal relationships.

## 13. Future Improvements

- Implement transformer-based sentiment classification.
- Improve aspect extraction using advanced NLP techniques.
- Develop true aspect-level sentiment analysis.
- Introduce topic modelling to discover emerging customer complaints.
- Build automated customer feedback monitoring.
- Develop predictive models for customer satisfaction and product issues.

## 14. Author

CHAHAT SHRIMALI

- GitHub: [chahatshrimali](https://github.com/chahatshrimali)
- LinkedIn: [Chahat Shrimali](https://www.linkedin.com/in/chahat-shrimali)
- Email: chahatshrimali2004@gmail.com

---

**If you find this project useful, consider giving the repository a star!**