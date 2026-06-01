import json
import boto3
import urllib.request
import uuid

s3 = boto3.client('s3')

# CHANGE THIS to your exact S3 bucket name
BUCKET_NAME = 'my-qr-code-generator-bucket-2026' 

def lambda_handler(event, context):
    try:
        # Parse input text
        body = json.loads(event.get('body', '{}'))
        text_to_encode = body.get('text')
        
        if not text_to_encode:
            return {
                'statusCode': 400,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'OPTIONS,POST'
                },
                'body': json.dumps({'error': 'Missing "text" parameter.'})
            }
        
        # Safely encode the text for a URL query parameter
        encoded_text = urllib.parse.quote(text_to_encode)
        qr_api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={encoded_text}"
        
        # Download the QR code image into memory
        req = urllib.request.Request(qr_api_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            qr_image_data = response.read()
            
        # Generate a unique filename
        file_name = f"qrcode_{uuid.uuid4().hex}.png"
        
        # Upload directly to your S3 Bucket with DOWNLOAD forced
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=file_name,
            Body=qr_image_data,
            ContentType='image/png',
            ContentDisposition=f'attachment; filename="{file_name}"',  # <-- THIS FORCES THE DOWNLOAD WINOW
            ACL='public-read'
        )
        
        # Construct download link
        region = s3.meta.region_name
        file_url = f"https://{BUCKET_NAME}.s3.{region}.amazonaws.com/{file_name}"
        if region == 'us-east-1':
            file_url = f"https://{BUCKET_NAME}.s3.amazonaws.com/{file_name}"

        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'OPTIONS,POST'
            },
            'body': json.dumps({
                'message': 'QR Code generated successfully!',
                'download_url': file_url
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'OPTIONS,POST'
            },
            'body': json.dumps({'error': str(e)})
        }
