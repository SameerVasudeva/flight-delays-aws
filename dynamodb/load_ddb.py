# Loads the scorecard items into the DynamoDB table flight_route_scorecard.
# Run in AWS CloudShell after load_dynamodb.py:
#   aws s3 cp s3://mis467-flights-ab-sv/curated/dynamodb_items/ items/ --recursive --exclude "*" --include "*.json"
#   python3 -u load_ddb.py
# Table: partition key route (String), sort key carrier_month (String), on-demand capacity.
# Safe to rerun: items with the same key are overwritten, not duplicated.

import boto3, json, glob
from decimal import Decimal

table = boto3.resource("dynamodb", region_name="us-east-1").Table("flight_route_scorecard")
count = 0
with table.batch_writer(overwrite_by_pkeys=["route", "carrier_month"]) as batch:
    for path in glob.glob("items/*.json"):
        for line in open(path):
            item = json.loads(line, parse_float=Decimal)
            item = {k: v for k, v in item.items() if v is not None}
            batch.put_item(Item=item)
            count += 1
            if count % 10000 == 0:
                print("written:", count)
print("TOTAL ITEMS WRITTEN:", count)
