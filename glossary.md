# Glossary

Every acronym used in the lessons: what it stands for, what it means, and the lesson where it first appears.
Each lesson also spells an acronym out in parentheses the first time it's used in that lesson.

| Acronym | Stands for | What it means | First seen |
|---|---|---|---|
| **A** | Address record | DNS record that maps a name to an IPv4 address. | Day 1 |
| **AAAA** | IPv6 address record ("quad-A") | DNS record that maps a name to an IPv6 address. Four A's because IPv6 addresses are four times as long. | Day 1 |
| **ABAC** | Attribute-Based Access Control | Permissions decided by attributes of the user, resource and context (department, time, region). | Day 20 |
| **ACH** | Automated Clearing House | The US network for bank-to-bank transfers such as direct deposit and bill pay. | Day 27 |
| **ACID** | Atomicity, Consistency, Isolation, Durability | The four guarantees of a database transaction. | Day 8 |
| **ACK** | Acknowledgment | A message confirming that something was received. | Day 1 |
| **ALB** | Application Load Balancer | AWS's Layer 7 (HTTP-aware) load balancer. | Day 2 |
| **AOF** | Append-Only File | Redis persistence mode that logs every write so data can be replayed after a restart. | Day 3 |
| **AP** | Available and Partition-tolerant | A CAP choice: keep answering during a network partition, even if data may be stale. | Day 12 |
| **API** | Application Programming Interface | A defined way for programs to talk to each other. | Day 1 |
| **APNs** | Apple Push Notification service | Apple's service for delivering push notifications to iPhones and Macs. | Day 26 |
| **ASCII** | American Standard Code for Information Interchange | A character encoding where each basic English character is 1 byte. | Day 6 |
| **AWS** | Amazon Web Services | Amazon's cloud platform. | Day 2 |
| **B2B** | Business-to-Business | Products sold to companies rather than individual consumers. | Day 11 |
| **CAN-SPAM** | Controlling the Assault of Non-Solicited Pornography And Marketing Act | US law for commercial email: honest headers, an unsubscribe link, and honoring opt-outs. | Day 26 |
| **CAP** | Consistency, Availability, Partition tolerance | Theorem: during a network partition, a distributed system must choose consistency or availability. | Day 12 |
| **CCPA** | California Consumer Privacy Act | California privacy law giving people rights over their personal data. | Day 20 |
| **CDC** | Change Data Capture | Streaming every database change to other systems (caches, search, warehouses). | Day 15 |
| **CDN** | Content Delivery Network | Servers around the world that cache content close to users. | Day 1 |
| **CNAME** | Canonical Name record | DNS record that makes one name an alias for another. | Day 1 |
| **CP** | Consistent and Partition-tolerant | A CAP choice: refuse some requests during a partition rather than return stale data. | Day 12 |
| **CPU** | Central Processing Unit | The processor that runs a computer's instructions. | Day 2 |
| **CQRS** | Command Query Responsibility Segregation | Using separate models for writes (commands) and reads (queries). | Day 18 |
| **CRDT** | Conflict-free Replicated Data Type | A data structure whose copies can be merged automatically without conflicts. | Day 10 |
| **CRM** | Customer Relationship Management | Software for tracking customers and sales, like Salesforce. | Day 11 |
| **CRUD** | Create, Read, Update, Delete | The four basic operations on stored data. | Day 5 |
| **CSRF** | Cross-Site Request Forgery | An attack that tricks a logged-in user's browser into sending an unwanted request. | Day 20 |
| **CSS** | Cascading Style Sheets | The language that styles web pages. | Day 1 |
| **DAU** | Daily Active Users | How many distinct users use a product each day. | Day 6 |
| **DB** | Database | A system for storing and querying data. | Day 6 |
| **DDIA** | Designing Data-Intensive Applications | Martin Kleppmann's book on data systems; the main reading for weeks 2–3. | Day 8 |
| **DDoS** | Distributed Denial of Service | An attack that floods a service with traffic from many machines. | Day 4 |
| **DLQ** | Dead-Letter Queue | A side queue for messages that keep failing, so they don't block the main queue. | Day 15 |
| **DM** | Direct Message | A private message between users. | Day 21 |
| **DNS** | Domain Name System | The internet's directory that turns names like example.com into IP addresses. | Day 1 |
| **EBS** | Elastic Block Store | AWS block storage: virtual disks attached to servers. | Day 4 |
| **EFS** | Elastic File System | AWS shared network file system. | Day 4 |
| **ELK** | Elasticsearch, Logstash, Kibana | A common log stack: store and search, ingest, visualize. | Day 20 |
| **FCM** | Firebase Cloud Messaging | Google's service for push notifications to Android (and other) devices. | Day 26 |
| **FIFO** | First In, First Out | Items leave in the order they arrived, like a line at a store. | Day 3 |
| **GCS** | Google Cloud Storage | Google's object storage, similar to S3. | Day 4 |
| **GDPR** | General Data Protection Regulation | EU privacy law covering consent, access, deletion and data residency. | Day 20 |
| **GPS** | Global Positioning System | Satellite system for location and precise time. | Day 19 |
| **gRPC** | Google Remote Procedure Call | A fast RPC framework using Protobuf over HTTP/2. Officially the name is now recursive ("gRPC Remote Procedure Calls"). | Day 5 |
| **HD** | High Definition | Video at 720p or 1080p resolution. | Day 6 |
| **HDD** | Hard Disk Drive | Spinning-disk storage; slower than an SSD, especially for random reads. | Day 6 |
| **HDFS** | Hadoop Distributed File System | A distributed file system; HBase stores its files on it. | Day 8 |
| **HMAC** | Hash-based Message Authentication Code | A signature made from a secret key and a hash, proving a message is authentic and unchanged. | Day 20 |
| **HTTP** | Hypertext Transfer Protocol | The request/response protocol of the web. | Day 1 |
| **HTTPS** | Hypertext Transfer Protocol Secure | HTTP encrypted with TLS. | Day 1 |
| **ID** | Identifier | A value that uniquely identifies something. | Day 5 |
| **IoT** | Internet of Things | Everyday devices connected to the internet (sensors, appliances). | Day 8 |
| **IP** | Internet Protocol | The protocol that addresses and routes packets between machines. | Day 1 |
| **IPv4** | Internet Protocol version 4 | 32-bit addresses like 192.168.0.1. | Day 1 |
| **IPv6** | Internet Protocol version 6 | 128-bit addresses like 2001:db8::1. | Day 1 |
| **ISP** | Internet Service Provider | The company that connects you to the internet. | Day 1 |
| **JS** | JavaScript | The programming language of web browsers. | Day 1 |
| **JSON** | JavaScript Object Notation | A text format for structured data: {"key": "value"}. | Day 2 |
| **JSONB** | JSON Binary | Postgres's binary JSON column type, which can be indexed. | Day 8 |
| **JWT** | JSON Web Token | A signed token carrying user claims, verifiable without a database lookup. | Day 2 |
| **KMS** | Key Management Service | A managed service that stores and uses encryption keys. | Day 20 |
| **KRaft** | Kafka Raft | Kafka's built-in Raft consensus, replacing ZooKeeper. | Day 19 |
| **L1** | Level 1 (cache) | The smallest, fastest CPU cache. | Day 6 |
| **L4** | Layer 4 | The transport layer (TCP/UDP) in the OSI networking model. | Day 2 |
| **L7** | Layer 7 | The application layer (HTTP) in the OSI networking model. | Day 2 |
| **LB** | Load Balancer | Spreads requests across servers. | Day 2 |
| **LFU** | Least Frequently Used | Cache eviction that removes the item used least often. | Day 3 |
| **LLM** | Large Language Model | An AI model trained on large amounts of text, like Claude. | Day 17 |
| **LRU** | Least Recently Used | Cache eviction that removes the item unused for the longest time. | Day 3 |
| **LSM** | Log-Structured Merge (tree) | Storage engine that appends writes in memory and merges sorted files on disk. | Day 9 |
| **LWW** | Last-Write-Wins | Conflict rule that keeps the write with the latest timestamp. | Day 10 |
| **MDN** | Mozilla Developer Network | Mozilla's web documentation (MDN Web Docs). | Day 1 |
| **MFA** | Multi-Factor Authentication | Login that needs two or more proofs (password plus a code). | Day 20 |
| **mTLS** | mutual Transport Layer Security | TLS where both sides present certificates, so each proves its identity. | Day 18 |
| **MX** | Mail Exchange record | DNS record naming a domain's mail servers. | Day 1 |
| **NAT** | Network Address Translation | Lets many devices share one public IP address. | Day 23 |
| **NFS** | Network File System | A protocol for sharing files over a network. | Day 4 |
| **NLB** | Network Load Balancer | AWS's Layer 4 load balancer. | Day 2 |
| **NoSQL** | Not Only SQL | Databases that don't use the relational table model (key-value, document, wide-column, graph). | Day 8 |
| **NS** | Name Server record | DNS record naming the servers authoritative for a domain. | Day 1 |
| **NSF** | Non-Sufficient Funds | A payment that bounces because the account doesn't have enough money. | Day 27 |
| **NTP** | Network Time Protocol | Keeps computer clocks roughly in sync. | Day 19 |
| **NX** | Not eXists | Redis SET option: only set the key if it doesn't already exist. | Day 19 |
| **OAuth** | Open Authorization | Standard for letting apps access an account without sharing the password. | Day 5 |
| **OLTP** | Online Transaction Processing | Workloads of many small, fast reads and writes (orders, payments). | Day 9 |
| **OS** | Operating System | macOS, Linux, Windows and so on. | Day 1 |
| **OSI** | Open Systems Interconnection (model) | The 7-layer reference model for networking. | Related term |
| **OWASP** | Open Worldwide Application Security Project | Nonprofit known for the OWASP Top 10 web security risks. | Day 20 |
| **p50** | 50th percentile | The median: half of requests are faster than this. | Day 20 |
| **p95** | 95th percentile | 95% of requests are faster than this. | Day 20 |
| **p99** | 99th percentile | 99% of requests are faster than this; shows slow outliers. | Day 16 |
| **PACELC** | Partition: Availability or Consistency; Else: Latency or Consistency | Extends CAP: even without a partition, you trade latency against consistency. | Day 12 |
| **PCI** | Payment Card Industry | The card industry's security standards body. | Day 27 |
| **PCI DSS** | Payment Card Industry Data Security Standard | Security rules for any system that handles card numbers. | Day 20 |
| **PII** | Personally Identifiable Information | Data that can identify a person: name, email, SSN, address. | Day 20 |
| **PK** | Primary Key | The column(s) that uniquely identify each row. | Day 7 |
| **PSP** | Payment Service Provider | A company that processes card and bank payments (Stripe, Adyen). | Day 27 |
| **PX** | Pexpire (expire in milliseconds) | Redis SET option: the key expires after this many milliseconds. | Day 19 |
| **QPS** | Queries Per Second | Request rate; the main sizing number in estimates. | Day 6 |
| **QUIC** | Quick UDP Internet Connections | Transport protocol over UDP that HTTP/3 runs on. The name is now officially just "QUIC". | Day 1 |
| **RAM** | Random Access Memory | A computer's main working memory. | Day 2 |
| **RBAC** | Role-Based Access Control | Permissions granted through roles (admin, viewer). | Day 20 |
| **RDB** | Redis Database (file) | Redis's point-in-time snapshot file. | Day 3 |
| **RED** | Rate, Errors, Duration | Three metrics to watch for every service. | Day 20 |
| **REST** | Representational State Transfer | API style using resources (URLs) and HTTP methods. | Day 5 |
| **RPC** | Remote Procedure Call | Calling a function on another machine as if it were local. | Related term |
| **RPO** | Recovery Point Objective | How much data you can afford to lose, measured in time. | Day 4 |
| **RPS** | Requests Per Second | Request rate; same idea as QPS. | Day 2 |
| **RTO** | Recovery Time Objective | How quickly you must be back up after a failure. | Day 4 |
| **S3** | Simple Storage Service | AWS object storage. | Day 2 |
| **SaaS** | Software as a Service | Software delivered over the internet by subscription. | Day 11 |
| **SLA** | Service Level Agreement | A contract with customers about reliability, with penalties. | Day 20 |
| **SLI** | Service Level Indicator | A measured number, e.g. the share of requests under 300 ms. | Day 20 |
| **SLO** | Service Level Objective | An internal target for an SLI, e.g. 99.9% over 30 days. | Day 20 |
| **SMS** | Short Message Service | Text messages. | Day 26 |
| **SNS** | Simple Notification Service | AWS pub/sub messaging. | Day 15 |
| **SOC 2** | System and Organization Controls 2 | An audit report on a company's security controls. | Day 20 |
| **SQL** | Structured Query Language | The query language of relational databases. | Day 8 |
| **SQS** | Simple Queue Service | AWS message queue. | Day 15 |
| **SRE** | Site Reliability Engineering | Google's approach to running reliable production systems. | Day 20 |
| **SSD** | Solid-State Drive | Flash storage; much faster than spinning disks. | Day 4 |
| **SSTable** | Sorted String Table | An immutable, sorted file of key-value pairs written by LSM-tree databases. | Day 9 |
| **SYN** | Synchronize | The first TCP handshake message, asking to open a connection. | Day 1 |
| **SYN-ACK** | Synchronize-Acknowledge | The server's reply in the TCP handshake. | Related term |
| **TCP** | Transmission Control Protocol | Reliable, ordered transport protocol used by HTTP and databases. | Day 1 |
| **TCPA** | Telephone Consumer Protection Act | US law restricting marketing calls and texts without consent. | Day 26 |
| **TLS** | Transport Layer Security | Encryption for network connections (the S in HTTPS). | Day 1 |
| **TPS** | Transactions Per Second | Rate of transactions, common in payments. | Day 27 |
| **TTL** | Time To Live | How long something stays valid before it expires. | Day 1 |
| **UDP** | User Datagram Protocol | Fast, connectionless transport with no delivery guarantees. | Day 1 |
| **ULID** | Universally Unique Lexicographically Sortable Identifier | A unique ID that sorts by creation time. | Day 17 |
| **URL** | Uniform Resource Locator | A web address. | Day 1 |
| **USE** | Utilization, Saturation, Errors | Three metrics to watch for every resource (CPU, disk, pools). | Day 20 |
| **UUID** | Universally Unique Identifier | A 128-bit ID that can be generated anywhere without coordination. | Day 6 |
| **UUIDv4** | Universally Unique Identifier, version 4 | A fully random UUID. | Day 17 |
| **UUIDv7** | Universally Unique Identifier, version 7 | A UUID that starts with a timestamp, so it sorts by time. | Day 17 |
| **WAF** | Web Application Firewall | Filters malicious HTTP traffic before it reaches your app. | Day 20 |
| **WAL** | Write-Ahead Log | A log written before changing data, so changes survive crashes. | Day 9 |
| **XSS** | Cross-Site Scripting | An attack that injects malicious scripts into pages other users view. | Day 20 |
| **ZAB** | ZooKeeper Atomic Broadcast | ZooKeeper's consensus protocol. | Day 19 |

## Units

| Unit | Stands for | What it means |
|---|---|---|
| **ns** | nanosecond | One billionth of a second. |
| **µs** | microsecond | One millionth of a second (1,000 ns). |
| **ms** | millisecond | One thousandth of a second (1,000 µs). |
| **KB** | kilobyte | About a thousand bytes (2¹⁰ = 1,024). |
| **MB** | megabyte | About a million bytes. |
| **GB** | gigabyte | About a billion bytes. |
| **TB** | terabyte | About a trillion bytes. |
| **PB** | petabyte | About a thousand terabytes. |
