# 🚖 Real-Time Taxi Ride Analytics Pipeline — AWS

A serverless, event-driven data pipeline that processes live taxi ride events
across 5 Tamil Nadu cities in real time using AWS cloud services.

Built in 2 days | Cost: ₹0 (AWS Free Tier)

---

## 📌 Project Overview

This project simulates a real-world taxi app backend where ride events
(ride_start, ride_end, ride_cancelled) are continuously generated and
processed through a cloud pipeline — detecting surge pricing, tracking
active rides, storing data in a lake, and visualizing city-level analytics.

---

## 🏗️ Architecture
Python Producer
↓
Amazon SQS (taxi-ride-queue)
↓
AWS Lambda (enrich + process)
↙         ↘
DynamoDB      S3 Data Lake
(active rides) (ride history)
↓
AWS Glue
(catalog schema)
↓
Amazon Athena
(SQL analytics)
↓
Python Dashboard
(matplotlib charts)

SNS Email Alerts (surge detection)
CloudWatch (error monitoring)
IAM (least-privilege security)
---

## ⚙️ AWS Services Used

| Service | Purpose |
|---|---|
| Amazon SQS | Real-time ride event streaming |
| AWS Lambda | Event processing & enrichment |
| Amazon DynamoDB | Live active ride tracking |
| Amazon S3 | Data lake for ride history |
| AWS Glue | Schema catalog & ETL |
| Amazon Athena | SQL queries on S3 data |
| Amazon SNS | Surge pricing email alerts |
| Amazon CloudWatch | Pipeline error monitoring |
| AWS IAM | Least-privilege security |

---

## 🚀 Features

- ✅ Simulates 1 ride event every 0.8 seconds across 5 cities
- ✅ Auto-enriches events with fare category (budget / mid / premium)
- ✅ Detects surge pricing (≥ 2x multiplier + ₹400 fare) and fires email alert
- ✅ Tracks active rides in DynamoDB in real time
- ✅ Stores all ride history in S3 as JSON files
- ✅ Runs SQL analytics via Athena (no database server needed)
- ✅ Generates 6-chart analytics dashboard using Python + Matplotlib
- ✅ CloudWatch alarm fires if Lambda throws errors
- ✅ Entire stack costs ₹0 on AWS Free Tier

---

## 📊 Analytics Dashboard

![Taxi Analytics Dashboard](taxi_dashboard.png)

### Charts included:
- 📊 Total revenue by city
- 🚗 Total rides by city
- 🥧 Revenue by fare category (budget / mid / premium)
- 🔺 Average surge multiplier by city
- 🍩 Event type distribution (start / end / cancelled)
- 🏆 Top 10 drivers by revenue

---

## 📁 Project Structure
---

## 🛠️ How to Run

### Prerequisites
- AWS account (Free Tier)
- Python 3.12+
- AWS CLI configured (`aws configure`)

### Install dependencies
```bash
pip install boto3 faker pandas matplotlib
```

### Step 1 — Set up AWS services
1. Create SQS queue: `taxi-ride-queue`
2. Create DynamoDB table: `active-rides` (partition key: `rideId`)
3. Create S3 bucket: `taxi-datalake-yourname`
4. Create SNS topic: `surge-alerts` with email subscription
5. Deploy Lambda function with SQS trigger
6. Run Glue Crawler on S3 bucket
7. Set up Athena with `taxi_db` database

### Step 2 — Run the producer
```bash
python producer/ride_producer.py
```

### Step 3 — Generate dashboard
```bash
python athena_queries/dashboard.py
```

---

## 📝 Sample Athena Queries

```sql
-- Revenue by city
SELECT city,
       COUNT(*) AS total_rides,
       ROUND(SUM(fare), 2) AS total_revenue
FROM taxi_db.rides
WHERE eventtype = 'ride_end'
GROUP BY city
ORDER BY total_revenue DESC;

-- Surge activity
SELECT city,
       ROUND(AVG(surgemultiplier), 2) AS avg_surge,
       COUNT(*) AS surge_rides
FROM taxi_db.rides
WHERE surgemultiplier >= 1.5
GROUP BY city
ORDER BY avg_surge DESC;

-- Top 10 drivers
SELECT driverid,
       COUNT(*) AS rides,
       ROUND(SUM(fare), 2) AS revenue
FROM taxi_db.rides
GROUP BY driverid
ORDER BY revenue DESC
LIMIT 10;
```

---

## 💡 Key Learnings

- Event-driven architecture using SQS + Lambda
- Serverless compute — no servers to manage
- Data lake design with S3 + Glue + Athena
- IAM least-privilege security best practices
- Real-time alerting with SNS
- SQL analytics on raw files without a database

---

## 💰 Cost

| Service | Free Tier Limit | This Project |
|---|---|---|
| SQS | 1M requests/month | ~50K requests |
| Lambda | 1M invocations/month | ~5K invocations |
| DynamoDB | 25 GB storage | < 1 MB |
| S3 | 5 GB storage | < 10 MB |
| Athena | $5 per TB scanned | < 1 MB scanned |
| SNS | 1M publishes/month | < 100 publishes |

**Total cost: ₹0**

---

## 👨‍💻 Author

**Yogeshwari.S
- LinkedIn: [https://www.linkedin.com/in/yogeshwari-yogeshwari-400a7a298]
- GitHub: [https://github.com/yogeshwari2923-debug/taxi-app-analytics]

--