# Example lookup: American Airlines on DFW to Orlando, all 12 months
aws dynamodb query --table-name flight_route_scorecard \
  --key-condition-expression "route = :r AND begins_with(carrier_month, :a)" \
  --expression-attribute-values '{":r":{"S":"DFW-MCO"},":a":{"S":"AA#"}}'
