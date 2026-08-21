import json
import boto3
import requests
import os
import uuid
from datetime import datetime

# Initialize AWS clients
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ContentMetadata')

# Hugging Face API (FREE!)
HF_API_KEY = os.environ.get('HF_API_KEY')
HF_API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"

def generate_content_hf(prompt):
    '''Generate content using Hugging Face (COMPLETELY FREE)'''
    headers = {"Authorization": f"Bearer {HF_API_KEY}"}

    try:
        response = requests.post(
            HF_API_URL,
            headers=headers,
            json={
                "inputs": prompt,
                "parameters": {
                    "max_length": 500,
                    "temperature": 0.7
                }
            },
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result.get('generated_text', 'No content generated')
            return str(result)
        else:
            raise Exception(f"HF API Error: {response.status_code} - {response.text}")
    except Exception as e:
        raise Exception(f"Error calling Hugging Face API: {str(e)}")

def lambda_handler(event, context):
    '''Main Lambda handler function'''
    try:
        # Parse request
        body = json.loads(event.get('body', '{}'))

        content_type = body.get('content_type', 'poem')
        topic = body.get('topic', 'nature')
        style = body.get('style', 'romantic')
        length = body.get('length', 'medium')

        # Validate inputs
        if not topic or len(topic) < 2:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Topic is required and must be at least 2 characters'})
            }

        # Create prompt for AI
        prompt = f"Write a {content_type} about {topic} in a {style} style. Length: {length}. Make it creative and unique."

        print(f"Generating content with prompt: {prompt}")

        # Generate content using Hugging Face (FREE!)
        content = generate_content_hf(prompt)

        # Generate unique IDs
        content_id = str(uuid.uuid4())
        timestamp = int(datetime.now().timestamp())

        # Save to S3
        bucket_name = os.environ.get('BUCKET_NAME', 'content-creator-bucket')
        s3_key = f"content/{content_type}/{datetime.now().strftime('%Y-%m-%d')}/{content_id}.txt"

        try:
            s3.put_object(
                Bucket=bucket_name,
                Key=s3_key,
                Body=content,
                ContentType='text/plain'
            )
            print(f"Saved to S3: s3://{bucket_name}/{s3_key}")
        except Exception as e:
            print(f"Warning: Could not save to S3: {str(e)}")

        # Save metadata to DynamoDB
        try:
            table.put_item(Item={
                'user_id': 'demo-user',
                'timestamp': timestamp,
                'content_id': content_id,
                'content_type': content_type,
                'topic': topic,
                'style': style,
                'length': length,
                's3_url': f"s3://{bucket_name}/{s3_key}",
                'preview': content[:200] if len(content) > 200 else content,
                'word_count': len(content.split()),
                'created_at': datetime.now().isoformat()
            })
            print(f"Saved metadata to DynamoDB")
        except Exception as e:
            print(f"Warning: Could not save to DynamoDB: {str(e)}")

        # Return success response
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'content_id': content_id,
                'content': content,
                's3_url': f"s3://{bucket_name}/{s3_key}",
                'timestamp': datetime.now().isoformat(),
                'status': 'success',
                'cost': '$0.00 (COMPLETELY FREE!)',
                'metadata': {
                    'content_type': content_type,
                    'topic': topic,
                    'style': style,
                    'length': length,
                    'word_count': len(content.split())
                }
            })
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': str(e),
                'status': 'error'
            })
        }
