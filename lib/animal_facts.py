import random
import re
import subprocess
import requests
from bs4 import BeautifulSoup
from datetime import date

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

HEADERS = {"User-Agent": "Mozilla/5.0"}
CATEGORIES = ["mammals", "birds", "reptiles", "amphibians", "fish", "invertebrates"]


def _scrape_natgeo() -> list[str]:
    """Scrape nat geo kids: one random category, extract bullet facts from animal pages."""
    facts = []
    rng = random.Random(date.today().isoformat() + "natgeo")
    cat = rng.choice(CATEGORIES)
    base = "https://kids.nationalgeographic.com/animals"
    try:
        resp = requests.get(f"{base}/{cat}", timeout=10, headers=HEADERS)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        links = set()
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if f"/animals/{cat}/facts/" in href:
                if not href.startswith("http"):
                    href = "https://kids.nationalgeographic.com" + href
                links.add(href)
        for link in links:
            try:
                resp2 = requests.get(link, timeout=10, headers=HEADERS)
                resp2.raise_for_status()
                soup2 = BeautifulSoup(resp2.text, "html.parser")
                for p in soup2.find_all("p"):
                    text = p.get_text(strip=True)
                    if text.startswith("•") and len(text) > 20:
                        facts.append(text.lstrip("• ").strip())
                    elif 50 < len(text) < 250 and "copyright" not in text.lower():
                        facts.append(text)
            except Exception:
                continue
    except Exception:
        pass
    return facts


def _scrape_discoverwildlife() -> list[str]:
    """Scrape discoverwildlife.com numbered fact paragraphs."""
    facts = []
    try:
        resp = requests.get(
            "https://www.discoverwildlife.com/animal-facts/facts-about-animals",
            timeout=10, headers=HEADERS,
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for p in soup.find_all("p"):
            text = p.get_text(strip=True)
            # Numbered facts like "1. Komodo dragons..." or "23. The..."
            if re.match(r"^\d+\.\s", text) and 40 < len(text) < 500:
                # Strip the number prefix
                fact = re.sub(r"^\d+\.\s*", "", text)
                facts.append(fact)
    except Exception:
        pass
    return facts


def _scrape_factanimal() -> list[str]:
    """Scrape factanimal.com fact paragraphs."""
    facts = []
    try:
        resp = requests.get(
            "https://factanimal.com/animal-facts/",
            timeout=10, headers=HEADERS,
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for p in soup.find_all("p"):
            text = p.get_text(strip=True)
            if 40 < len(text) < 400 and any(w in text.lower() for w in [
                "animal", "species", "can ", "their ", "they ",
            ]):
                facts.append(text)
    except Exception:
        pass
    return facts


SCRAPERS = {
    "https://kids.nationalgeographic.com/animals": _scrape_natgeo,
    "https://www.discoverwildlife.com/animal-facts/facts-about-animals": _scrape_discoverwildlife,
    "https://factanimal.com/animal-facts/": _scrape_factanimal,
}


def get_animal_fact(urls: list[str] = None) -> str:
    """Get a deterministic-per-day random animal fact."""
    rng = random.Random(date.today().isoformat())

    facts = []
    for url in (urls or []):
        scraper = SCRAPERS.get(url)
        if scraper:
            facts.extend(scraper())

    if not facts:
        facts = FALLBACK_FACTS

    raw = rng.choice(facts)
    return _polish(raw)


def _polish(fact: str) -> str:
    """Use Claude CLI to clean up and rephrase the fact for the email."""
    prompt = (
        "You are a deadpan retrofuturistic robot cataloguing organic lifeforms. "
        "Rewrite this animal fact in 1-2 sentences. Be clinical but with dry wit — "
        "like a robot that finds biology genuinely puzzling. No 'beep boop'. "
        "Clean up any scraping artifacts or broken formatting. "
        "Output ONLY the rewritten fact, nothing else.\n\n"
        f"{fact}"
    )
    try:
        result = subprocess.run(
            ["claude", "-p", "--output-format", "text", "--max-turns", "1"],
            input=prompt, capture_output=True, text=True, timeout=30,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass
    return fact
