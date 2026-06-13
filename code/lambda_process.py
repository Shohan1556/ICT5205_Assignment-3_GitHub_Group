"""
lambda_process.py — news-process-function
ICT5205 Cloud Computing — Assignment 3
Group: Muhammad Zihadul Islam (240198), Sheikh Ehsanul Haque (240264),
       MD Sajjad Hossain Limon (250064), Abu Tawhid Shohan (240288)

Role: Triggered by SQS event source mapping (batch size 5).
      For each headline message: calls AWS Comprehend detect_sentiment,
      then writes the result to DynamoDB SentimentResults table.

Environment variables required:
  DYNAMODB_TABLE — DynamoDB table name (SentimentResults)
  SQS_QUEUE_URL  — URL of news-sentiment-queue (for reference)

Trigger: Amazon SQS — news-sentiment-queue
  Batch size: 5
  Visibility timeout: 70s (must exceed Lambda timeout of 60s)
"""

import json
import boto3
import os
from datetime import datetime, timezone

comprehend = boto3.client('comprehend', region_name='us-east-1')
dynamodb   = boto3.resource('dynamodb', region_name='us-east-1')


def lambda_handler(event, context):
    """
    Entry point. Processes each SQS record:
      1. Parse headline from SQS message body
      2. Call AWS Comprehend detect_sentiment
      3. Write result to DynamoDB
    """
    table_name = os.environ['DYNAMODB_TABLE']
    table      = dynamodb.Table(table_name)

    processed = 0
    errors    = 0

    for record in event['Records']:
        try:
            # SQS message body is a JSON string — parse it
            message  = json.loads(record['body'])
            topic    = message['topic']
            headline = message['headline']
            timestamp = message.get('timestamp',
                        datetime.now(timezone.utc).isoformat())
            source   = message.get('source', 'NewsDataset')

            # Call AWS Comprehend for sentiment analysis
            sentiment_response = comprehend.detect_sentiment(
                Text=headline,
                LanguageCode='en'
            )

            sentiment = sentiment_response['Sentiment']
            scores    = sentiment_response['SentimentScore']

            # DynamoDB does not accept raw floats — convert to strings
            sentiment_scores = {
                'Positive': str(round(scores['Positive'], 4)),
                'Negative': str(round(scores['Negative'], 4)),
                'Neutral':  str(round(scores['Neutral'],  4)),
                'Mixed':    str(round(scores['Mixed'],    4))
            }

            # Write result to DynamoDB
            table.put_item(Item={
                'topic':            topic,
                'timestamp':        timestamp,
                'headline':         headline,
                'sentiment':        sentiment,
                'sentiment_scores': sentiment_scores,
                'source':           source,
                'processed_at':     datetime.now(timezone.utc).isoformat()
            })

            print(f"Processed: '{headline[:60]}' -> {sentiment}")
            processed += 1

        except Exception as e:
            print(f"Error processing record: {str(e)}")
            print(f"Record body: {record.get('body', 'N/A')[:200]}")
            errors += 1

    print(f"Summary: {processed} processed, {errors} errors")

    return {
        'statusCode': 200,
        'body': json.dumps({
            'processed': processed,
            'errors':    errors
        })
    }
