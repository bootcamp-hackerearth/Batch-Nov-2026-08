from collections import namedtuple

Player = namedtuple("Player", ["name", "score"])

players = [
    Player("Arun", 80),
    Player("Priya", 95),
    Player("Kumar", 70),
    Player("Ravi", 90)
]

leaderboard = sorted(players, key=lambda x: x.score, reverse=True)

print("LEADERBOARD")

for player in leaderboard:
    print(player.name, "-", player.score)