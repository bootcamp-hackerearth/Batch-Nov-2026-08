from collections import Counter, defaultdict, namedtuple


from pathlib import Path

def count_characters(text: str):
    counts=Counter(text)
    print('character counts:', dict(counts))


# count_characters("banana")


def group_records():
    records=[('cash', 50000),('card', 15000),('upi', 30000)]

    grouped=defaultdict(int)
    for method, amount in records:
        grouped[method]=(amount)

    print("GRouped tenders: ", dict(grouped))
    print(grouped['abel'])


# group_records()




def top_10_words(filepath: str):
    text=Path(filepath).read_text(encoding='utf-8').lower()
    words= [w.strip(",.~?:;\"'()-") for w in text.split() if w.strip(".,;:'\"()-")]
    top_10=Counter(words).most_common(10)
    print('Top 10 words:', top_10)

# top_10_words('/home/ni8stalker/SKILL_ASSIST/project_git/Batch-Nov-2026-08/notes/W1D7/top_10.txt')


def show_leaderboard():
    Player=namedtuple('Player',['name','score'])
    players=[
        Player('abel',99),
        Player('bob',123),
        Player('charlie',56)
    ]
    players=sorted(players,key=lambda p: p.score,reverse=True)
    for i, j in enumerate(players,1):
        print(f'{i}.{j.name} - {j.score}')

show_leaderboard()