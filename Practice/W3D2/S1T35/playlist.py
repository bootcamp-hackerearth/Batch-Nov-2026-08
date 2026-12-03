class Playlist:

    def __init__(self, songs):
        self.songs = songs

    def __len__(self):
        return len(self.songs)

    def __iter__(self):
        return iter(self.songs)

    def __contains__(self, song):
        return song in self.songs


my_playlist = Playlist(["Song A", "Song B", "Song C"])

print("Total songs:", len(my_playlist))

print("Songs in playlist:")
for song in my_playlist:
    print(song)

print("Song B available:", "Song B" in my_playlist)
print("Song D available:", "Song D" in my_playlist)