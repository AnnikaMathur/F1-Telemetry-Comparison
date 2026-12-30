# F1 Telemetry Comparison

Hey there! Welcome to F1 Telemetry Comparison!

I built this project because I love watching F1, and I've always been interested in the behind-the-scenes of every race and qualifying session. This project helps you get a more detailed understanding of the technicalities of this very interesting sport.

![homepage](screenshots/homepage.png)

demo link - [https://f1.annika.hackclub.app](https://f1.annika.hackclub.app)

## Development

You will need Python (3.10 or newer) and an internet connection, since the app fetches its data from online APIs. 

1. Clone the source code to your device
```sh
git clone https://github.com/AnnikaMathur/F1-Telemetry-Comparison.git && cd F1-Telemetry-Comparison
```

2. Install the project's dependencies
```sh
pip install -r requirements.txt
```

3. Start the app on `localhost:8501`
```sh
streamlit run main.py
```

## What it does

This dashboard has **5 tabs** with different features the user can explore:

1. **Compare 2 drivers' races** : With this tab, the user can choose a year and race and enter the names of two drivers. Upon clicking "Compare," the app shows a detailed graph displaying their lap times across the entire race. Each driver's line is a distinct color, and the legend helps the user identify which line represents which driver. Since a driver's lap time drastically increases during a pit stop, the app also highlights each driver's pit stops by placing a translucent box around the spike. 

![compare2driversraces1](screenshots/compare2driversraces1.png)
![compare2driversraces2](screenshots/compare2driversraces2.png)

2. **Compare 2 driver's qualifying** : Similar to the race tab, the user can choose a year and race and enter the names of two drivers. The app will then show the user a table with each drivers' Sector 1, Sector 2, Sector 3 times along with their total lap time. These times are compared and the difference is shown. Along with that, a speed-distance graph is also displayed, for a more visual understanding

![compare2driversqualifying1](screenshots/compare2driversqualifying1.png)
![compare2driversqualifying2](screenshots/compare2driversqualifying2.png)


3. **View drivers' standings of any year** : In this tab, the user can input any year from 2015 to 2026 and a chart showing the drivers' standings will be displayed. This chart will display the driver name, the number of points they scored and the team(s) for which they raced. Furthermore, the topmost row is marked golden to show the winner of the championship. 

![driversstandings1](screenshots/driversstandings1.png)
![driversstandings2](screenshots/driversstandings2.png)

4. **View constructors' standings of any year** : Similar to the drivers' standings tab, this tab also allows the user to enter any year from 2015 to 2026 and displays the constructors' standings for that year, with the topmost row marked golden. 

![viewconstructorsstandings](screenshots/viewconstructorsstandings.png)

5. **Analyze tire strategy** : Tire strategy is a very important part of Formula 1. Hence this tab is very useful. The user can input any year from 2023-2026 and any race. The program displays a horizontal stacked bar chart in which each bar represents a driver. The bar is divided into segments, with each segment standing for one stint. The colour of the segment represents the colour of the tire used in that stint. The legend at the bottom of the chart helps the user identify the tire used. 

![analyzetirestrategy](screenshots/analyzetirestrategy.png)

## Tech Stack

Python, Streamlit, FastF1, OpenF1, pandas, matplotlib, requests. 

**Data sources**: 

Jolpica-F1 API through FastF1's Ergast module - for results and standings 

OpenF1 API - for lap times, qualifying lap telemetry, tire stints and race results

## Problems Faced

I started working on this in july. In october, FastF1 v3.9.0 was released which requires an F1TV Access account (or higher plan) for data API. Therefore when I started working on this program again in november, I was unable to access data for new races without paying for an F1TV account. 

Fortunately, since I was saving data to the local cache every time the user searched up a new race, I had the data for a couple of races I had used for testing. Some races had data for only the race session or only the qualifying session while others had data for both. As a result, I modified my code to allow telemetry to be displayed only for races for which I had previously saved data.

However, this was impractical as users could only access a couple of races and not search for the ones they wish for. Furthermore this cache folder was 2.1 GB which could not be uploaded to GitHub. Therefore, I decided to eventually shift to OpenF1 which does not require you to pay to access data. 

Now users can access any race or qualifying session they wish from 2023 to 2026.

## AI Disclosure

Most of this app was coded by me, however I used the help of Claude to tackle bugs, such as working around FastF1's new F1 TV Access requirement for the data API.
