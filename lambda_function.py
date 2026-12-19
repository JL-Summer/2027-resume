import json
import boto3
from decimal import Decimal

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("ResumeVisitorCounter")

def lambda_handler(event, context):
    response = table.update_item(
        Key={"id": "site_views"},
        UpdateExpression="ADD view_count :inc",
        ExpressionAttributeValues={":inc": Decimal(1)},
        ReturnValues="UPDATED_NEW"
    )
    
    views = int(response["Attributes"]["view_count"])
    
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps({"views": views})
    }
