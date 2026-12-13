# Day 20: Observability and Security

**Week 3: Distributed systems patterns · ~2 hours (weekend)**

## Why it matters
Designs often end with "how would you know it's working?" and "how do you keep it secure?". Mentioning monitoring and security without being asked is a strong senior signal. You've used Splunk and Grafana on call, so you have real examples to draw on.

## Part A: Observability

### 1. The three pillars
- **Metrics:**
  - **What:** numbers over time (request rate, error rate, latency percentiles, CPU [Central Processing Unit], queue lag).
  - **Pros:** cheap to store; good for dashboards and alerts.
  - **Tools:** Prometheus + **Grafana**, Datadog.
- **Logs:**
  - **What:** detailed event records.
  - **Best practice:** structured JSON (JavaScript Object Notation) with a request ID (identifier), so you can search and connect related lines.
  - **Pros:** great for debugging specific requests.
  - **Cons:** expensive at volume.
  - **Tools:** **Splunk**, ELK (Elasticsearch, Logstash, Kibana), Datadog Logs.
- **Traces:**
  - **What:** follow one request across services, as a tree of timed steps.
  - **Best for:** finding which service is slow.
  - **Tools:** OpenTelemetry, Jaeger, Zipkin.
- **How to tie them together:** pass a **correlation (trace) ID** through every service and include it in every log line.

### 2. What to measure
- **The four golden signals, from Google's SRE (Site Reliability Engineering) book:**
  - **Latency:** track p50 (50th percentile), p95 (95th percentile) and p99 (99th percentile), not averages, which hide slow requests.
  - **Traffic:** requests per second.
  - **Errors:** error rate.
  - **Saturation:** how full the service is (CPU, memory, queue depth, connection pools).
- **RED,** for services: Rate, Errors, Duration.
- **USE,** for resources: Utilization, Saturation, Errors.
- **Business metrics:** for example, payments succeeded per minute. These often catch problems that technical metrics miss.

### 3. SLIs, SLOs, SLAs and error budgets
- **SLI (Service Level Indicator):** what you measure. For example, the share of requests under 300 ms (milliseconds) that return successfully.
- **SLO (Service Level Objective):** your internal target. For example, 99.9% over 30 days.
- **SLA (Service Level Agreement):** a contract with customers, with penalties. It should be looser than the SLO.
- **Error budget:**
  - The amount of failure the SLO allows. 99.9% allows about 43 minutes of downtime a month.
  - If you've used it up, slow down feature releases and focus on reliability.

### 4. Alerting and on-call
- **Alert on symptoms users feel,** such as error rate or latency SLO burn, not on every CPU spike.
- **Every alert needs a clear action** and a link to a runbook (step-by-step instructions).
- **Avoid alert fatigue:** noisy alerts get ignored.
- **After incidents,** hold blameless postmortems that cover: timeline, root cause, impact, and action items.

### Your on-call story
Prepare one incident, using this structure:
1. **What alerted:** for example, an error-rate spike in Grafana.
2. **How you investigated:** for example, Splunk queries on the request IDs.
3. **Root cause.**
4. **Fix.**
5. **The follow-up that prevented it recurring.**

This works for both behavioral and system design rounds.

## Part B: Security

### 1. Authentication and authorization
- **Authentication (authN):** who you are.
  - **For users:** OAuth (Open Authorization) 2.0 / OpenID Connect, with sessions or JWTs (JSON Web Tokens).
  - **For services:** mTLS (mutual Transport Layer Security), or signed service tokens.
- **Authorization (authZ):** what you're allowed to do.
  - **RBAC (Role-Based Access Control):** permissions granted through roles (admin, viewer).
  - **ABAC (Attribute-Based Access Control):** permissions based on attributes (department, region, time).
  - Check permissions on **every** request, on the server.
- **JWT notes:**
  - **Pros:** stateless and fast to verify.
  - **Cons:** hard to revoke.
  - **Fix:** short expiry plus refresh tokens.

### 2. Protecting data
- **Encryption in transit:** TLS (Transport Layer Security) everywhere, including between internal services (mTLS).
- **Encryption at rest:** disk and database encryption.
  - Manage keys in a KMS (Key Management Service).
  - **Envelope encryption:** encrypt the data with a data key, then encrypt that key with a master key held in the KMS.
- **Secrets:** keep them in a vault (AWS [Amazon Web Services] Secrets Manager, HashiCorp Vault). Never in code or logs.
- **Handling PII (Personally Identifiable Information, personal data):**
  - **Collect less:** don't store what you don't need.
  - **Tokenize or mask** personal data so it isn't stored or shown in raw form. *This is your Data Mask background.*
  - **Keep it out of logs.**
  - **Control and record access:** restrict who can read it, and keep audit logs of every access.
- **Compliance:**
  - **GDPR (General Data Protection Regulation) / CCPA (California Consumer Privacy Act):** consent, the right to delete, data residency (where data is stored). *Your Privacy Center background.*
  - **PCI DSS (Payment Card Industry Data Security Standard):** card data.
  - **SOC 2 (System and Organization Controls 2):** security controls.

### 3. Common threats and defenses
| Threat | Defense |
|---|---|
| SQL (Structured Query Language) injection | Parameterized queries |
| XSS (Cross-Site Scripting) | Escape output, Content Security Policy |
| CSRF (Cross-Site Request Forgery) | SameSite cookies, CSRF tokens |
| DDoS (Distributed Denial of Service) | CDN/WAF (Content Delivery Network / Web Application Firewall), rate limiting, autoscaling |
| Credential stuffing | Rate limit logins, MFA (Multi-Factor Authentication), breached-password checks |
| Overly broad access | Least privilege, short-lived credentials |

### 4. Webhooks (relevant for Plaid and payments)
- **Sign each payload** with an HMAC (Hash-based Message Authentication Code).
- **Receivers verify the signature** and the timestamp, which prevents replayed requests.
- **Senders retry with backoff**, and receivers must be idempotent.

## Interview angle
Close each design with two short points:
1. **Monitoring:** "I'd watch p99 latency and error rate against SLOs, plus consumer lag on the queue, and alert on SLO burn."
2. **Security:** "PII is encrypted at rest and masked in logs; services authenticate with mTLS."

**This is where your privacy background stands out,** especially for fintech roles.

## Exercise
1. Define 3 SLIs and SLOs for a payments API (Application Programming Interface), and calculate the error budget for each.
2. Write a runbook outline for "Kafka consumer lag is growing."
3. Design authentication for: (a) a mobile app's users, (b) service-to-service calls, (c) a public API for third-party developers.
4. Write your on-call incident story (Part A) in about 150 words.

## Check yourself
<details><summary>Why alert on p99 latency instead of average?</summary>
Averages hide slow outliers. A few very slow requests can ruin the experience for many users while the average looks fine.
</details>

<details><summary>What's envelope encryption?</summary>
Data is encrypted with a data key, and the data key is encrypted with a master key held in a KMS. You can rotate or revoke master keys without re-encrypting all the data, and the master key never leaves the KMS.
</details>

## Read more
- Google SRE Book: Ch. 4 "Service Level Objectives" and Ch. 6 "Monitoring Distributed Systems" (free online)
- OWASP (Open Worldwide Application Security Project) Top 10
