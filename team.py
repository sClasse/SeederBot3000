
class Team:
    
    def __init__(self, name, seed, seedID, players=None):
        self.name = name
        self.seed = seed
        self.seedID = seedID
        self.players = players
        self.rankavg = 0

    def average(self):
        n = 0
        for player in self.players:
            n += 1
            if isinstance(player.rank, int):
                self.rankavg += player.rank
            else:
                continue
        self.rankavg /= len(self.players)
        return
    
    def team_search(self):
        return