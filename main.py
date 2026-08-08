import fastf1
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import fastf1.plotting
import streamlit as st


fastf1.logger.set_log_level('WARNING')
fastf1.Cache.enable_cache('cache')
fastf1.plotting.setup_mpl(mpl_timedelta_support=True, color_scheme='fastf1')

st.markdown(
    "<h1 style='color: #a85632; font-family: Courier New; font-size: 32px; white-space: nowrap;'>Welcome to the F1 Telemetry Comparison Tool!</h1>",
    unsafe_allow_html=True
)
st.divider()
action = st.radio("Would you like to analyze a qualifying lap or a race lap?", ('Qualifying', 'Race'))
#action = input("Would you like to analyze a qualifying lap or a race lap? (q/r): ").lower().strip()
#action = 'r'
race_input = st.text_input("Which race do you want to analyze?")
#race_input = input("Which race do you want to analyze? : ").strip()
#race_input = 'Hungary'
year = st.number_input("Which year was it in?", min_value=1950, max_value=2026, value=2026)
#year = int(input("Which year was it in?: "))
#year = 2026
driver_1 = st.text_input("Which driver do you want to analyze? (first 3 letters e.g VER):").upper().strip()
driver_2 = st.text_input(f"Who is the second driver? (first 3 letters e.g VER):").upper().strip()
#driver_1 = input("Which driver do you want to analyze? (first 3 letters e.g VER): ").upper().strip()
#driver_2 = input(f"Which driver do you want to compare {driver_1} to? (first 3 letters e.g VER): ").upper().strip()
#driver_1 = 'ANT'
#driver_2 = 'RUS'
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

def format_diff(diff):
    if diff > 0:
        sign = "+"
    else:
        sign = ""
    return f"{sign}{diff:.3f}"

def print_comparison_table(driver_1, driver_2, driver_1_list, driver_2_list, time_differences):
    headers = ["LapTime", "Sector1", "Sector2", "Sector3"]

    print(f"\n{'':6}" + "".join(f"{h:>10}" for h in headers))

    print(f"{driver_2:6}{format_laptime(driver_2_list[0]):>10}"
          f"{driver_2_list[1]:>10.3f}{driver_2_list[2]:>10.3f}{driver_2_list[3]:>10.3f}")
    
    
    print(f"{'Diff':6}" + "".join(f"{format_diff(d):>10}" for d in time_differences))

    print(f"{driver_1:6}{format_laptime(driver_1_list[0]):>10}"
          f"{driver_1_list[1]:>10.3f}{driver_1_list[2]:>10.3f}{driver_1_list[3]:>10.3f}")
    
    
    print("")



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


        time_differences = compare_lap_times(driver_1_list, driver_2_list)
   
        print_comparison_table(driver_1, driver_2, driver_1_list, driver_2_list, time_differences)

        driver1_tel = driver1_fastest_lap.get_car_data().add_distance()
        driver2_tel = driver2_fastest_lap.get_car_data().add_distance()
        fig, ax = plt.subplots()
        ax.plot(driver1_tel['Distance'], driver1_tel['Speed'], color='#0db81b', label=driver_1)
        ax.plot(driver2_tel['Distance'], driver2_tel['Speed'], color='#b80d16', label=driver_2)

        ax.set_xlabel('Distance in m')
        ax.set_ylabel('Speed in km/h')
        ax.legend()
        plt.suptitle(f"Fastest Lap Comparison \n "
                     f"{session.event['EventName']} {session.event.year} Qualifying")

        plt.show()



elif action == 'r':
    session = fastf1.get_session(year, race_input, 'R')
    session.load()

    driver1_laps = session.laps.pick_drivers(driver_1)
    driver2_laps = session.laps.pick_drivers(driver_2)

    driver1_pit_laps = driver1_laps[driver1_laps['PitInTime'].notna()]
    driver2_pit_laps = driver2_laps[driver2_laps['PitInTime'].notna()]
    
    fig, ax = plt.subplots(figsize=(14, 6))

    lap_seconds_driver1 = driver1_laps["LapTime"]
    lap_seconds_driver2 = driver2_laps["LapTime"]

    ax.plot(driver1_laps['LapNumber'], lap_seconds_driver1, color='#0db81b', label=driver_1)
    ax.plot(driver2_laps['LapNumber'], lap_seconds_driver2, color='#b80d16', label=driver_2)

    for index, pit_lap in driver1_pit_laps.iterrows():
        ax.axvline(x=int(pit_lap['LapNumber']), color="#104D15", linestyle='--')
    
        pos = driver1_laps.index.get_loc(index)  
        if pos + 1 < len(driver1_laps): 
            next_lap_1 = driver1_laps.iloc[pos + 2]
            ax.axvline(x=int(next_lap_1['LapNumber']), color="#104D15", linestyle='--')
            plt.axvspan(xmin=int(pit_lap['LapNumber']), xmax=int(next_lap_1['LapNumber']), color="#217D28", alpha=0.3)
        else:
            plt.axvspan(xmin=int(pit_lap['LapNumber']), xmax=int(pit_lap['LapNumber']) + 1, color="#217D28", alpha=0.3)

    for index, pit_lap in driver2_pit_laps.iterrows():
        ax.axvline(x=int(pit_lap['LapNumber']), color="#c82f37", linestyle='--')
    
        pos = driver2_laps.index.get_loc(index)
        if pos + 1 < len(driver2_laps):
            next_lap_2 = driver2_laps.iloc[pos + 1]
            ax.axvline(x=int(next_lap_2['LapNumber']), color="#c82f37", linestyle='--')
            plt.axvspan(xmin=int(pit_lap['LapNumber']), xmax=int(next_lap_2['LapNumber']), color="#c82f37", alpha=0.3)
        else:
            plt.axvspan(xmin=int(pit_lap['LapNumber']), xmax=int(pit_lap['LapNumber']) + 1, color="#c82f37", alpha=0.3)
    

    
    ax.set_xlabel('Lap Number')
    ax.set_ylabel('Lap Time')
    pit_patch_1 = Patch(color="#217D28", alpha=0.3, label=f'{driver_1} Pit Stop')
    pit_patch_2 = Patch(color="#c82f37", alpha=0.3, label=f'{driver_2} Pit Stop')

    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles=handles + [pit_patch_1, pit_patch_2])
    plt.suptitle(f"Race Comparison \n "
            f"{session.event['EventName']} {session.event.year} Race")
    plt.show()

