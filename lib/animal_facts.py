import random
import requests
from bs4 import BeautifulSoup

FALLBACK_FACTS = [
    "A group of flamingos is called a 'flamboyance'.",
    "Octopuses have three hearts and blue blood.",
    "Sea otters hold hands while sleeping so they don't drift apart.",
    "A snail can sleep for three years.",
    "Elephants are the only animals that can't jump.",
    "A shrimp's heart is in its head.",
    "Dolphins sleep with one eye open.",
    "Butterflies taste with their feet.",
    "Cows have best friends and get stressed when separated.",
    "Honey bees can recognize human faces.",
    "Tardigrades can survive in the vacuum of space.",
    "Mantis shrimp can punch at the speed of a .22 caliber bullet.",
    "Axolotls can regenerate their brain.",
]


def get_animal_fact(urls: list[str] = None) -> str:
    """Scrape a random animal fact from configured URLs, fallback to hardcoded list."""
    if urls:
        random.shuffle(urls)
        for url in urls:
            try:
                resp = requests.get(url, timeout=10, headers={"User-Agent": "PaperPusher/1.0"})
                resp.raise_for_status()
                soup = BeautifulSoup(resp.text, "html.parser")

                # Try to find list items or paragraphs with animal-related content
                candidates = []
                for el in soup.find_all(["li", "p"]):
                    text = el.get_text(strip=True)
                    if 20 < len(text) < 300:
                        candidates.append(text)

                if candidates:
                    return random.choice(candidates)
            except Exception:
                continue

    return random.choice(FALLBACK_FACTS)
