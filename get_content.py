import json
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ContentMetadata')

def lambda_handler(event, context):
    try:
        path_params = event.get('pathParameters', {})
        content_id = path_params.get('id') if path_params else None

        if not content_id:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'content_id is required'})
            }

        response = table.query(
            KeyConditionExpression='content_id = :id',
            ExpressionAttributeValues={
                ':id': content_id
            }
        )

        items = response.get('Items', [])

        if not items:
            return {
                'statusCode': 404,
                'body': json.dumps({'error': 'Content not found'})
            }

        item = items

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'status': 'success',
                'content_id': item.get('content_id'),
                'content_type': item.get('content_type'),
                'topic': item.get('topic'),
                'style': item.get('style'),
                'length': item.get('length'),
                'content': item.get('content', ''),
                'word_count': item.get('word_count', 0),
                'created_at': item.get('created_at'),
                's3_url': item.get('s3_url')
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
