# 📰 News Sentiment Analysis System

**ICT5205 Cloud Computing — Assignment 3**
Apex Australia Higher Education | June 2026

A fully serverless news sentiment analysis pipeline built on **Amazon Web Services (AWS)**. Users submit a topic through a browser dashboard, which triggers an automated cloud pipeline that fetches headlines, analyses sentiment using NLP, stores results in DynamoDB, and displays a live visualisation.

---

## 👥 Group Members

| Name | Student ID | Role |
|------|-----------|------|
| Muhammad Zihadul Islam | 240198 | Lambda 1 (Ingest), SQS Setup, Testing |
| Sheikh Ehsanul Haque | 240264 | Lambda 2 (Process), Comprehend, DynamoDB |
| MD Sajjad Hossain Limon | 250064 | Frontend Dashboard (S3), CloudWatch |
| Abu Tawhid Shohan | 240288 | IAM, API Gateway, Architecture, Report |

---

## 🌐 Live Application

| Resource | URL |
|----------|-----|
| **Dashboard** | http://news-sentiment-dashboard-240288.s3-website-us-east-1.amazonaws.com |
| **API Endpoint** | https://28v3322jfc.execute-api.us-east-1.amazonaws.com/prod/analyze |

---

## ☁️ AWS Architecture

![Architecture Diagram](images/22_Architecture_diagram.jpg)

---

## 🏗️ AWS Services Used (9 total)

| # | Service | Resource | Role |
|---|---------|----------|------|
| 1 | AWS IAM | `news-sentiment-role` | Lambda execution role |
| 2 | Amazon S3 | `news-sentiment-dashboard-240288` | Static frontend hosting |
| 3 | Amazon API Gateway | `news-sentiment-api` (prod) | REST POST /analyze endpoint |
| 4 | AWS Lambda | `news-ingest-function` | Receives topic, dispatches to SQS |
| 5 | Amazon SQS | `news-sentiment-queue` | Async message queue (batch 5) |
| 6 | AWS Lambda | `news-process-function` | Processes queue, calls Comprehend |
| 7 | AWS Comprehend | `detect_sentiment` API | NLP sentiment classification |
| 8 | Amazon DynamoDB | `SentimentResults` | Stores analysis results |
| 9 | Amazon CloudWatch | Auto-created log groups | Logs and metrics |

---

## 📁 Repository Structure

```
├── code/
│   ├── lambda_ingest.py          # Lambda 1 — topic ingestion + SQS dispatch
│   ├── lambda_process.py         # Lambda 2 — SQS consumer + Comprehend + DynamoDB
│   └── index.html                # Frontend dashboard (S3 static website)
├── deploy/
│   └── deployment_instructions.txt  # Full step-by-step AWS setup guide
├── images/
│   └── (22 screenshots + architecture diagram)
└── README.md
```

---

## 🔄 How It Works

```
User (Browser)
    │
    │  HTTP POST /analyze  {"topic": "technology"}
    ▼
Amazon API Gateway  (news-sentiment-api)
    │
    │  Lambda proxy invoke
    ▼
AWS Lambda 1  (news-ingest-function)
    │  Selects 5 headlines for topic
    │  send_message() × 5
    ▼
Amazon SQS  (news-sentiment-queue)
    │
    │  SQS trigger (batch size 5)
    ▼
AWS Lambda 2  (news-process-function)
    │  detect_sentiment() per headline
    ├──► AWS Comprehend  → POSITIVE / NEGATIVE / NEUTRAL / MIXED
    │
    │  put_item()
    ▼
Amazon DynamoDB  (SentimentResults)
    │
    └──► Amazon CloudWatch  (logs + metrics)
```

---

## ⚡ Performance (Test Results)

| Metric | Value |
|--------|-------|
| Headlines per request | 5 |
| DynamoDB items written | 5 |
| Average Lambda duration | 270 ms |
| Maximum Lambda duration | 305 ms |
| Memory used | 97 MB / 256 MB |
| Success rate | 100% (0 errors) |

---

## 🚀 Deployment

See [`deploy/deployment_instructions.txt`](deploy/deployment_instructions.txt) for the full step-by-step AWS Console setup guide.

**Key configuration:**
- Runtime: Python 3.12
- Region: us-east-1 (N. Virginia)
- SQS visibility timeout: **70s** (must exceed Lambda timeout of 60s)
- DynamoDB: On-demand capacity, PK: `topic`, SK: `timestamp`

---

## 📸 Screenshots

All 22 implementation screenshots are in the [`images/`](images/) folder, numbered and labelled:

- `01` – `02`: IAM role setup
- `03`: SQS queue
- `04`: DynamoDB table
- `05` – `08`: Lambda 1 setup and deployment
- `09` – `11`: Lambda 2 setup and deployment
- `12` – `13`: API Gateway
- `14` – `16`: S3 bucket and frontend
- `17` – `18`: Live dashboard
- `19`: DynamoDB results
- `20` – `21`: CloudWatch metrics and logs
- `22`: Architecture diagram

---

## 📚 References

1. S. C. Ivan, R. S. Gyorodi, and C. A. Gyorodi, "Sentiment Analysis Using Amazon Web Services and Microsoft Azure," *Big Data and Cognitive Computing*, vol. 8, no. 12, p. 166, Nov. 2024. doi: [10.3390/bdcc8120166](https://doi.org/10.3390/bdcc8120166)
2. A. T. Rajan, "Optimizing Serverless Function Orchestration for Complex Workflows in Cloud Platforms," *American Journal of Computing and Engineering*, vol. 7, no. 5, pp. 1–11, 2024. doi: [10.47672/ajce.2458](https://doi.org/10.47672/ajce.2458)
3. M. Sha, "A Cloud Based Sentiment Analysis through Logistic Regression in AWS Platform," *Computer Systems Science and Engineering*, vol. 45, no. 1, pp. 857–868, 2023. doi: [10.32604/csse.2023.031321](https://doi.org/10.32604/csse.2023.031321)
