import fastf1
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import fastf1.plotting
import streamlit as st
from fastf1.ergast import Ergast
import requests
import os

fastf1.logger.set_log_level('WARNING')
os.makedirs("cache", exist_ok=True)
fastf1.Cache.enable_cache('cache')
fastf1.plotting.setup_mpl(mpl_timedelta_support=True, color_scheme='fastf1')

st.set_page_config(layout="wide")


compound_colours = {
    "SOFT": "#e8002d",
    "MEDIUM": "#ffd12e",
    "HARD": "#f0f0f0",
    "INTERMEDIATE": "#39b54a",
    "WET": "#0067ad",
}

driver_1_list = []
driver_2_list = []
available_races = {2026:{"Bahrain Grand Prix":["Qualifying"],
                         "Italian Grand Prix":["Qualifying"],
                         "Hungarian Grand Prix":["Race", "Qualifying"],
                         "Belgian Grand Prix":["Race", "Qualifying"],
                         "British Grand Prix":["Race", "Qualifying"],
                         "Austrian Grand Prix":["Qualifying"],
                         "Monaco Grand Prix":["Race", "Qualifying"],
                         "Canadian Grand Prix":["Qualifying"],
                         "Australian Grand Prix":["Qualifying"]
                         },
                         
                   2025:{"Abu Dhabi Grand Prix": ["Race"],
                         "Hungarian Grand Prix": ["Race"],
                         "British Grand Prix": ["Qualifying"],
                         "Monaco Grand Prix": ["Race", "Qualifying"]
                         },

                   2024:{"British Grand Prix": ["Race", "Qualifying"],
                         "Monaco Grand Prix": ["Race", "Qualifying"]
                         },

                   2023:{"Azerbaijan Grand Prix": ["Race"]},

                   2022:{"Abu Dhabi Grand Prix": ["Race"],
                         "Monaco Grand Prix": ["Qualifying"]
                         },

                   2021:{"British Grand Prix": ["Race", "Qualifying"],
                         "Monaco Grand Prix": ["Qualifying"]
                         }
                   }


#define functions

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
    headers = ["Lap Time", "Sector 1", "Sector 2", "Sector 3"]

    driver_1_row = [format_laptime(driver_1_list[0])] + [f"{v:.3f}" for v in driver_1_list[1:]]
    driver_2_row = [format_laptime(driver_2_list[0])] + [f"{v:.3f}" for v in driver_2_list[1:]]
    diff_row = [format_diff(d) for d in time_differences]

    df = pd.DataFrame(
        [driver_2_row, diff_row, driver_1_row],
        columns=headers,
        index=[driver_2, "Diff", driver_1]
    )

    def color_rows(row):
        if row.name == driver_1:
            return ['background-color: rgba(13, 184, 27, 0.15)'] * len(row)
        elif row.name == driver_2:
            return ['background-color: rgba(184, 13, 22, 0.15)'] * len(row)
        else:
            return ['color: #999'] * len(row)

    styled = df.style.apply(color_rows, axis=1)
    st.dataframe(styled, use_container_width="stretch")

def format_position(p):
    if pd.isna(p):
        return "-"
    else:
        return(str(int(p)))


@st.cache_data
def load_session_data(year, race_input, session_type):
    session = fastf1.get_session(year, race_input, session_type)
    session.load(weather=False, messages=False)
    return session

@st.cache_data(ttl=3600)
def get_driver_standings(year):
    ergast = Ergast()                                   
    standings = ergast.get_driver_standings(season=year, round="last")
    return standings.content[0]        

@st.cache_data(ttl=3600)
def get_constructor_standings(year):
    ergast = Ergast()                                   
    standings = ergast.get_constructor_standings(season=year, round="last")
    return standings.content[0]                 



__, title_col, _ = st.columns([1, 3, 1])
with title_col:
    st.markdown(
    "<h1 style='color: #a61c1c; font-family: Courier New; font-size: 32px; white-space: nowrap;'>Welcome to F1 Telemetry Comparison!</h1>",
    unsafe_allow_html=True
    )
    

race_tab, qualifying_tab, drivers_standings_tab, constructors_standings_tab,tire_strategy_tab = st.tabs(["**Compare 2 drivers' races**", "**Compare 2 Drivers' qualifying**", "**View drivers' standings of any year**", "**View constructors' standings of any year**", "**Analyse tire strategy**"])

#race tab

