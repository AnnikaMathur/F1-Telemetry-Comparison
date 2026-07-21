import fastf1
import pandas as pd

fastf1.logger.set_log_level('WARNING')
fastf1.Cache.enable_cache('cache')
    

#action = input("Would you like to analyze a qualifying lap or a race lap? (q/r): ").lower().strip()
action = 'q'
#race_input = input("Which race do you want to analyze? : ").strip()
race_input = 'Monaco'
#year = int(input("Which year was it in?: "))
year = 2025
#driver = input("Which driver do you want to analyze? (first 3 letters e.g VER): ").upper().strip()
driver = 'NOR'


if action == 'q':
    session = fastf1.get_session(year, race_input, 'Q')
    session.load()

    driver_laps = session.laps.pick_drivers(driver)

    if len(driver_laps) == 0:
        print(f"No data found for driver code: '{driver}'. Check spelling or year.")

    else:
        driver_fastest_lap = driver_laps.pick_fastest()
        print(driver_fastest_lap['LapTime'].total_seconds())
        print(driver_fastest_lap['Sector1Time'].total_seconds())
        print(driver_fastest_lap['Sector2Time'].total_seconds())
        print(driver_fastest_lap['Sector3Time'].total_seconds())
