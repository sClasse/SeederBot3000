# Credit to Isaac (Juptier) for cleaning things up and helping me solve some issues
# TODO -Create another csv with teams and teams average only

from selenium import webdriver
from bs4 import BeautifulSoup
import requests
import csv
import time

# Open the downloaded .csv file with all attendees information from smash.gg
with open("PwR35.csv", "r") as csv_file:
    csv_reader = csv.DictReader(csv_file)

    # Create a list to store each player's data
    players = []
    # Set options for use of the webdriver.
    options = webdriver.firefox.options.Options()
    options.add_argument("--headless")
    driver = webdriver.Firefox(options=options)
    driver.set_page_load_timeout(20)

    # Pull out relevant data from the csv file
    for line in csv_reader:
        # Store relevant individual player data.
        # Inc_Team removes "Accepted: " from the string.
        player = {
            "Name": line["Short GamerTag"],
            "Team": line["Playing with Rockets Completed Team"],
            "Inc_Team": line["Playing with Rockets Incomplete Teams"][10:],
            "ID": line["Connect"],
        }

        # Checking if the player is using a steam, psn, or xboxlive account.
        # Player ID index start removes "xboxlive: ", "psn: ", or "steam: "
        if player["ID"].startswith("steam"):
            trnURL = (
                f'https://rocketleague.tracker.network/profile/steam/{player["ID"][7:]}'
            )
        elif player["ID"].startswith("psn"):
            trnURL = (
                f'https://rocketleague.tracker.network/profile/ps/{player["ID"][5:]}'
            )
        elif player["ID"].startswith("xboxlive"):
            trnURL = (
                f'https://rocketleague.tracker.network/profile/xbox/{player["ID"][9:]}'
            )

        result = None
        n = 0

        # Navigate web page to show previous season data.
        while result is None:
            # Start instance of the web driver (emulator) and navigate to player profile page.
            driver.get(trnURL)
            # Try to locate the "Season" tab.
            try:
                element = driver.find_element_by_xpath(
                    "/html/body/div[2]/div[1]/div[4]/div/div[1]/ul/li[2]"
                )
            except:
                print("Error finding Season tab.")
                print(player["Name"])
            # If the element exists AND it's the correct season give "result" a value to end the while loop.
            try:
                if element.text == "Season 11":
                    result = "stuff"
            except:
                # TRN has this weird bug that randomly errors a page which gives this error code. Seems to be
                # totally random and usually goes away after trying again.
                print(
                    "Unexpected character encountered while parsing value: <. Path '', line 0, position 0."
                )
                print(player["Name"])
            # After trying 5 times wait for five seconds before trying again.
            if n % 5 == 0:
                time.sleep(5)
            if n == 10:
                break
            n += 1
        # If the webpage can't load properly after 10 tries skip this player.
        if n == 10:
            player["Name"] = "Error"
            continue

        element.click()
        page_source = driver.page_source

        # Pull all the html content for a player from TRN. --Only needed for current season ranks since Selenium isn't required.--
        # source = requests.get(page_source).text --Only needed for current season ranks--

        # Store the html text
        soup = BeautifulSoup(page_source, "lxml")

        # Check if the players ID was incorrect or not tracked on TRN.
        if soup.find("div", id="season-11") is None:
            player["Rank"] = "Invalid ID"
            players.append(player)
            continue

        # Check if account has no reward level table which breaks absolutely everything. --Only needed for current season ranks--
        # else len(soup.find_all("table", class_="card-table items")) < 2: --Only needed for current season ranks--
        else:
            table = (
                soup.find("div", id="season-11").select("table")[0].find_next("tbody")
            )
        # else:
        # Find and store the specific table body we need --Only needed for current season ranks--
        # table = (
        #     soup.find("div", id="season-11").select("table")[1].find_next("tbody") --Only needed for current season ranks--
        # )

        tries = 0
        # Check each <tr> for the standard Standard playlist
        while tries < 10:
            # Check if the <tr> is for the Standard playlist
            if (
                table.find_all_next("tr")[tries]
                .find_all_next("td")[1]
                .text.strip()
                .startswith("Ranked Standard")
            ):
                # Pull the MMR data for the Standard playlist for current season --Only needed for current season ranks--
                # rank = table.find_all_next("tr")[n].find_all_next("td")[3].text --Only needed for current season ranks since number of <td>'s change.
                # Pull the MMR daata for Stadard playlist for past seasons.
                rank = table.find_all_next("tr")[tries].find_all_next("td")[2].text
                break
            else:
                tries += 1
        # If the Standard playlist isn't found, that player hasn't played the Standard playlist.
        if tries == 10:
            player["Rank"] = "Player has not played the Standard Playlist"
            players.append(player)
            continue

        # Remove any excess whitespace from the string
        rank = rank.strip()
        # Remove extra "Standard" text and newline from string --Only needed when pulling from current season--
        # rank = rank[0:5] if rank[4] != "\n" else rank[0:3] --Only needed for current season ranks due to extra text being in the same <td>
        # Store the Standard MMR value for the player
        player["Rank"] = rank
        name = player["Name"]
        # Store the player in the list of players.
        try:
            players.append(player)
            print(f"Player successfully recorded! {name}")
        except:
            print(f"Player failed to record. {name}")

    driver.close()

    # If the player is not signed up on a team, delete that player from the list.
    players[:] = [player for player in players if player["Team"] or player["Inc_Team"]]

    # Sort the players in alphabetical order according to their team name.
    players = sorted(players, key=lambda i: (i["Inc_Team"], i["Team"]))

    # Calculate the average MMR of each team
    average = []
    counter = 0
    fullteam = False
    for player in players:

        if player["Rank"] is int:
            average.append(int(player["Rank"].replace(",", "")))
        # Check for a player with an invalid ID.
        else:
            average.append(950)
        # Check to see if the current player is the last player
        if player["Name"] is players[-1]["Name"]:
            fullteam = True
        # Check to see if the next players team matches
        elif player["Team"] != players[counter + 1]["Team"]:
            fullteam = True
        # Calculate the average MMR of the team
        if fullteam is True:
            player["Team Average"] = int(sum(average) / len(average))
            average = []
            fullteam = False

        counter += 1

    # Create the new .csv file which will included MMR values for each player.
    with open("PwR_MMR.csv", "w", newline="") as new_file:
        fieldnames = ["Name", "Team", "Inc_Team", "ID", "Rank", "Team Average"]

        csv_writer = csv.DictWriter(new_file, fieldnames=fieldnames)

        csv_writer.writeheader()

        for item in players:
            csv_writer.writerow(item)

