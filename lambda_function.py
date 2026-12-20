import json
import urllib.request
import urllib.parse
from datetime import datetime, timedelta

def _get(url, params):
    full = url + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(full, timeout=10) as r:
        return json.loads(r.read())

def get_conditions(city, date, hour):
    geo = _get("https://geocoding-api.open-meteo.com/v1/search",
               {"name": city, "count": 1, "countryCode": "IN"})["results"][0]
    w = _get("https://api.open-meteo.com/v1/forecast", {
        "latitude": geo["latitude"], "longitude": geo["longitude"],
        "timezone": "auto", "forecast_days": 3,
        "hourly": "temperature_2m,relative_humidity_2m,visibility,dew_point_2m,wind_speed_10m,weather_code",
    })["hourly"]
    target = f"{date}T{hour:02d}:00"
    i = w["time"].index(target)
    return {
        "city": geo["name"], "time": target,
        "temp_c": w["temperature_2m"][i],
        "humidity": w["relative_humidity_2m"][i],
        "visibility_m": w["visibility"][i],
        "dew_point_c": w["dew_point_2m"][i],
        "wind_kmh": w["wind_speed_10m"][i],
        "weather_code": w["weather_code"][i],
    }

def fog_risk(v):
    if v < 50:
        return {"level": "very dense fog", "risk": "very high", "badge": "RED"}
    elif v < 200:
        return {"level": "dense fog", "risk": "high", "badge": "RED"}
    elif v < 500:
        return {"level": "moderate fog", "risk": "medium", "badge": "AMBER"}
    elif v < 1000:
        return {"level": "mist", "risk": "low", "badge": "AMBER"}
    return {"level": "clear", "risk": "minimal", "badge": "GREEN"}

def fog_score(d):
    score = 0
    spread = d["temp_c"] - d["dew_point_c"]
    if spread <= 1: score += 40
    elif spread <= 2: score += 30
    elif spread <= 3: score += 15
    if d["humidity"] >= 95: score += 25
    elif d["humidity"] >= 90: score += 15
    elif d["humidity"] >= 85: score += 5
    if d["wind_kmh"] <= 10: score += 15
    elif d["wind_kmh"] >= 20: score -= 20
    hour = int(d["time"][11:13])
    if hour >= 22 or hour <= 9: score += 10
    if d["weather_code"] in (45, 48): score += 30
    return max(0, min(100, score))

def combined_badge(vis_badge, score):
    if vis_badge == "RED"  or score >= 95: return "RED"
    if vis_badge == "AMBER" or score >= 40: return "AMBER"
    return "GREEN"

def lambda_handler(event, context):
    headers = {"Content-Type": "application/json",
               "Access-Control-Allow-Origin": "*"}
    q = event.get("queryStringParameters") or {}
    try:
        city = q.get("city", "Lucknow")
        ist_now = datetime.utcnow() + timedelta(hours=5, minutes=30)
        date = q.get("date", ist_now.strftime("%Y-%m-%d"))
        hour = int(q.get("hour", 6))
        d = get_conditions(city, date, hour)
        vis = fog_risk(d["visibility_m"])
        score = fog_score(d)
        d.update({"visibility_level": vis["level"], "fog_score": score,
                  "badge": combined_badge(vis["badge"], score)})
        return {"statusCode": 200, "headers": headers, "body": json.dumps(d)}
    except Exception as e:
        return {"statusCode": 400, "headers": headers,
                "body": json.dumps({"error": "Could not get conditions. Check city, date (within 3 days) and hour (0-23).",
                                    "detail": str(e)})}