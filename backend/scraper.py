"""
scraper.py – Scrapes the NIST University website and returns structured chunks.

Pages targeted:
  • Home / About
  • Admissions
  • Courses / Programs
  • Departments
  • Fee Structure
  • Placements
  • Faculty
  • Hostel
  • Contact
"""

import time
import logging
import re
from dataclasses import dataclass, field
from typing import List, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_fixed

logger = logging.getLogger(__name__)

# ─── Data class ───────────────────────────────────────────────────────────────

@dataclass
class ScrapedPage:
    url: str
    title: str
    content: str          # clean text
    section: str          # e.g. "admissions", "courses"
    chunks: List[str] = field(default_factory=list)


# ─── Target URLs ──────────────────────────────────────────────────────────────

DEFAULT_URLS = [
    # Main sections — update these once you confirm actual paths on nist.edu
    ("home",        "https://nist.edu"),
    ("about",       "https://nist.edu/about"),
    ("admissions",  "https://nist.edu/admissions"),
    ("courses",     "https://nist.edu/programs"),
    ("departments", "https://nist.edu/departments"),
    ("fees",        "https://nist.edu/fee-structure"),
    ("placements",  "https://nist.edu/placements"),
    ("faculty",     "https://nist.edu/faculty"),
    ("hostel",      "https://nist.edu/hostel"),
    ("contact",     "https://nist.edu/contact"),
    # Extra useful pages
    ("research",    "https://nist.edu/research"),
    ("library",     "https://nist.edu/library"),
    ("sports",      "https://nist.edu/sports"),
    ("events",      "https://nist.edu/events"),
]

# Tags to completely strip (no useful text content)
STRIP_TAGS = {"script", "style", "noscript", "iframe", "footer", "nav",
              "header", "aside", "meta", "link", "form", "button"}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; NISTHelpdesk-Bot/1.0; "
        "+https://github.com/nist-helpdesk)"
    )
}

# ─── Scraper class ────────────────────────────────────────────────────────────

class NISTScraper:
    def __init__(self, base_url: str = "https://nist.edu", delay: float = 1.5):
        self.base_url = base_url.rstrip("/")
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update(HEADERS)

    # ------------------------------------------------------------------
    @retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
    def _fetch(self, url: str) -> Optional[str]:
        try:
            resp = self.session.get(url, timeout=15)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as exc:
            logger.warning(f"[scraper] fetch failed {url}: {exc}")
            return None

    # ------------------------------------------------------------------
    @staticmethod
    def _clean(soup: BeautifulSoup) -> str:
        for tag in soup.find_all(STRIP_TAGS):
            tag.decompose()

        # Collapse whitespace
        text = soup.get_text(separator="\n")
        lines = [line.strip() for line in text.splitlines()]
        lines = [l for l in lines if l and len(l) > 2]
        return "\n".join(lines)

    # ------------------------------------------------------------------
    @staticmethod
    def _title(soup: BeautifulSoup, fallback: str) -> str:
        tag = soup.find("title")
        if tag:
            return tag.get_text(strip=True)
        h1 = soup.find("h1")
        if h1:
            return h1.get_text(strip=True)
        return fallback

    # ------------------------------------------------------------------
    @staticmethod
    def _chunk(text: str, max_chars: int = 800, overlap: int = 100) -> List[str]:
        """
        Split text into overlapping chunks for embedding.
        We split on paragraph boundaries first, then hard-cut if needed.
        """
        paragraphs = re.split(r"\n{2,}", text)
        chunks: List[str] = []
        current = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if len(current) + len(para) < max_chars:
                current += ("\n" if current else "") + para
            else:
                if current:
                    chunks.append(current)
                    # Overlap: carry last `overlap` chars into next chunk
                    current = current[-overlap:] + "\n" + para if overlap else para
                else:
                    # Single paragraph longer than max_chars → hard split
                    for i in range(0, len(para), max_chars - overlap):
                        chunks.append(para[i:i + max_chars])
                    current = ""

        if current:
            chunks.append(current)

        return [c for c in chunks if len(c.strip()) > 30]

    # ------------------------------------------------------------------
    def scrape_url(self, url: str, section: str) -> Optional[ScrapedPage]:
        logger.info(f"[scraper] → {url}")
        html = self._fetch(url)
        if not html:
            return None

        soup = BeautifulSoup(html, "lxml")
        title = self._title(soup, section)
        content = self._clean(soup)

        page = ScrapedPage(
            url=url,
            title=title,
            content=content,
            section=section,
            chunks=self._chunk(content),
        )
        logger.info(f"[scraper] ✓ {title!r} – {len(page.chunks)} chunks")
        return page

    # ------------------------------------------------------------------
    def scrape_all(
        self,
        targets: Optional[List[tuple]] = None,
        delay: Optional[float] = None,
    ) -> List[ScrapedPage]:
        targets = targets or DEFAULT_URLS
        delay = delay if delay is not None else self.delay
        pages: List[ScrapedPage] = []

        for section, url in targets:
            page = self.scrape_url(url, section)
            if page:
                pages.append(page)
            time.sleep(delay)

        logger.info(f"[scraper] Done – {len(pages)} pages, "
                    f"{sum(len(p.chunks) for p in pages)} total chunks")
        return pages


