# Fog Buddy 

Every winter, fog across North India quietly wrecks travel plans: delayed trains, slow highways, long waits on cold platforms. Fog Buddy is a small tool I built to answer one question before you leave home: **"How foggy will it be when I travel?"**

Pick a city, a date and an hour, and you get a simple traffic-light badge (GREEN, AMBER or RED), the forecast visibility, and a fog likelihood score out of 100.

**Try it live:** https://yujinihal.github.io/Fog_Buddy/

**Backend API (AWS Lambda):** https://pjs5qmjrgjkc7hm74tvlbhadxq0irtvm.lambda-url.ap-south-1.on.aws/

Example call (use a date within the next 3 days):
`https://pjs5qmjrgjkc7hm74tvlbhadxq0irtvm.lambda-url.ap-south-1.on.aws/?city=Lucknow&date=2026-12-21&hour=6`

Parameters: `city` (Indian city name), `date` (YYYY-MM-DD), `hour` (0-23, 24-hour clock).

## How it works

The backend is a Python function on **AWS Lambda**, exposed through a Function URL. When you press the button, the page calls it, and the function pulls hourly forecast data from Open-Meteo.

I didn't want to trust forecast visibility alone, because weather models often say "clear" when the air is actually ready to fog up. So the badge combines two signals:

1. **Visibility bands** that follow the way IMD classifies fog (dense, moderate, shallow).
2. **A fog likelihood score** I wrote from how radiation fog forms: how close the temperature is to the dew point, humidity, wind speed, the time of night, and whether the forecast itself flags fog.

The badge shows the more cautious of the two. The score weights are hand-set from fog physics, not trained on data, so please treat the result as a risk estimate and not an official forecast. For live conditions, check IMD or NTES before you travel.

The frontend is a single HTML page hosted on GitHub Pages.

## What didn't go to plan

I originally designed this around an AI agent (Strands Agents on Amazon Bedrock) that would understand a plain-English trip like "Delhi to Lucknow tomorrow at 6 AM" and give advice. My new AWS account got stuck in Bedrock's verification step during the hackathon window, so I shipped the Lambda backend and web page instead, and left the agent for next.

## What I'd build next

- The Bedrock agent, so you can describe a trip in plain language
- An ML model trained on historical weather to replace my hand-set score weights
- Health tips tailored to who's travelling (children, elderly, asthma)
- Best departure time using road traffic, and train-versus-road comparison
- Saved trips and alerts with DynamoDB

Built solo for the WeMakeDevs x AWS Winter Hacks.