# EdgeServe — Secure Content Ingestion & Distribution Platform

![AWS](https://img.shields.io/badge/AWS-Cloud-orange) ![Linux](https://img.shields.io/badge/Linux-EC2-yellow) ![Python](https://img.shields.io/badge/Python-3.9-blue) ![MySQL](https://img.shields.io/badge/MySQL-8.0-blue)

## Overview

EdgeServe is a Linux-driven content ingestion and processing pipeline integrated with AWS distribution and metadata services, deployed inside a fully isolated VPC. Raw data is ingested securely via FTP, processed and validated on Linux, and only approved output is published to AWS for distribution.

---

## Architecture Diagram
<img width="1536" height="1024" alt="EdgeServe AWS architecture overview" src="https://github.com/user-attachments/assets/53fa8c33-9ece-4196-b161-bf716a0a238d" />

---

## VPC Layout

| Subnet | CIDR | Purpose |
|---|---|---|
| Public-Subnet | 10.0.1.0/24 | ALB, Bastion, NAT Gateway |
| Private-App-Subnet | 10.0.2.0/24 | EC2, ASG, Lambda |
| Private-DB-Subnet | 10.0.3.0/24 | RDS MySQL |

---

## AWS Services Used

| Service | Configuration |
|---|---|
| EC2 | Amazon Linux 2, Private-App-Subnet, no public IP |
| S3 | edgeserve-processed-output-tejas, versioning on, Glacier after 90 days |
| IAM | IngestionGroup, ProcessingGroup, AdminGroup + EC2/Lambda roles |
| RDS | MySQL 8.0, edgeserve_db, Private-DB-Subnet, not public |
| ALB | Internet-facing, Public-Subnet, HTTP port 80 |
| ASG | Min 2 / Max 5, scale at CPU > 60% for 5 mins |
| CloudFront | d307py3qnfp29g.cloudfront.net, signed URLs, OAC |
| VPC | EdgeServeVPC, 10.0.0.0/16, IGW + NAT |
| Lambda | EdgeServe-StatusFunction, Python 3.9, VPC-attached |
| API Gateway | EdgeServe-API, Regional, stage: prod |

---
---

## Linux Configuration

### Users and Groups

| User | Group | Role |
|---|---|---|
| ingest1, ingest2 | ingestion_ops | FTP upload only |
| proc1, proc2 | processing_ops | Processing + NFS read |
| admin1 | platform_admin | Full access + LUKS mount |

### Password Policy
- Expiry: 30 days
- Minimum length: 10 characters
- Must include uppercase, numeric, special character

### Directory Structure

| Directory | Purpose | Owner |
|---|---|---|
| /home/ftp | FTP upload entry | ingest1:ingestion_ops |
| /ingest_raw | Raw ingested data | admin1:platform_admin |
| /processing_queue | Pending validation | proc1:processing_ops |
| /processed_output | Approved output (LVM) | proc1:processing_ops |
| /archive_locked | Encrypted archive (LUKS) | admin1:platform_admin |
| /system_logs | Pipeline logs | root |

### Storage
- LVM: `/processed_output` — 5GB initial, expand to 10GB when > 80%
- LUKS: `/archive_locked` — encrypted, admin1 only, files read-only

### FTP
- Software: vsftpd with TLS
- Chroot: users locked to /home/ftp
- Allowed users: ingest1, ingest2 only

### NFS
- Export: `/processed_output`
- Access: processing_ops group read-only
- Denied: ingestion_ops group

---

## Security Groups

| Security Group | Inbound Rules |
|---|---|
| SG-ALB | HTTP 80 from 0.0.0.0/0 |
| SG-Bastion | SSH 22 from admin IP only |
| SG-EC2 | HTTP 80 from SG-ALB, SSH 22 from SG-Bastion |
| SG-RDS | MySQL 3306 from SG-EC2 only |

---

## IAM Configuration

| Group | S3 Access | Users |
|---|---|---|
| IngestionGroup | None | ingest1, ingest2 |
| ProcessingGroup | Read-only | proc1, proc2 |
| AdminGroup | Full access | admin1 |

Roles:
- `EdgeServe-EC2-Role` — attached to EC2, allows S3 full access
- `EdgeServe-Lambda-Role` — attached to Lambda, allows S3 + RDS + VPC

---

## API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | /getDistributionStatus | Fetch all distribution records from RDS |
| POST | /updateStatus | Update ingestion job status in RDS |

### Test GET
```bash
curl https://dlv4ch55fa.execute-api.us-west-1.amazonaws.com/prod/getDistributionStatus
```

### Test POST
```bash
curl -X POST \
  https://dlv4ch55fa.execute-api.us-west-1.amazonaws.com/prod/updateStatus \
  -H "Content-Type: application/json" \
  -d '{"job_id": 1, "status": "published"}'
```

---

## CloudFront Signed URL

```bash
aws cloudfront sign \
  --url "https://d307py3qnfp29g.cloudfront.net/test.tar.gz" \
  --key-pair-id "K371XOFBPR1ATZ" \
  --private-key "file:///home/ec2-user/cloudfront_private.pem" \
  --date-less-than "2026-12-31T00:00:00Z"
```

---

## Cron Schedule

```bash
*/10 * * * *  /usr/local/bin/move_to_raw.sh
0    * * * *  /usr/local/bin/move_to_queue.sh
0    * * * *  /usr/local/bin/validate.sh
0   23 * * *  /usr/local/bin/sync_s3.sh
0    0 * * 0  /usr/local/bin/archive.sh
```

---

## RDS Schema

```sql
CREATE TABLE ingestion_jobs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  filename VARCHAR(255) NOT NULL,
  ingested_at DATETIME DEFAULT NOW(),
  status VARCHAR(50)
);

CREATE TABLE processing_status (
  id INT AUTO_INCREMENT PRIMARY KEY,
  job_id INT,
  validated_at DATETIME DEFAULT NOW(),
  result VARCHAR(50),
  FOREIGN KEY (job_id) REFERENCES ingestion_jobs(id)
);

CREATE TABLE distribution_records (
  id INT AUTO_INCREMENT PRIMARY KEY,
  s3_key VARCHAR(255),
  published_at DATETIME DEFAULT NOW(),
  cloudfront_url TEXT
);
```

---

## Demo Checklist

- [ ] FTP upload into /home/ftp
- [ ] Automatic movement through pipeline directories
- [ ] File validation logic (.tar.gz only)
- [ ] Processed output published to S3
- [ ] CloudFront serving content via signed URL
- [ ] Metadata updated in RDS
- [ ] Storage expansion via LVM
- [ ] Encrypted archive mount (LUKS)
- [ ] Auto Scaling activity (CPU stress test)
- [ ] VPC proof — only ALB is public
- [ ] API Gateway endpoints working
- [ ] Lambda S3 trigger firing

---

## Project Info

- **Project**: Major Project — EdgeServe
- **Platform**: AWS (us-west-1)
- **Region**: US West (N. California)
- **Date**: April 2026
- **Student**: Tejas Suthrave
