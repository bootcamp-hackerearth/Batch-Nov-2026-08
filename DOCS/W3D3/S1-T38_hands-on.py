from itertools import islice
import requests


def even(num):

    for i in range(0, num+1,2):
        yield i

def fibanocci(num):
    a,b=0,1
    count=0
    while count!=num:
        yield a
        a,b=b, a+b
        count+=1

def readlines(path):
    with open(path) as f:
        a=f.readline()
        yield a.strip()





def fetch_data():
    url='https://jsonplaceholder.typicode.com/possts/1'
    try:
        resp=requests.get(url)
        resp.raise_for_status()
        data=resp.json()
        print('title: ', data['title'])
    except requests.RequestException as err:
        print("api error: ", err)


print(list(even(20)))
print(list(islice(fibanocci(20),10)))
print(next((readlines('scores.txt'))))

print(fetch_data())