import boto3, json, random, time, uuid
from datetime import datetime

sqs = boto3.client('sqs', region_name='ap-south-1')
QUEUE_URL = 'https://sqs.ap-south-1.amazonaws.com/785823254924/taxi-ride-queue'

CITIES = ['Chennai', 'Coimbatore', 'Erode', 'Salem', 'Madurai']
EVENT_TYPES = ['ride_start', 'ride_end', 'ride_cancelled']

def make_event():
    return {
        "rideId":          str(uuid.uuid4()),
        "eventType":       random.choice(EVENT_TYPES),
        "city":            random.choice(CITIES),
        "driverID":        f"driver_{random.randint(100, 999)}",
        "passengerID":     f"pass_{random.randint(1000, 9999)}",
        "fare":            round(random.uniform(40, 800), 2),
        "distanceKm":      round(random.uniform(1, 30), 1),
        "surgeMultiplier": round(random.uniform(1.0, 2.5), 1),
        "timestamp":       datetime.utcnow().isoformat()
    }

print("Sending taxi ride events to SQS... Ctrl+C to stop.")
while True:
    event = make_event()
    sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(event)
    )
    print(f"Sent: {event['eventType']} | {event['city']} | ₹{event['fare']}")
    time.sleep(0.8)