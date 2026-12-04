import requests


def fetch_post():
    url = "https://jsonplaceholder.typicode.com/posts/1"

    try:
        response = requests.get(url, timeout=10)

        response.raise_for_status()

        data = response.json()

        print("API Response Details")
        print("--------------------")
        print("Post ID:", data["id"])
        print("User ID:", data["userId"])
        print("Title:", data["title"])
        print("Body:", data["body"])

    except requests.exceptions.Timeout:
        print("Error: Request timed out.")

    except requests.exceptions.ConnectionError:
        print("Error: Unable to connect to the API.")

    except requests.exceptions.HTTPError as error:
        print("HTTP Error:", error)

    except requests.exceptions.RequestException as error:
        print("Request Error:", error)

    except ValueError:
        print("Error: Invalid JSON response.")


# Main program
fetch_post()