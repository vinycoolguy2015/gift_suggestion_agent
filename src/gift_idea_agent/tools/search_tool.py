import os
import re
import requests
from crewai.tools import BaseTool


SITES = [
    "amazon.in",
    "flipkart.com",
    "firstcry.com",
    "myntra.com",
    "hamleys.in",
    "toysrus.co.in",
    "crossword.in",
]

PRODUCT_URL_PATTERNS = {
    "amazon.in": r"amazon\.in/(.*/)?(dp|gp/product)/[A-Z0-9]{10}",
    "flipkart.com": r"flipkart\.com/.+/p/",
    "firstcry.com": r"firstcry\.com/.+\d{5,}\.html",
    "myntra.com": r"myntra\.com/.+/\d{5,}/buy",
    "hamleys.in": r"hamleys\.in/.+",
    "toysrus.co.in": r"toysrus\.co\.in/.+",
    "crossword.in": r"crossword\.in/.+",
}

CATEGORY_INDICATORS = [
    "/s?k=", "/s?", "/search?", "/category/", "/categories/",
    "/store/", "/browse/", "/b?", "/b/", "/deals/", "/offers/",
    "/wishlist/", "/cart", "/account/", "/help/", "/gp/help",
    "/ap/signin", "/review/", "/ask/", "/registry/",
]


def is_product_page(url: str, site: str) -> bool:
    for indicator in CATEGORY_INDICATORS:
        if indicator in url:
            return False

    pattern = PRODUCT_URL_PATTERNS.get(site)
    if pattern:
        return bool(re.search(pattern, url))

    return True


def extract_rating(item: dict) -> float | None:
    rich_snippet = item.get("richSnippet", {})
    top = rich_snippet.get("top", {})
    if "rating" in top:
        try:
            return float(top["rating"])
        except (ValueError, TypeError):
            pass

    rating_val = item.get("rating")
    if rating_val:
        try:
            return float(rating_val)
        except (ValueError, TypeError):
            pass

    snippet = item.get("snippet", "") + " " + item.get("title", "")
    rating_match = re.search(r"(\d\.?\d?)\s*(?:out of 5|/5|★|stars?)", snippet)
    if rating_match:
        try:
            return float(rating_match.group(1))
        except (ValueError, TypeError):
            pass

    return None


MIN_RATING = 4.0


def search_site(api_key: str, query: str, site: str, num: int = 10) -> list[dict]:
    search_query = f"site:{site} {query}"

    response = requests.post(
        "https://google.serper.dev/search",
        headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
        json={"q": search_query, "gl": "in", "hl": "en", "num": num},
    )

    if response.status_code != 200:
        return []

    data = response.json()
    results = []

    for item in data.get("organic", []):
        link = item.get("link", "")
        if not is_product_page(link, site):
            continue

        rating = extract_rating(item)
        if rating is not None and rating < MIN_RATING:
            continue

        results.append({
            "title": item.get("title", ""),
            "link": link,
            "snippet": item.get("snippet", ""),
            "price": item.get("price", ""),
            "rating": rating,
            "site": site,
        })

    return results


class SiteSearchTool(BaseTool):
    name: str = "Site Search"
    description: str = (
        "Searches a specific e-commerce website using Google via Serper API. "
        "Pass a search query and the site domain. "
        "Available sites: amazon.in, flipkart.com, firstcry.com, myntra.com, "
        "hamleys.in, toysrus.co.in, crossword.in. "
        "Returns only direct product page links (filters out category/listing pages)."
    )

    def _run(self, query: str, site: str = "amazon.in") -> str:
        api_key = os.environ.get("SERPER_API_KEY")
        if not api_key:
            return "Error: SERPER_API_KEY not set in environment variables."

        results = search_site(api_key, query, site, num=10)

        if not results:
            return f"No product pages found on {site} for: {query}"

        output = f"Product results from {site} (only rated 4+ stars):\n\n"
        for i, r in enumerate(results, 1):
            output += f"{i}. {r['title']}\n"
            if r["rating"]:
                output += f"   Rating: {r['rating']}⭐\n"
            if r["price"]:
                output += f"   Price: {r['price']}\n"
            output += f"   Link: {r['link']}\n"
            output += f"   {r['snippet']}\n\n"

        return output


class MultiSiteSearchTool(BaseTool):
    name: str = "Multi Site Search"
    description: str = (
        "Searches across ALL major e-commerce websites at once for gift ideas. "
        "Pass a search query and it will search Amazon, Flipkart, FirstCry, "
        "Myntra, Hamleys, ToysRUs, and Crossword. "
        "Returns only direct product page links (filters out category/listing/search pages)."
    )

    def _run(self, query: str) -> str:
        api_key = os.environ.get("SERPER_API_KEY")
        if not api_key:
            return "Error: SERPER_API_KEY not set in environment variables."

        all_results = []

        for site in SITES:
            try:
                results = search_site(api_key, query, site, num=5)
                all_results.extend(results)
            except Exception:
                continue

        if not all_results:
            return f"No product pages found across any site for: {query}"

        output = f"Product results for: {query} (only rated 4+ stars)\n{'=' * 50}\n\n"
        for i, r in enumerate(all_results, 1):
            output += f"{i}. [{r['site']}] {r['title']}\n"
            if r["rating"]:
                output += f"   Rating: {r['rating']}⭐\n"
            if r["price"]:
                output += f"   Price: {r['price']}\n"
            output += f"   Link: {r['link']}\n"
            output += f"   {r['snippet']}\n\n"

        return output