# ─── Fallback seed data ───────────────────────────────────────────────────────
# Used when the live site is unreachable (dev mode / rate-limited).

SEED_DATA: List[dict] = [
    {
        "section": "about",
        "url": "https://nist.edu/about",
        "title": "About NIST – National Institute of Science & Technology",
        "content": (
            "NIST (National Institute of Science and Technology) is a premier autonomous "
            "institution located in Berhampur, Odisha, India. Established in 1996, NIST is "
            "affiliated to Biju Patnaik University of Technology (BPUT) and approved by AICTE. "
            "The institute offers undergraduate, postgraduate, and doctoral programmes in "
            "Engineering, Technology, Management, and Science. NIST is NAAC accredited and "
            "consistently ranks among the top private engineering colleges in Odisha."
        ),
    },
    {
        "section": "admissions",
        "url": "https://nist.edu/admissions",
        "title": "Admissions – NIST University",
        "content": (
            "Admissions to B.Tech programmes at NIST are through JEE Main rank / OJEE rank. "
            "Candidates must have passed 10+2 with Physics, Chemistry, and Mathematics with a "
            "minimum aggregate of 45% (40% for SC/ST). M.Tech admissions are through GATE "
            "score. MBA admissions are through CAT / MAT / XAT / OJEE (MBA). "
            "The admission process involves: 1) Online application on the NIST portal, "
            "2) Counselling based on rank, 3) Document verification, 4) Fee payment and "
            "seat confirmation. Important dates are announced on the official website. "
            "For NRI and management quota seats, contact the admissions office directly."
        ),
    },
    {
        "section": "courses",
        "url": "https://nist.edu/programs",
        "title": "Programmes Offered – NIST University",
        "content": (
            "Undergraduate (B.Tech) programmes: Computer Science & Engineering (CSE), "
            "Electronics & Communication Engineering (ECE), Electrical Engineering (EE), "
            "Mechanical Engineering (ME), Civil Engineering (CE), Information Technology (IT), "
            "CSE (AI & ML), CSE (Data Science), CSE (Cyber Security). "
            "Postgraduate (M.Tech) programmes: VLSI Design, Computer Science, Structural "
            "Engineering, Power Systems. "
            "Management: MBA (2-year full-time). "
            "Science: M.Sc in Physics, Chemistry, Mathematics. "
            "Doctoral: Ph.D in various engineering and science disciplines. "
            "All B.Tech programmes are 4 years (8 semesters). Duration of M.Tech is 2 years."
        ),
    },
    {
        "section": "fees",
        "url": "https://nist.edu/fee-structure",
        "title": "Fee Structure – NIST University",
        "content": (
            "B.Tech Fee Structure (Approximate per year): "
            "Tuition Fee: ₹85,000 – ₹95,000 per annum depending on branch. "
            "Development Fee: ₹10,000 per annum. "
            "Hostel Fee: ₹60,000 – ₹70,000 per annum (including mess). "
            "Total approximate cost per year: ₹1,55,000 – ₹1,75,000. "
            "Scholarship: Merit scholarships available for students with top ranks. "
            "SC/ST students may avail Government of Odisha post-matric scholarship. "
            "Fee payment can be made online via NIST's ERP portal. "
            "Contact accounts@nist.edu for exact fee details for the current academic year."
        ),
    },
    {
        "section": "placements",
        "url": "https://nist.edu/placements",
        "title": "Placements – NIST University",
        "content": (
            "NIST has a dedicated Training and Placement Cell. "
            "Average placement rate: 90%+ for eligible students. "
            "Top recruiters include: TCS, Infosys, Wipro, HCL, Cognizant, Capgemini, "
            "Accenture, Amazon, Microsoft, Mindtree, L&T Infotech, Deloitte, IBM, Hexaware. "
            "Highest package offered: ₹28 LPA. Average package: ₹4.5 – ₹6 LPA. "
            "Pre-placement training includes aptitude, coding, communication, and mock interviews. "
            "For internship and placement queries contact: placement@nist.edu"
        ),
    },
    {
        "section": "departments",
        "url": "https://nist.edu/departments",
        "title": "Departments – NIST University",
        "content": (
            "NIST has the following academic departments: "
            "1. Department of Computer Science & Engineering – Focus areas: AI, ML, Cloud, Cyber Security. "
            "2. Department of Electronics & Communication Engineering – Focus: VLSI, Embedded Systems, IoT. "
            "3. Department of Electrical Engineering – Focus: Power Systems, Smart Grid, Renewable Energy. "
            "4. Department of Mechanical Engineering – Focus: CAD/CAM, Thermal, Manufacturing. "
            "5. Department of Civil Engineering – Focus: Structural, Environmental, Transportation. "
            "6. Department of Basic Science & Humanities – Physics, Chemistry, Maths, English. "
            "7. Department of Management Studies – MBA, Entrepreneurship. "
            "Each department is equipped with modern laboratories and research facilities."
        ),
    },
    {
        "section": "faculty",
        "url": "https://nist.edu/faculty",
        "title": "Faculty – NIST University",
        "content": (
            "NIST has over 200 highly qualified faculty members. "
            "More than 60% of faculty hold Ph.D degrees from reputed institutes including IITs and NITs. "
            "Faculty are actively involved in research, publications, and consultancy projects. "
            "NIST encourages faculty development through FDPs, workshops, and international collaborations. "
            "For faculty directory and contact: visit the respective department pages on the NIST website."
        ),
    },
    {
        "section": "hostel",
        "url": "https://nist.edu/hostel",
        "title": "Hostel & Accommodation – NIST University",
        "content": (
            "NIST provides separate hostel facilities for boys and girls. "
            "Boys hostels: 4 blocks with a total capacity of 1200+ students. "
            "Girls hostel: 2 blocks with a total capacity of 600+ students. "
            "Facilities: Wi-Fi, 24/7 security, common room, gym, medical facility, "
            "reading room, cafeteria, and laundry service. "
            "Mess provides vegetarian and non-vegetarian meals. "
            "Hostel fee: Approximately ₹60,000 – ₹70,000 per annum (including mess). "
            "Hostel allotment is done at the time of admission on a first-come-first-served basis. "
            "Contact: hostel@nist.edu"
        ),
    },
    {
        "section": "contact",
        "url": "https://nist.edu/contact",
        "title": "Contact – NIST University",
        "content": (
            "NIST University (National Institute of Science & Technology) "
            "Palur Hills, Berhampur – 761 008, Odisha, India. "
            "Phone: +91-680-2492010 / 2492011 "
            "Fax: +91-680-2492085 "
            "Email: info@nist.edu | admissions@nist.edu | placement@nist.edu "
            "Website: https://nist.edu "
            "Admissions Office: +91-680-2492010 (Mon–Sat, 9 AM – 5 PM) "
            "For emergencies contact the campus security: +91-680-2492000"
        ),
    },
]
