# Full-Stack Serverless Resume & Visitor Counter on AWS

**Live Site:** https://jordansummerlin.com  
**GitHub Repository:** https://github.com/JL-Summer/2027-resume

A cloud-native, HTTPS-secured personal resume portfolio built on AWS serverless services—inspired by the **Cloud Resume Challenge**—featuring a live visitor counter backed by Python on AWS Lambda and Amazon DynamoDB, plus automated CloudWatch cost protection.

![Portfolio Preview](preview.png)

---

## Architecture Overview

    Visitor Browser (IPv4 / IPv6)
           │
           ├──► Amazon Route 53 (A & AAAA Alias Records)
           │          │
           │          ▼
           │    Amazon CloudFront (HTTPS / ACM TLS Certificate)
           │          │  [Origin Access Control (OAC)]
           │          ▼
           │    Amazon S3 (Private Bucket — Public Access Blocked)
           │
           └──► JavaScript Fetch (POST / CORS Restricted)
                      │
                      ▼
                AWS Lambda Function URL (Python 3.14, Concurrency Cap = 2)
                      │  [Least-Privilege IAM Policy: dynamodb:UpdateItem]
                      ▼
                Amazon DynamoDB (Atomic Counter: ResumeVisitorCounter)

    [FinOps & Abuse Guardrail]
    CloudWatch Metric Alarm (>1,000 Invocations / 5 min) ──► Amazon SNS ──► Circuit-Breaker Lambda (Sets Concurrency = 0)

---

## AWS Services & Security Controls Implemented

- **Amazon S3 (Private Origin):** Stores frontend assets (`index.html`, `script.js`, `resume.pdf`, `profile.jpg`) in `ap-northeast-1` (Tokyo) with **Block all public access** enabled and legacy S3 website hosting disabled.
- **Amazon CloudFront & Origin Access Control (OAC):** Delivers cached content globally over HTTPS, enforces HTTP-to-HTTPS redirection, and authenticates bucket requests cryptographically via OAC so S3 objects cannot be accessed directly.
- **AWS Certificate Manager (ACM) & Amazon Route 53:** Provisions a DNS-validated TLS certificate (`us-east-1`) and routes both root and `www` traffic via dual-stack IPv4 (`A`) and IPv6 (`AAAA`) Alias records.
- **AWS Lambda (Python) & Amazon DynamoDB:** Executes an atomic `ADD` update expression against an on-demand DynamoDB table (`ResumeVisitorCounter`) so concurrent visitors increment the counter accurately without race conditions.
- **IAM Least Privilege & CORS Hardening:**
  - Lambda's execution role is scoped strictly to `dynamodb:UpdateItem` on the single `ResumeVisitorCounter` table ARN.
  - Lambda Function URL CORS rules restrict cross-origin `POST` requests exclusively to the portfolio's custom HTTPS origins.
- **Automated FinOps & Bot Circuit Breaker:** Configured **Reserved Concurrency (`2`)** on the visitor counter function alongside a **CloudWatch Metric Alarm** (`Invocations > 1,000` in 5 minutes) wired through **Amazon SNS** to a secondary kill-switch Lambda (`visitor_counter_killswitch.py`) that automatically throttles concurrency to `0` during abnormal traffic spikes.

---

## Repository Structure

| File                            | Description                                                                                             |
| :------------------------------ | :------------------------------------------------------------------------------------------------------ |
| `index.html`                    | Responsive single-page resume portfolio and project showcase                                            |
| `script.js`                     | Frontend JavaScript invoking the AWS Lambda Function URL via `fetch()`                                  |
| `lambda_function.py`            | Python backend handler performing atomic visitor count increments in DynamoDB                           |
| `visitor_counter_killswitch.py` | Automated FinOps kill-switch Lambda triggered by CloudWatch Alarm + SNS                                 |
| `.gitignore`                    | Excludes local-only personal assets (`profile.jpg`, `resume.pdf`, print templates) from version control |

---

## Key Takeaways & Troubleshooting Lessons

- **Cross-Region CloudFront Certificate Requirement:** ACM certificates attached to CloudFront must be provisioned in `us-east-1` even when S3, Lambda, and DynamoDB resources reside in `ap-northeast-1` (Tokyo).
- **OAC vs. S3 Website Endpoints:** Using the S3 REST API endpoint with Origin Access Control preserves end-to-end encryption and private bucket security compared to legacy public S3 static website endpoints.
- **Cache Invalidation Workflow:** Updating frontend assets in S3 requires creating a CloudFront invalidation (`/script.js` or `/*`) so edge locations serve updated code immediately.
