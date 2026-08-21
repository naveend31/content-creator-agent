import json
import boto3
from datetime import datetime
import uuid

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ContentMetadata')

def lambda_handler(event, context):
    try:
        # Parse request
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        else:
            body = event

        content_type = body.get('content_type', 'poem')
        topic = body.get('topic', 'nature')
        style = body.get('style', 'romantic')
        length = body.get('length', 'short')

        # Generate sample content
        sample_content = {
            'poem': f"A beautiful {style} poem about {topic}.

Roses are red,
Violets are blue,
This {topic} is {style},
And so are you!",
            'story': f"Once upon a time, there was a {style} story about {topic}.

It was a dark and stormy night when the adventure began. The hero set out on a quest to discover the secrets of {topic}. Along the way, they learned valuable lessons about life, love, and {topic}.",
            'blog': f"# The Ultimate Guide to {topic}

Welcome to our blog post about {topic}! In this {style} article, we'll explore everything you need to know.

## Introduction
{topic} is an important subject that affects many people. This {style} guide will help you understand it better.",
            'article': f"## {topic.title()}: A {style} Perspective

This article takes a {style} look at {topic}. We'll discuss various aspects and provide insights.

### Key Points
- {topic} is fascinating
- It has many applications
- Understanding it is valuable"
        }

        content = sample_content.get(content_type, f"A {style} {content_type} about {topic}")

        # Save to DynamoDB
        content_id = str(uuid.uuid4())
        timestamp = int(datetime.now().timestamp())

        item = {
            'user_id': 'test-user',
            'timestamp': timestamp,
            'content_id': content_id,
            'content_type': content_type,
            'topic': topic,
            'style': style,
            'length': length,
            'content': content,
            'preview': content[:100] + '...',
            'word_count': len(content.split()),
            'created_at': datetime.now().isoformat(),
            's3_url': f's3://content-creator-bucket-navee-2026/{content_id}.txt'
        }

        table.put_item(Item=item)

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'status': 'success',
                'content_id': content_id,
                'message': 'Content generated successfully!'
            })
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'status': 'error',
                'error': str(e)
            })
        }
