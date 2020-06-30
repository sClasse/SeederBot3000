class Player:
    
    current_season = "season-14"
    
    def __init__(self, name, accounts):
        self.name = name
        self.accounts = accounts
        if "steam" in self.accounts:
            self.platform = "steam"
            self.platform_id = self.accounts["steam"]["value"]
        elif "psn" in self.accounts:
            self.platform = "ps"
            self.platform_id = self.accounts["psn"]["value"]
        elif "xboxlive" in self.accounts:
            self.platform = "xbox"
            self.platform_id = self.accounts["xboxlive"]["value"]
        else:
            self.platform = None
            self.platform_id = None
        self.rank = None
    
    
    def parse_rank(self, soupy):
        # Sometimes TRN spits out an empty list.
        if not self.rank:
            self.rank = 1
            return
        
        # Check if the players ID was incorrect or not tracked on TRN.
        if soupy.find("div", id=Player.current_season) is None:
            self.rank = "Invalid ID"
            return
    
        # Check for displayed reward level table or not
        try:
            table = (
                soupy.find("div", id=Player.current_season)
                .select("table")[1]
                .find_next("tbody")
            )
        except:
            table = (
                soupy.find("div", id=Player.current_season)
                .select("table")[0]
                .find_next("tbody")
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
                self.rank = table.find_all_next("tr")[n].find_all_next("td")[3].text
                break
            else:
                n += 1
        # If the Standard playlist isn't found, that player hasn't played the Standard playlist.
        if n == 10:
            self.rank = "Player has not played the Standard Playlist"
            return
    
        # Remove any excess whitespace from the string
        self.rank = self.rank.strip()
        # Remove extra "Standard" text and newline from string
        self.rank = self.rank[0:5] if self.rank[4] != "\n" else self.rank[0:3]
        # Change rank from string to int
        self.rank = self.rank.replace(",", "")
        # Convert string to integer.
        self.rank = int(self.rank)
        return
    
    
    
    def rank_check(self):
        "Check peak rank via DB."
        
        return