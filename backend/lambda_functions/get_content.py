import json
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ContentMetadata')

def lambda_handler(event, context):
    try:
        # Get content_id from path
        content_id = event.get('pathParameters', {}).get('id') or event.get('content_id')

        if not content_id:
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'status': 'error', 'error': 'content_id required'})
            }

        # Scan for content (since we don't have GSI)
        response = table.scan(
            FilterExpression='content_id = :id',
            ExpressionAttributeValues={':id': content_id}
        )

        items = response.get('Items', [])
        if not items:
            return {
                'statusCode': 404,
                'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'status': 'error', 'error': 'Content not found'})
            }

        item = items
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({
                'status': 'success',
                'content_id': item.get('content_id'),
                'content_type': item.get('content_type'),
                'topic': item.get('topic'),
                'style': item.get('style'),
                'length': item.get('length'),
                'content': item.get('content'),
                'preview': item.get('preview'),
                'word_count': item.get('word_count'),
                'created_at': item.get('created_at')
            })
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'status': 'error', 'error': str(e)})
        }