with race_tab:

    __,input_col, _ = st.columns([1,3, 1])

    with input_col:
        action = "Race"

        # user selects year
        year = st.selectbox("Year", list(available_races.keys()), key = "race_year")
        
        #user selects race - the available_races dictionary is searched to find suitable sessions which have data for races
        list_of_options = []
        for available_race in available_races[year].keys():
            if action in available_races[year][available_race]:
                list_of_options.append(available_race)
        race_input = st.selectbox("Race", list_of_options, key="race_race")

        # user selects drivers
        col1, col2 = st.columns(2)
        with col1:
            driver_1 = st.text_input("Driver 1 (e.g. VER)")
        with col2:
            driver_2 = st.text_input("Driver 2 (e.g. NOR)")
        
        compare_clicked = st.button("Compare")

    if compare_clicked:

        with st.spinner(f"Loading {race_input} {year} race data..."):
            session = load_session_data(year, race_input, 'R')

        #loads driver's laps
        driver1_laps = session.laps.pick_drivers(driver_1)
        driver2_laps = session.laps.pick_drivers(driver_2)
        #loads driver's pit stops
        driver1_pit_laps = driver1_laps[driver1_laps['PitInTime'].notna()]
        driver2_pit_laps = driver2_laps[driver2_laps['PitInTime'].notna()]
            
        fig, ax = plt.subplots(figsize=(14, 6))

        #gets laptime for each driver
        lap_seconds_driver1 = driver1_laps["LapTime"]
        lap_seconds_driver2 = driver2_laps["LapTime"]

        #plots lap num vs lap time
        ax.plot(driver1_laps['LapNumber'], lap_seconds_driver1, color='#0db81b', label=driver_1)
        ax.plot(driver2_laps['LapNumber'], lap_seconds_driver2, color='#b80d16', label=driver_2)

        #plots driver 1 pit stop
        for index, pit_lap in driver1_pit_laps.iterrows():
            ax.axvline(x=int(pit_lap['LapNumber']), color="#104D15", linestyle='--')
            
            pos = driver1_laps.index.get_loc(index)  
            if pos + 1 < len(driver1_laps): 
                next_lap_1 = driver1_laps.iloc[pos + 1]
                ax.axvline(x=int(next_lap_1['LapNumber']), color="#104D15", linestyle='--')
                plt.axvspan(xmin=int(pit_lap['LapNumber']), xmax=int(next_lap_1['LapNumber']), color="#217D28", alpha=0.3)
            else:
                plt.axvspan(xmin=int(pit_lap['LapNumber']), xmax=int(pit_lap['LapNumber']) + 1, color="#217D28", alpha=0.3)

        #plots driver 2 pit stop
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

        handles, _ = ax.get_legend_handles_labels()
        ax.legend(handles=handles + [pit_patch_1, pit_patch_2])
        plt.suptitle(f"Race Comparison \n "
                f"{session.event['EventName']} {session.event.year} Race")
            
        col_left, col_middle, col_right = st.columns([1, 4, 1])

        #driver pics
        with col_left:
            st.image(f"images/{driver_1}.png", use_container_width="stretch")

                
        with col_middle:
            st.pyplot(fig)
            plt.close(fig)
                
        with col_right:
            st.image(f"images/{driver_2}.png", use_container_width="stretch")

        
#qualifying tab

with qualifying_tab:

    __,input_col, _ = st.columns([1,3, 1])

    with input_col:
        action = "Qualifying"

        # user selects year
        valid_session = list(available_races.keys())
        valid_session.remove(2023)
        year_quali = st.selectbox("Year", valid_session, key="quali_year")

        #user selects race - the available_races dictionary is searched to find suitable sessions which have data for qualifying
        list_of_options = []
        for available_race in available_races[year_quali].keys():
            if action in available_races[year_quali][available_race]:
                list_of_options.append(available_race)
        race_input_quali = st.selectbox("Race", list_of_options, key = "quali_race")

        # user selects drivers
        col1, col2 = st.columns(2)
        with col1:
            driver_1 = st.text_input("Driver 1 (e.g. VER)", key="qual_driver_1")
        with col2:
            driver_2 = st.text_input("Driver 2 (e.g. NOR)", key="qual_driver_2")
        
        compare_clicked = st.button("Compare", key="qual_compare")
        




    if compare_clicked:

        if action == 'Qualifying':

            with st.spinner(f"Loading {race_input_quali} {year_quali} qualifying data..."):
                session = load_session_data(year_quali, race_input_quali, 'Q')

            driver1_laps = session.laps.pick_drivers(driver_1)
            driver2_laps = session.laps.pick_drivers(driver_2)

            if len(driver1_laps) == 0:
                st.text(f"No data found for driver code: '{driver_1}'. Check spelling or year.")

            elif len(driver2_laps) == 0:
                st.text(f"No data found for driver code: '{driver_2}'. Check spelling or year.")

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

                col_left, col_middle, col_right = st.columns([1, 2, 1])

                with col_left:
                    st.image(f"images/{driver_1}.png", use_container_width= "stretch")

                with col_middle:
                    print_comparison_table(driver_1, driver_2, driver_1_list, driver_2_list, time_differences)
                    st.pyplot(fig)
                    plt.close(fig)
                
                with col_right:
                    st.image(f"images/{driver_2}.png", use_container_width= "stretch")


