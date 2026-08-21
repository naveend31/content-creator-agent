import json
import boto3
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ContentMetadata')

def lambda_handler(event, context):
    try:
        response = table.scan()
        items = response.get('Items', [])
        items.sort(key=lambda x: x.get('timestamp', 0), reverse=True)

        content_list = []
        for item in items:
            content_list.append({
                'content_id': item.get('content_id'),
                'content_type': item.get('content_type'),
                'topic': item.get('topic'),
                'style': item.get('style'),
                'preview': item.get('preview', '')[:100],
                'word_count': item.get('word_count', 0),
                'created_at': item.get('created_at'),
                's3_url': item.get('s3_url')
            })

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'status': 'success',
                'total_count': len(content_list),
                'content': content_list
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
