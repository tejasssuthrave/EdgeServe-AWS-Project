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



## Project Structure
