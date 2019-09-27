# Credit to Isaac (Juptier) for cleaning things up and helping me solve some issues
# TODO -Add missing comments.
# TODO -Remove teams with 2 or less players before uploading to csv
# TODO -Create another csv with teams and teams average only

from bs4 import BeautifulSoup
import requests
import csv

# Open the downloaded .csv file with all attendees information from smash.gg
with open("PwR35.csv", "r") as csv_file:
    csv_reader = csv.DictReader(csv_file)

    # Create a list to store each player's data
    players = []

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

        # Pull all the html content for a player from TRN
        source = requests.get(trnURL).text

        # Store the html text
        soup = BeautifulSoup(source, "lxml")

        # Check if the players ID was incorrect or not tracked on TRN.
        if soup.find("div", id="season-12") is None:
            player["Rank"] = "Invalid ID"
            players.append(player)
            continue

        # Check if account is fresh and has no reward level which breaks absolutely everything.
        elif len(soup.find_all("table", class_="card-table items")) < 2:
            table = (
                soup.find("div", id="season-12").select("table")[0].find_next("tbody")
            )
        else:
            # Find and store the specific table body we need
            table = (
                soup.find("div", id="season-12").select("table")[1].find_next("tbody")
            )

        n = 0
        # Check each <tr> for the standard Standard playlist
        while n < 10:
            # Check if the <tr> is for the Standard playlist
            if (
                table.find_all_next("tr")[n]
                .find_all_next("td")[1]
                .text.strip()
                .startswith("Ranked Standard")
            ):
                # Pull the MMR data for the Standard playlist
                rank = table.find_all_next("tr")[n].find_all_next("td")[3].text
                break
            else:
                n += 1
        # If the Standard playlist isn't found, that player hasn't played the Standard playlist.
        if n == 10:
            player["Rank"] = "Player has not played the Standard Playlist"
            players.append(player)
            continue

        # Remove any excess whitespace from the string
        rank = rank.strip()
        # Remove extra "Standard" text and newline from string
        rank = rank[0:5] if rank[4] != "\n" else rank[0:3]
        # Store the Standard MMR value for the player
        player["Rank"] = rank

        # Store the player in the list of players.
        players.append(player)

    # If the player is not signed up on a team, delete that player from the list.
    players[:] = [player for player in players if player["Team"] or player["Inc_Team"]]

    # Sort the players in alphabetical order according to their team name.
    players = sorted(players, key=lambda i: (i["Inc_Team"], i["Team"]))

    # Calculate the average MMR of each team
    average = []
    counter = 0
    fullteam = False
    for player in players:
        # Check for a player with an invalid ID.
        if player["Rank"] is "Invalid ID":
            average.append(950)
        # Check for a player with an inactive Standard playist
        elif player["Rank"].startswith("Player"):
            average.append(950)
        else:
            average.append(int(player["Rank"].replace(",", "")))

        if player["Team"] is players[-1]["Team"]:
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
