import asyncio
from apify import Actor
from .core import collect_space_weather


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        state_filter = {s.upper().strip() for s in inp.get("states", []) if isinstance(s, str)}
        include_forecast = bool(inp.get("includeForecast", True))

        data = collect_space_weather()
        if state_filter:
            data["us_states"] = [s for s in data["us_states"] if s["abbr"] in state_filter]
        if not include_forecast:
            data.pop("forecast_3day", None)

        await Actor.push_data(data)


if __name__ == "__main__":
    asyncio.run(main())
