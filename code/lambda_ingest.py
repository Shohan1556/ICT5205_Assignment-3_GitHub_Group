"""
lambda_ingest.py — news-ingest-function
ICT5205 Cloud Computing — Assignment 3
Group: Muhammad Zihadul Islam (240198), Sheikh Ehsanul Haque (240264),
       MD Sajjad Hossain Limon (250064), Abu Tawhid Shohan (240288)

Role: Receives topic from API Gateway POST /analyze, selects headlines,
      dispatches each as a JSON message to the SQS queue.

Environment variables required:
  SQS_QUEUE_URL  — URL of news-sentiment-queue
  NEWS_API_KEY   — API key (set to "demo" for dataset mode)
"""

import json
import boto3
import os
from datetime import datetime, timezone

sqs = boto3.client('sqs', region_name='us-east-1')

# Curated headline dataset (topic → headlines)
SAMPLE_HEADLINES = {
    "technology": [
        "AI models are transforming software development practices globally",
        "Cloud computing costs rise as demand for GPU instances surges",
        "Cybersecurity threats increase with new ransomware variants detected",
        "Tech layoffs continue as companies restructure for AI integration",
        "Open source software adoption grows in enterprise environments"
    ],
    "climate": [
        "Global temperatures hit record highs for third consecutive year",
        "Renewable energy investment surpasses fossil fuels for first time",
        "Extreme weather events cause billions in damage across Europe",
        "Carbon capture technology shows promising results in pilot programs",
        "Electric vehicle adoption accelerates as battery costs decline"
    ],
    "health": [
        "New cancer treatment shows 80 percent success rate in clinical trials",
        "Mental health crisis among young people worsens post pandemic",
        "AI diagnostic tools improve early disease detection rates significantly",
        "Global vaccination rates decline raising concerns about outbreaks",
        "Breakthrough in Alzheimer research offers hope for millions"
    ],
    "economy": [
        "Inflation eases but central banks maintain cautious interest rate stance",
        "Global supply chain disruptions ease as shipping costs normalize",
        "Unemployment reaches historic lows in several developed nations",
        "Housing market cools as mortgage rates remain elevated worldwide",
        "Emerging markets show strong growth despite global headwinds"
    ]
}


def get_headlines(topic):
    """Return 5 headlines for the given topic keyword."""
    topic_lower = topic.lower().strip()
    for key in SAMPLE_HEADLINES:
        if key in topic_lower or topic_lower in key:
            return SAMPLE_HEADLINES[key]
    # Fallback: mixed selection from all categories
    all_headlines = []
    for headlines in SAMPLE_HEADLINES.values():
        all_headlines.extend(headlines[:2])
    return all_headlines[:5]


def lambda_handler(event, context):
    """
    Entry point. Parses topic from API Gateway proxy event body,
    fetches headlines, sends each to SQS as a JSON message.
    """
    try:
        # Parse request body (API Gateway proxy integration)
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        elif isinstance(event.get('body'), dict):
            body = event['body']
        else:
            body = event

        topic = body.get('topic', 'technology')

        headlines = get_headlines(topic)
        queue_url = os.environ['SQS_QUEUE_URL']

        messages_sent = 0
        for headline in headlines:
            message = {
                'topic': topic,
                'headline': headline,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'source': 'NewsDataset'
            }
            sqs.send_message(
                QueueUrl=queue_url,
                MessageBody=json.dumps(message)
            )
            messages_sent += 1
            print(f"Queued: {headline[:60]}")

        print(f"Summary: {messages_sent} messages sent to SQS for topic '{topic}'")

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST,OPTIONS'
            },
            'body': json.dumps({
                'message': f'Successfully queued {messages_sent} headlines for topic: {topic}',
                'topic': topic,
                'headlines_queued': messages_sent
            })
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': str(e)})
        }
