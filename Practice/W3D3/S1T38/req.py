
import requests

url = "https://dummyjson.com/products/1"

try:
    response = requests.get(url)

    data = response.json()

    print("ID:", data["id"])
    print("Title:", data["title"])
    print("Body:", data["body"])

except:
    print("Something went wrong")