#standings tab
with drivers_standings_tab:
    __, input_col, _ = st.columns([1,3, 1])
    with input_col:
        # input for year and button
        year_input = st.number_input("Enter year", min_value=2015, max_value=2026, key="driver")
        get_standings = st.button("Get Standings", key="driver_standings")

        #when button clicked
        if get_standings:

            #dataframe with all data
            df_raw = get_driver_standings(year_input)
            #dataframe with data we need
            df = df_raw[["position","driverCode", "points","constructorNames"]].copy()
            #columns for table
            columns = ["Position", "Driver", "Points", "Constructor"]

            #the position, points and constructor names data is formatted so that it doesnt look weird in the table :)
            df["position"] = df["position"].apply(format_position)
            df['points'] = df['points'].apply(lambda p: f"{p:g}")
            df['constructorNames'] = df['constructorNames'].apply(lambda names: ", ".join(names))
         

            #table obv
            fig, ax = plt.subplots(figsize=(8,6))
            ax.axis('off')
            tbl = ax.table(
                cellText=df.values,
                colLabels=columns,
                loc='center',
                cellLoc='center',
                colColours=["#ce2f2f"] * len(columns)
            )

            #text formatting

            for (row, col), cell in tbl.get_celld().items():
                
                if row == 0:
                    cell.set_text_props(
                        color="white",
                        weight="bold"
                    )
                    cell.set_facecolor("#ce2f2f")
                    cell.set_edgecolor("#1e1e1e")

                elif row == 1:
                    cell.set_facecolor("#2b2618")
                    cell.set_text_props(color="#E6B94D", weight="bold")
                    cell.set_edgecolor("#383838")

                
                else:
                    if row % 2:
                        cell.set_facecolor("#292929")
                    else:
                        cell.set_facecolor("#202020")
            
                    cell.set_text_props(color="white")
                    cell.set_edgecolor("#383838")

            tbl.auto_set_font_size(False)
            tbl.set_fontsize(11)
            tbl.scale(1, 1.6)

            st.pyplot(fig)
            plt.close(fig)

#constructors tab
with constructors_standings_tab:    
    __, input_col, _ = st.columns([1,3, 1])
    with input_col:
        # input for year and button
        year_input_constructor = st.number_input("Enter year", min_value=2015, max_value=2026, key = "constructor")
        get_standings_constructor = st.button("Get Standings", key="constructor_standings")

        #when button clicked
        if get_standings_constructor:

            #dataframe with all data
            df_raw = get_constructor_standings(year_input_constructor)
            #dataframe with data we need
            df = df_raw[["positionText","points","constructorName"]].copy()
            #columns for table
            columns = ["Position", "Points", "Constructor"]

            #format points
            df['points'] = df['points'].apply(lambda p: f"{p:g}")

            #table obv
            fig, ax = plt.subplots(figsize=(6.4, 3))
            ax.axis('off')
            tbl = ax.table(
                cellText=df.values,
                colLabels=columns,
                loc='center',
                cellLoc='center',
                colColours=["#ce2f2f"] * len(columns)
            )

            #text formatting

            for (row, col), cell in tbl.get_celld().items():
                
                if row == 0:
                    cell.set_text_props(
                        color="white",
                        weight="bold"
                    )
                    cell.set_facecolor("#ce2f2f")
                    cell.set_edgecolor("#1e1e1e")
                
                elif row == 1:
                    cell.set_facecolor("#2b2618")
                    cell.set_text_props(color="#E6B94D", weight="bold")
                    cell.set_edgecolor("#383838")

                else:
                    if row % 2:
                        cell.set_facecolor("#292929")
                    else:
                        cell.set_facecolor("#202020")
            
                    cell.set_text_props(color="white")
                    cell.set_edgecolor("#383838")

            tbl.auto_set_font_size(False)
            tbl.set_fontsize(11)
            tbl.scale(1, 1.6)

            st.pyplot(fig)
            plt.close(fig)

