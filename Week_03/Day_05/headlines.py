import requests
from bs4 import BeautifulSoup


# --------------------------------------------------
# Configuration
# --------------------------------------------------

URL = "https://www.bbc.com/news"

HEADLINE_LIMIT = 5

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 "
        "(Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "(KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


# --------------------------------------------------
# Step 1: Fetch HTML from the website
# --------------------------------------------------

def fetch_news_page():

    """
    Fetch the news webpage.

    Returns:
        str: HTML content if successful.
        None: If the request fails.
    """

    try:

        print("Fetching news website...\n")

        response = requests.get(
            URL,
            headers=HEADERS,
            timeout=10
        )

        # Check HTTP status before parsing.
        response.raise_for_status()

        print("Website fetched successfully!\n")

        return response.text

    except requests.exceptions.RequestException as error:

        print(f"Error fetching website: {error}")

        return None


# --------------------------------------------------
# Step 2: Extract headlines from HTML
# --------------------------------------------------

def extract_headlines(html):

    """
    Extract up to five unique headlines.

    Args:
        html (str): Website HTML content.

    Returns:
        list[str]: Cleaned, unique headlines.
    """

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    # IMPORTANT:
    # Verify this selector by inspecting the website.
    # This is an example selector, not a guaranteed
    # permanent BBC News headline selector.

    headline_elements = soup.select("h2")

    headlines = []

    seen = set()

    for element in headline_elements:

        # Extract text and normalize whitespace.
        headline = " ".join(
            element.get_text(
                separator=" ",
                strip=True
            ).split()
        )

        # Skip empty headlines.
        if not headline:
            continue

        # Skip duplicate headlines.
        if headline in seen:
            continue

        seen.add(headline)

        headlines.append(headline)

        # Stop after collecting five headlines.
        if len(headlines) == HEADLINE_LIMIT:
            break

    return headlines


# --------------------------------------------------
# Step 3: Display headlines
# --------------------------------------------------

def display_headlines(headlines):

    """
    Print numbered headlines.

    Args:
        headlines (list[str]): Extracted headlines.
    """

    if not headlines:

        print("No headlines found.")

        print(
            "Please inspect the website and "
            "verify the CSS selector."
        )

        return

    print("TOP 5 NEWS HEADLINES")
    print("------------------------------")

    for index, headline in enumerate(
        headlines,
        start=1
    ):

        print(f"{index}. {headline}")

    if len(headlines) < HEADLINE_LIMIT:

        print(
            f"\nOnly {len(headlines)} "
            "unique headlines were found."
        )


# --------------------------------------------------
# Step 4: Main application
# --------------------------------------------------

def main():

    """
    Main application entry point.
    """

    html = fetch_news_page()

    if html is None:
        return

    headlines = extract_headlines(html)

    display_headlines(headlines)


# --------------------------------------------------
# Program execution
# --------------------------------------------------

if __name__ == "__main__":

    main()