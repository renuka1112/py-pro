"""
DynamoDB Configuration and Initialization
Handles connection to CaptureMoments_Data table
"""
import boto3
from botocore.exceptions import ClientError
import os

# Initialize DynamoDB resource
def init_dynamodb():
    """Initialize and return DynamoDB resource and table"""
    try:
        dynamodb = boto3.resource(
            'dynamodb',
            region_name=os.getenv('AWS_REGION', 'us-east-1')
        )
        table_name = os.getenv('DYNAMODB_TABLE_NAME', 'CaptureMoments_Data')
        table = dynamodb.Table(table_name)
        
        # Verify table exists by trying to get its description
        table.load()
        print(f"✓ Connected to DynamoDB table: {table_name}")
        return table
    except ClientError as e:
        print(f"✗ Error connecting to DynamoDB: {e}")
        raise

def create_table(dynamodb=None):
    """
    Create CaptureMoments_Data table if it doesn't exist
    Table Schema:
    - PK (Partition Key): USER#username or BOOKING#id
    - SK (Sort Key): metadata or timestamp
    """
    if dynamodb is None:
        dynamodb = boto3.resource(
            'dynamodb',
            region_name=os.getenv('AWS_REGION', 'us-east-1')
        )
    
    table_name = os.getenv('DYNAMODB_TABLE_NAME', 'CaptureMoments_Data')
    
    try:
        table = dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {'AttributeName': 'PK', 'KeyType': 'HASH'},      # Partition Key
                {'AttributeName': 'SK', 'KeyType': 'RANGE'}       # Sort Key
            ],
            AttributeDefinitions=[
                {'AttributeName': 'PK', 'AttributeType': 'S'},
                {'AttributeName': 'SK', 'AttributeType': 'S'}
            ],
            BillingMode='PAY_PER_REQUEST'  # On-demand pricing for flexibility
        )
        
        # Wait for table to be created
        table.meta.client.get_waiter('table_exists').wait(TableName=table_name)
        print(f"✓ Table {table_name} created successfully")
        return table
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print(f"✓ Table {table_name} already exists")
            return dynamodb.Table(table_name)
        else:
            print(f"✗ Error creating table: {e}")
            raise

# Get table instance
table = None

def get_table():
    """Get DynamoDB table instance (lazy initialization)"""
    global table
    if table is None:
        table = init_dynamodb()
    return table
