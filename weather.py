import requests

def get_conditions(city, date, hour):
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1}, timeout=10
    ).json()["results"][0]

    w = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": geo["latitude"],
            "longitude": geo["longitude"],
            "timezone": "auto",
            "forecast_days": 3,
            "hourly": "temperature_2m,relative_humidity_2m,visibility,dew_point_2m,wind_speed_10m,weather_code"
        },
        timeout=10
    ).json()["hourly"]

    target = f"{date}T{hour:02d}:00"
    i = w["time"].index(target)

    return {
        "city": geo["name"],
        "time": target,
        "temp_c": w["temperature_2m"][i],
        "humidity": w["relative_humidity_2m"][i],
        "visibility_m": w["visibility"][i],
        "dew_point_c": w["dew_point_2m"][i],
        "wind_kmh": w["wind_speed_10m"][i],
        "weather_code": w["weather_code"][i],
    }


def fog_risk(visibility_m):
    if visibility_m < 50:
        return {"level": "very dense fog", "risk": "very high", "badge": "RED"}
    elif visibility_m < 200:
        return {"level": "dense fog", "risk": "high", "badge": "RED"}
    elif visibility_m < 500:
        return {"level": "moderate fog", "risk": "medium", "badge": "AMBER"}
    elif visibility_m < 1000:
        return {"level": "mist", "risk": "low", "badge": "AMBER"}
    else:
        return {"level": "clear", "risk": "minimal", "badge": "GREEN"}
    
def fog_score(d):
    score = 0
    spread = d["temp_c"] - d["dew_point_c"]
    if spread <= 1:
        score += 40
    elif spread <= 2:
        score += 30
    elif spread <= 3:
        score += 15
    if d["humidity"] >= 95:
        score += 25
    elif d["humidity"] >= 90:
        score += 15
    elif d["humidity"] >= 85:
        score += 5
    if d["wind_kmh"] <= 10:
        score += 15
    elif d["wind_kmh"] >= 20:
        score -= 20
    hour = int(d["time"][11:13])
    if hour >= 22 or hour <= 9:
        score += 10
    if d["weather_code"] in (45, 48):
        score += 30
    return max(0, min(100, score))

def combined_badge(vis_badge, score):
    if vis_badge == "RED" or score >= 80:
        return "RED"
    if vis_badge == "AMBER" or score >= 40:
        return "AMBER"
    return "GREEN"

if __name__ == "__main__":
    data = get_conditions("Lucknow", "2026-12-21", 6)
    print(data)
    vis = fog_risk(data["visibility_m"])
    score = fog_score(data)
    print(vis)
    print("fog score:", score, "-> badge:", combined_badge(vis["badge"], score))
        
   