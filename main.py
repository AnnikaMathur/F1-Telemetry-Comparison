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
driver_1_list = []
driver_2_list = []

def compare_lap_times (t1,t2):
    lap_time_diff = t1[0] - t2[0]
    sector1_diff = t1[1] - t2[1]
    sector2_diff = t1[2] - t2[2]
    sector3_diff = t1[3] - t2[3]
    return [lap_time_diff, sector1_diff, sector2_diff, sector3_diff]


def format_laptime(total_seconds):
    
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
        driver1_fast_lap = driver1_fastest_lap['LapTime'].total_seconds()
        driver1_fast_lap_formatted = format_laptime(driver1_fast_lap)
        driver1_sector1 = driver1_fastest_lap['Sector1Time'].total_seconds()
        driver1_sector2 = driver1_fastest_lap['Sector2Time'].total_seconds()
        driver1_sector3 = driver1_fastest_lap['Sector3Time'].total_seconds()

        driver2_fastest_lap = driver2_laps.pick_fastest()
        driver2_fast_lap = driver2_fastest_lap['LapTime'].total_seconds()
        driver2_fast_lap_formatted = format_laptime(driver2_fast_lap)
        driver2_sector1 = driver2_fastest_lap['Sector1Time'].total_seconds()
        driver2_sector2 = driver2_fastest_lap['Sector2Time'].total_seconds()
        driver2_sector3 = driver2_fastest_lap['Sector3Time'].total_seconds()

        driver_1_list = [driver1_fast_lap, driver1_sector1, driver1_sector2, driver1_sector3]
        driver_2_list = [driver2_fast_lap, driver2_sector1, driver2_sector2, driver2_sector3]

        print(driver_1_list)
        print(driver_2_list)

        time_differences = compare_lap_times(driver_1_list, driver_2_list)
        print("")
        print(time_differences)