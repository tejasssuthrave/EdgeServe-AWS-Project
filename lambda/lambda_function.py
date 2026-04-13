import json
import pymysql
import os
from datetime import datetime

def get_db():
    return pymysql.connect(
        host=os.environ['DB_HOST'],
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASS'],
        database=os.environ['DB_NAME'],
        cursorclass=pymysql.cursors.DictCursor
    )

def lambda_handler(event, context):
    print("Event received:", json.dumps(event))

    if 'Records' in event and event['Records'][0].get('eventSource') == 'aws:s3':
        s3_key = event['Records'][0]['s3']['object']['key']
        try:
            conn = get_db()
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO distribution_records
                       (s3_key, published_at, cloudfront_url)
                       VALUES (%s, %s, %s)""",
                    (s3_key, datetime.now(),
                     f"https://d307py3qnfp29g.cloudfront.net/{s3_key}")
                )
                conn.commit()
            return {'statusCode': 200, 'body': json.dumps(f'Recorded {s3_key}')}
        except Exception as e:
            return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}
        finally:
            if 'conn' in locals():
                conn.close()

    path   = event.get('path', '')
    method = event.get('httpMethod', '')

    try:
        conn = get_db()

        if path == '/updateStatus' and method == 'POST':
            body   = json.loads(event.get('body') or '{}')
            job_id = body.get('job_id')
            status = body.get('status')
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE ingestion_jobs SET status=%s WHERE id=%s",
                    (status, job_id)
                )
                conn.commit()
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'message': f'Job {job_id} updated to {status}'})
            }

        elif path == '/getDistributionStatus' and method == 'GET':
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT i.id, i.filename, i.status, i.ingested_at,
                           d.cloudfront_url, d.published_at
                    FROM ingestion_jobs i
                    LEFT JOIN distribution_records d ON i.filename = d.s3_key
                    ORDER BY i.ingested_at DESC
                """)
                rows = cur.fetchall()
            for r in rows:
                for k, v in r.items():
                    if isinstance(v, datetime):
                        r[k] = str(v)
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps(rows)
            }

        else:
            return {'statusCode': 404, 'body': json.dumps({'message': 'Not found'})}

    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}
    finally:
        if 'conn' in locals():
            conn.close()
