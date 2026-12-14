# from itertools import islice



# def even(num):
#     # generator yields even numbers 1 by 1
#     for i in range(0, num+1, 2):
#         yield i


# def fibanocci(num):
#     a, b=0, 1
#     count=0
#     while count!=num:
#         yield a
#         a, b=b, a+b
#         count+=1

from pathlib import Path
import requests

def readlines(path):
    # context manager closes file automatically + generator reads 1 line at a time
    with open(path, "r", encoding="utf-8") as f:
        for a in f.readlines():
            yield a.strip()

def fetch_data(url):
    # requests client with timeout and error fallback
    try:
        resp=requests.get(url, timeout=5)
        resp.raise_for_status()
        data=resp.json()
        return data["title"]
    except requests.RequestException as err:
        print("api error:", err)
        return "fallback: offline or bad url"


# print("evens:", list(even(20)))
# print("fib:", list(islice(fibanocci(20), 10)))

scores_file=Path("/home/ni8stalker/SKILL_ASSIST/project_git/Batch-Nov-2026-08/demo/scores.txt")
print("file lines:", list(readlines(scores_file)))

# with open(scores_file, 'r') as f:
#     a=[a.strip() for  a in f.readlines()]
# print(a)
print("good api:", fetch_data("https://jsonplaceholder.typicode.com/posts/1"))
print("bad api:", fetch_data("https://jsonplaceholder.typicode.com/bad_path"))
