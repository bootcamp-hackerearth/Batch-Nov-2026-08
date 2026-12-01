
class Playlist:
    def __init__(self, songs):
        self.songs = songs

    def __len__(self):
        return len(self.songs)

    def __iter__(self):
        return iter(self.songs)

    def __contains__(self, song):
        return song in self.songs


playlist = Playlist([
    "Shape of You",
    "Perfect",
    "Believer",
    "Memories"
])

print("Total songs:", len(playlist))

print("Is Perfect available?", "Perfect" in playlist)

print("Playlist songs:")

for song in playlist:
    print(song)
