import boto3

lambda_client = boto3.client("lambda")

def lambda_handler(event, context):
    lambda_client.put_function_concurrency(
        FunctionName="resume-visitor-counter",
        ReservedConcurrentExecutions=0
    )
    return {"status": "Circuit breaker tripped: concurrency set to 0"}
