class Playlist:
    def __init__(self,songs):
        self.songs=songs

    def __len__(self):
        return len(self.songs)

    def __iter__(self):
        return iter(self.songs)

    def __contains__(self,song):
        return song in self.songs
playlist=Playlist(["Song1","Song2","Song3"])
print(len(playlist))  # Output: 3
print("Songs" in playlist)  # Output: True

for song in playlist:
    print(song)  # Output: Song1, Song2, Song3

print("Song4" in playlist)  # Output: False
print("Song2" in playlist)  # Output: True