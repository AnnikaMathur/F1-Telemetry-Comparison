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
#driver_1 = input("Which driver do you want to analyze? (first 3 letters e.g VER): ").upper().strip()
#driver_2 = input(f"Which driver do you want to compare {driver_1} to analyze? (first 3 letters e.g VER): ").upper().strip()
driver_1 = 'NOR'
driver_2 = 'VER'

def format_laptime(lap_time):
    total_seconds = lap_time.total_seconds()
    minutes = int(total_seconds // 60)
    seconds = total_seconds % 60
    return f"{minutes}:{seconds:06.3f}"


if action == 'q':
    session = fastf1.get_session(year, race_input, 'Q')
    session.load()

    driver1_laps = session.laps.pick_drivers(driver_1)
    driver2_laps = session.laps.pick_drivers(driver_2)

    if len(driver1_laps) == 0:
        print(f"No data found for driver code: '{driver_1}'. Check spelling or year.")

    elif len(driver2_laps) == 0:
        print(f"No data found for driver code: '{driver_2}'. Check spelling or year.")

    else:
        driver1_fastest_lap = driver1_laps.pick_fastest()
        driver1_fast_lap = format_laptime(driver1_fastest_lap['LapTime'])
        driver1_sector1 = driver1_fastest_lap['Sector1Time'].total_seconds()
        driver1_sector2 = driver1_fastest_lap['Sector2Time'].total_seconds()
        driver1_sector3 = driver1_fastest_lap['Sector3Time'].total_seconds()

        driver2_fastest_lap = driver2_laps.pick_fastest()
        driver2_fast_lap = format_laptime(driver2_fastest_lap['LapTime'])
        driver2_sector1 = driver2_fastest_lap['Sector1Time'].total_seconds()
        driver2_sector2 = driver2_fastest_lap['Sector2Time'].total_seconds()
        driver2_sector3 = driver2_fastest_lap['Sector3Time'].total_seconds()

        print(driver_1)
        print(driver1_fast_lap)
        print(driver1_sector1)
        print(driver1_sector2)
        print(driver1_sector3)

        print(driver_2)
        print(driver2_fast_lap)
        print(driver2_sector1)
        print(driver2_sector2)
        print(driver2_sector3)
