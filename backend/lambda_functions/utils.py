import json
import boto3
import os
from datetime import datetime

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

def get_dynamodb_table(table_name='ContentMetadata'):
    return dynamodb.Table(table_name)

def create_response(status_code, body, headers=None):
    default_headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*'
    }
    if headers:
        default_headers.update(headers)
    return {
        'statusCode': status_code,
        'headers': default_headers,
        'body': json.dumps(body)
    }

def create_error_response(status_code, error_message):
    return create_response(status_code, {
        'status': 'error',
        'error': error_message
    })

def create_success_response(data):
    return create_response(200, {
        'status': 'success',
        **data
    })

def validate_required_fields(data, required_fields):
    missing_fields = []
    for field in required_fields:
        if field not in data or not data[field]:
            missing_fields.append(field)
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    return True, None

def save_to_s3(bucket_name, key, content, content_type='text/plain'):
    try:
        s3.put_object(
            Bucket=bucket_name,
            Key=key,
            Body=content,
            ContentType=content_type
        )
        return True, f"s3://{bucket_name}/{key}"
    except Exception as e:
        return False, str(e)

def delete_from_s3(bucket_name, key):
    try:
        s3.delete_object(Bucket=bucket_name, Key=key)
        return True, "Deleted from S3"
    except Exception as e:
        return False, str(e)

def save_to_dynamodb(table, item):
    try:
        table.put_item(Item=item)
        return True, "Saved to DynamoDB"
    except Exception as e:
        return False, str(e)

def delete_from_dynamodb(table, key):
    try:
        table.delete_item(Key=key)
        return True, "Deleted from DynamoDB"
    except Exception as e:
        return False, str(e)

def format_content_item(item):
    return {
        'content_id': item.get('content_id'),
        'content_type': item.get('content_type'),
        'topic': item.get('topic'),
        'style': item.get('style'),
        'length': item.get('length'),
        'preview': item.get('preview', '')[:100],
        'word_count': item.get('word_count', 0),
        'created_at': item.get('created_at'),
        's3_url': item.get('s3_url')
    }

def log_event(event_type, message, details=None):
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'event_type': event_type,
        'message': message
    }
    if details:
        log_entry['details'] = details
    print(json.dumps(log_entry))

def get_env_variable(var_name, default_value=None):
    value = os.environ.get(var_name)
    if not value and default_value is None:
        raise ValueError(f"Environment variable {var_name} not set")
    return value or default_value
