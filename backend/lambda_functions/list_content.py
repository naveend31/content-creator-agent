import json
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ContentMetadata')

def lambda_handler(event, context):
    try:
        response = table.scan()
        items = response.get('Items', [])

        # Format items
        content = []
        for item in items:
            content.append({
                'content_id': item.get('content_id'),
                'content_type': item.get('content_type'),
                'topic': item.get('topic'),
                'style': item.get('style'),
                'length': item.get('length'),
                'preview': item.get('preview', ''),
                'word_count': item.get('word_count', 0),
                'created_at': item.get('created_at')
            })

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'status': 'success',
                'content': content,
                'count': len(content)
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