"""    teams = []
    n = 0
    while n < len(players):
        # Only want teams of 3 or 4
        team = {"Name": players[n]["Team"], "Average": players[n]["Team Average"]}
        teams.append(team)
        n += 1

    teams = sorted(teams, key=lambda i: (i["Average"]), reverse=True)

    # Create new spreadsheet with just teams and average MMR
    with open("PwR_MMR_Teams_Only.csv", "w", newline="") as new_file:
        fieldnames = ["Name", "Average"]

        csv_writer = csv.DictWriter(new_file, fieldnames=fieldnames)

        csv_writer.writeheader()

        for item in teams:
            csv_writer.writerow(item)
"""

# Relevant data: "Short GamerTag", "Playing with Rockets Completed Team", "Playing with Rockets Incomplete Teams", "Connect"

# "Id","Confirmation Number","First Name","Last Name","GamerTag","Email","Phone","City, State","City","State","Zipcode","Country","
# Registered At Date","Registered At Time","Note","Twitch Stream","Twitter Handle","Steam Name","Admin Notes","Checked In","Venue Type","Venue Fee Name",
# "Total Events","Playing with Rockets","Total Owed","Total Paid","Balance",
# "Stripe Transaction IDs","PayPal Transaction IDs","Discounts Received","Discounts On Site","Matcherino"
# ------------------------------------------------------------------------------------------------------------------------

# TO-DO Caclulate the team average MMR and sort the csv from highest average to lowest.
