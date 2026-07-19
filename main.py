import fastf1

fastf1.Cache.enable_cache('path/to/cache')

# Load the 2024 Monaco Grand Prix race
session = fastf1.get_session(2024, 'Monaco', 'R')
session.load()

# Access lap data
laps = session.laps
print(f"Total laps: {len(laps)}")