with tire_strategy_tab:
    __, input_col, _ = st.columns([1,3, 1])
    with input_col:
        year = st.number_input("Enter year", min_value=2023, max_value=2026, key="tire_strategy_year")
        url_for_races = "https://api.openf1.org/v1/sessions"
        url_for_drivers = "https://api.openf1.org/v1/drivers"
        #deets stands for details ofc
        deets = {"year":year, "session_name":"Race"}

        #this gets the deets about all races in the year provided
        response = requests.get(url_for_races, params=deets, timeout = 10)
        data = response.json()

        #this is to get session names(to display) and session keys(to get tire data)
        race_options = {}
        for race in data:
            race_options[race["location"]] = race["session_key"]
        selected_race = st.selectbox("Select a race", options=list(race_options.keys()))
        analyze_button = st.button("Analyze Tire Strategy", key = "analyze_tire_strategy")

    if analyze_button:
        session_key = race_options[selected_race]

        #get tire data
        url_for_tires = "https://api.openf1.org/v1/stints"
        tire_deets = {"session_key": session_key}
        tire_response = requests.get(url_for_tires, params=tire_deets, timeout=10)
        tire_data = tire_response.json()

        #get race results to find out the order drivers finished in. this is used to order the bar graph
        url_for_results = "https://api.openf1.org/v1/session_result"
        result_response = requests.get(url_for_results, params={"session_key": session_key}, timeout=10)
        result_data = result_response.json()
 
       

        #so that no angry red message on screen
        if tire_response.status_code != 200 or not isinstance(tire_data, list) or len(tire_data) == 0:
            st.warning("No tire data is available for this race.")
            st.stop()
        if result_response.status_code != 200 or not isinstance(result_data, list) or len(result_data) == 0:
            st.warning("No race result data is available for this race.")
            st.stop()

        tire_dataframe = pd.DataFrame(tire_data)

        driver_responses = requests.get(url_for_drivers, params={"session_key": session_key})
        driver_data = driver_responses.json()

        driver_codes = {}
        for driver in driver_data:
            driver_codes[driver["driver_number"]] = driver["name_acronym"]
        
        finishing_positions = {}
        for result in result_data:
            finishing_positions[result["driver_number"]] = result["position"]
            # driver num : driver pos
       

        #adding driver names, stint lengths and finishing positions to dataframe
        tire_dataframe["driver"] = tire_dataframe["driver_number"].map(driver_codes)
        tire_dataframe["stint_length"] = tire_dataframe["lap_end"] - tire_dataframe["lap_start"] + 1
        tire_dataframe["finish_position"] = tire_dataframe["driver_number"].map(finishing_positions)
        tire_dataframe["finish_position"] = pd.to_numeric(tire_dataframe["finish_position"], errors="coerce")

        fig, ax = plt.subplots(figsize=(14, 8))
        order = tire_dataframe[["driver", "finish_position"]].drop_duplicates()
        order = order.sort_values("finish_position", na_position="last")
        list_of_drivers = order["driver"].tolist()

        for driver in list_of_drivers:
            one = tire_dataframe[tire_dataframe["driver"] == driver]

            for index, stint in one.iterrows():
                ax.barh(driver, stint["stint_length"], left=stint["lap_start"] - 1, color=compound_colours.get(stint["compound"], "grey"), edgecolor="#1e1e1e")

        ax.invert_yaxis()
        ax.set_ylabel("Drivers")
        ax.set_xlabel("Lap Number")
        ax.set_title(f"Tire Strategy Analysis for {selected_race} {year}")

        #legend
        legend_handles = []
        for compound in tire_dataframe["compound"].unique():
            legend_handles.append(Patch(facecolor=compound_colours.get(compound, "grey"), edgecolor="#1e1e1e", label=str(compound).title()))
        ax.legend(handles=legend_handles, title="Compound", loc = "lower right")

        st.pyplot(fig)
        plt.close(fig)