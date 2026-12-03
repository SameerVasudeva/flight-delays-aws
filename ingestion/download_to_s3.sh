#!/bin/bash
# Downloads all 12 months of 2025 BTS on-time performance data
# and uploads each month's CSV straight to S3.
# We ran this in AWS CloudShell (us-east-1).

BUCKET=mis467-flights-ab-sv   # change to your bucket name

for m in $(seq 1 12); do
  f="On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_${m}.zip"
  echo "---- Month $m ----"
  curl -L -sS -o /tmp/$f "https://transtats.bts.gov/PREZIP/$f"

  # skip the month if the download is not a valid zip
  if ! unzip -tq /tmp/$f > /dev/null 2>&1; then
    echo "Month $m download failed, skipping"
    rm -f /tmp/$f
    continue
  fi

  unzip -o -q /tmp/$f -d /tmp/m$m
  aws s3 cp /tmp/m$m/*.csv s3://$BUCKET/raw/flights/2025_$(printf %02d $m).csv
  rm -rf /tmp/$f /tmp/m$m
done

echo "ALL DONE"
aws s3 ls s3://$BUCKET/raw/flights/ --human-readable
