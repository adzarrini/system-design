# Day 4: CDNs and Storage Types

**Week 1: Building blocks · ~75 min**

## Why it matters
Most of the bytes a system serves are files: images, video, backups and static assets. Knowing where to store them, and how to get them to users quickly, simplifies a lot of designs.

## Learn

### 1. Content Delivery Networks (CDNs)
- **What a CDN (Content Delivery Network) is:** servers in many locations ("edge" or "points of presence") that cache content close to users.
- **Benefits:**
  - Lower latency, because the data travels less distance.
  - Less load on your servers.
  - Protection against traffic spikes and DDoS (Distributed Denial of Service) attacks.
- **Pull CDN:**
  - **How:** on a miss, the edge fetches from your origin server, then caches the result.
  - **Pros:** easy to set up.
  - **Cons:** the first request in each region is slow.
- **Push CDN:**
  - **How:** you upload content to the CDN ahead of time.
  - **Good for:** large files that rarely change.
- **Cache control:**
  - **`Cache-Control: max-age`:** how long the edge keeps a copy.
  - **Versioned filenames** (`app.3f9a2c.js`): change the name when the file changes, so you never need to purge old copies.
  - **Purge APIs (Application Programming Interfaces):** force-remove copies when something must update right away.
- **Beyond static files:** CDNs can also cache API responses and run small amounts of code at the edge.

### 2. Storage types
| Type | What it is | Examples | Use for |
|---|---|---|---|
| **Block** | A raw disk attached to one machine | AWS (Amazon Web Services) EBS (Elastic Block Store), local SSD (Solid-State Drive) | Databases, OS (Operating System) disks |
| **File** | A shared filesystem with folders | AWS EFS (Elastic File System), NFS (Network File System) | Shared files across servers, legacy apps |
| **Object** | Files ("objects") in flat buckets, accessed over HTTP (Hypertext Transfer Protocol) | AWS S3 (Simple Storage Service), GCS (Google Cloud Storage) | Images, video, backups, logs, data lakes |

### 3. Object storage (S3) in depth
- **Durability:**
  - S3 is designed for 99.999999999% ("11 nines") durability.
  - It replicates data across multiple data centers.
- **Scalability:** effectively unlimited, with very high throughput.
- **Data model:**
  - You store an object under a `bucket` + `key`.
  - There are no real folders: `a/b/c.jpg` is just a key with slashes in it.
  - Objects are written whole. You can't edit part of one.
- **Consistency:** S3 now gives strong read-after-write consistency.
- **Storage classes:**
  - **Standard:** for frequently read data.
  - **Infrequent Access:** cheaper storage, but you pay per read.
  - **Glacier:** archival; retrieval takes minutes to hours.
  - Lifecycle rules can move objects between classes automatically.
- **Presigned URLs (Uniform Resource Locators):**
  - Your server signs a short-lived URL, and the client uploads or downloads directly to S3.
  - This keeps large files off your app servers. It's a very common design pattern.
- **Multipart upload:** splits large files into parts that upload in parallel and can be retried individually.

### 4. The standard pattern for user uploads
```
1. Client asks API: "I want to upload photo.jpg"
2. API creates a DB record (status=pending) and returns a presigned S3 URL
3. Client uploads directly to S3
4. S3 event → queue → worker makes thumbnails, scans, updates DB (status=ready)
5. Reads are served via CDN in front of S3
```
Store the **metadata** (owner, size, key, status) in a database and the **file itself** in object storage. Don't store large files in the database.

### 5. Backup and restore basics
- **RPO (recovery point objective):** how much data you can afford to lose. For example, hourly backups mean an RPO of one hour.
- **RTO (recovery time objective):** how fast you must be back up.
- **Backup types:**
  - **Full backups:** a complete copy each time.
  - **Incremental backups:** only what changed since the last backup.
- **Test your restores.** A backup you've never restored is a hope, not a backup.

## Your story
Prepare a short version of your S3 work: you wrote the Python/Pydantic S3 backup layer when Data Mask was extracted into its own service. Be ready for follow-ups:
- How were objects keyed?
- How did you handle large backups (multipart upload)?
- How did you validate data on restore? (Pydantic models are a good answer here.)
- What were the RPO and RTO?

## Exercise
1. Draw the user-upload pattern above, including the CDN for reads.
2. Estimate: 10M users each upload 2 photos a day at 2 MB (megabytes) each. How much new storage per day? Per year? *(40 TB [terabytes] a day; about 14.6 PB [petabytes] a year.)*
3. Write a paragraph: which storage class would you choose for photos older than one year that are rarely viewed, and what's the trade-off?

## Check yourself
<details><summary>Why use presigned URLs instead of uploading through your API servers?</summary>
Large uploads tie up app server bandwidth and connections. Presigned URLs let the client upload straight to S3, which scales without limit, while your API still controls who can upload what.
</details>

<details><summary>How do versioned filenames avoid CDN invalidation?</summary>
A changed file gets a new name (a new URL), so the old cached copy is never requested again. You can cache files forever with no purge.
</details>

<details><summary>Block vs object storage for a PostgreSQL database?</summary>
Block storage. Databases need low-latency random reads and writes to a disk; object storage is accessed over HTTP and works only with whole objects.
</details>

## Read more
- System Design Primer: "Content delivery network"
- AWS docs: "Uploading objects with presigned URLs"
