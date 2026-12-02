"""Текущая погода через Open-Meteo.

Open-Meteo не требует API-ключа: сначала название города превращается в
координаты (geocoding), затем запрашивается текущая погода (forecast).
"""

from __future__ import annotations

from dataclasses import dataclass

import aiohttp

from config import WEATHER_TIMEOUT

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Коды погоды WMO (https://open-meteo.com/en/docs)
WMO_CODES: dict[int, str] = {
    0: "ясно",
    1: "в основном ясно",
    2: "переменная облачность",
    3: "пасмурно",
    45: "туман",
    48: "изморозь",
    51: "слабая морось",
    53: "умеренная морось",
    55: "сильная морось",
    56: "слабая ледяная морось",
    57: "сильная ледяная морось",
    61: "небольшой дождь",
    63: "умеренный дождь",
    65: "сильный дождь",
    66: "небольшой ледяной дождь",
    67: "сильный ледяной дождь",
    71: "небольшой снег",
    73: "умеренный снег",
    75: "сильный снег",
    77: "снежная крупа",
    80: "небольшие ливни",
    81: "умеренные ливни",
    82: "сильные ливни",
    85: "небольшие снежные ливни",
    86: "сильные снежные ливни",
    95: "гроза",
    96: "гроза с небольшим градом",
    99: "гроза с сильным градом",
}


class WeatherError(Exception):
    """Погоду получить не удалось (город не найден, сеть недоступна и т.п.)."""


@dataclass
class Weather:
    city: str
    country: str | None
    temperature: float
    apparent_temperature: float
    wind_speed: float
    description: str

    def as_text(self) -> str:
        """Короткое описание, которое удобно передать в модель."""
        place = f"{self.city}, {self.country}" if self.country else self.city
        return (
            f"Текущая погода ({place}): {self.description}, "
            f"{self.temperature:+.1f} °C "
            f"(ощущается как {self.apparent_temperature:+.1f} °C), "
            f"ветер {self.wind_speed:.1f} м/с."
        )


async def _get_json(
    session: aiohttp.ClientSession,
    url: str,
    params: dict[str, str | int | float],
) -> dict:
    async with session.get(url, params=params) as resp:
        if resp.status != 200:
            raise WeatherError(f"сервис погоды вернул HTTP {resp.status}")
        return await resp.json()


async def get_weather(city: str, timeout: float = WEATHER_TIMEOUT) -> Weather:
    """Получить текущую погоду в городе."""
    city = city.strip()
    if not city:
        raise WeatherError("не указан город")

    client_timeout = aiohttp.ClientTimeout(total=timeout)
    async with aiohttp.ClientSession(timeout=client_timeout) as session:
        geo = await _get_json(
            session,
            GEOCODING_URL,
            {"name": city, "count": 1, "language": "ru", "format": "json"},
        )
        results = geo.get("results") or []
        if not results:
            raise WeatherError(f"город «{city}» не найден")

        location = results[0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        name = location.get("name") or city
        country = location.get("country")

        forecast = await _get_json(
            session,
            FORECAST_URL,
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,apparent_temperature,weather_code,wind_speed_10m",
                "wind_speed_unit": "ms",
                "timezone": "auto",
            },
        )

    current = forecast.get("current") or {}
    code = int(current.get("weather_code", -1))
    return Weather(
        city=name,
        country=country,
        temperature=float(current.get("temperature_2m", 0)),
        apparent_temperature=float(current.get("apparent_temperature", 0)),
        wind_speed=float(current.get("wind_speed_10m", 0)),
        description=WMO_CODES.get(code, f"код погоды {code}"),
    )
