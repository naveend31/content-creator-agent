import json
import boto3
import os

s3 = boto3.client('s3')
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
        s3_url = item.get('s3_url', '')

        if s3_url:
            try:
                bucket_name = os.environ.get('BUCKET_NAME', 'content-creator-bucket')
                s3_key = s3_url.replace(f's3://{bucket_name}/', '')
                s3.delete_object(Bucket=bucket_name, Key=s3_key)
                print(f"Deleted from S3: {s3_url}")
            except Exception as e:
                print(f"Warning: Could not delete from S3: {str(e)}")

        table.delete_item(
            Key={
                'user_id': item.get('user_id'),
                'timestamp': item.get('timestamp')
            }
        )

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'status': 'success',
                'message': f'Content {content_id} deleted successfully',
                'content_id': content_id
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
