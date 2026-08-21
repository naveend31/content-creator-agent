import json
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ContentMetadata')

def lambda_handler(event, context):
    try:
        # Get content_id
        content_id = event.get('pathParameters', {}).get('id') or event.get('content_id')

        if not content_id:
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'status': 'error', 'error': 'content_id required'})
            }

        # Find and delete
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
        table.delete_item(
            Key={
                'user_id': item['user_id'],
                'timestamp': item['timestamp']
            }
        )

        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'status': 'success', 'message': 'Content deleted'})
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'status': 'error', 'error': str(e)})
        }
