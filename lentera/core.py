"""Isi lengkap makalah dari CORE (core.ac.uk), agregator repositori akses terbuka.

Dipakai sebagai cadangan ketika PDF makalah tidak ada atau gagal diunduh. Teksnya
diambil lewat kolom `fullText` di API resmi, bukan dengan mengunduh PDF dari
core.ac.uk. CORE hanya memberikan teks itu kepada pengguna terdaftar, jadi tanpa
CORE_API_KEY langkah ini dilewati. Teks hanya dikirim ke Gemini untuk diringkas
dan tidak pernah disimpan atau ditampilkan di situs.

Dokumentasi API: https://api.core.ac.uk/docs/v3
"""

from __future__ import annotations

import difflib
import html
import os
import re
import time
import urllib.parse

from . import http

SEARCH_URL = "https://api.core.ac.uk/v3/search/works/"
WORK_URL = "https://core.ac.uk/works/{id}"

# Di bawah panjang ini teksnya hampir pasti hanya abstrak atau halaman sampul.
MIN_CHARS = 5000
# Ada berkas yang memuat satu terbitan utuh. Judul harus muncul di bagian awal
# supaya teks makalah lain tidak ikut diringkas.
HEAD_CHARS = 6000
# Isi kolom `fullText` jika permintaan dianggap datang dari pengguna yang tidak terdaftar.
NO_ACCESS = "Not available for public API users"


def normalize_doi(value: str | None) -> str:
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", (value or "").strip(), flags=re.I)
    return doi.lower() if doi.startswith("10.") else ""


def _key(text: str) -> str:
    return re.sub(r"[\W_]+", "", html.unescape(text or "").lower())


def same_title(a: str, b: str) -> bool:
    a, b = _key(a), _key(b)
    if not a or not b:
        return False
    return a == b or difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.85


def usable_text(title: str, text: object) -> bool:
    """Teks cukup panjang dan benar-benar dibuka oleh judul makalah ini."""
    if not isinstance(text, str) or len(text) < MIN_CHARS:
        return False
    words = {w for w in re.findall(r"\w+", html.unescape(title).lower()) if len(w) >= 4}
    if not words:
        return False
    head = _key(text[:HEAD_CHARS])
    return sum(w in head for w in words) >= 0.6 * len(words)


class CoreClient:
    def __init__(self, settings: dict, api_key: str | None = None, log=print, sleep=time.sleep):
        self.api_key = (api_key if api_key is not None else os.environ.get("CORE_API_KEY", "")).strip()
        self.batch_size = int(settings.get("batch_size", 20))
        self.delay = float(settings.get("request_delay_seconds", 7))
        self.max_chars = int(settings.get("max_chars", 150_000))
        self.log = log
        self.sleep = sleep
        self.enabled = bool(settings.get("enabled", True)) and bool(self.api_key)
        self._requests = 0

    def _stop(self, reason: str) -> None:
        self.enabled = False
        self.log(f"  [CORE] {reason}, langkah ini dilewati sampai jalankan berikutnya")

    def _search(self, dois: list[str]) -> list[dict] | None:
        """Karya untuk DOI ini, atau None jika CORE tidak bisa menjawab."""
        query = " OR ".join(f'doi:"{d}"' for d in dois)
        # Satu DOI bisa punya beberapa karya, jadi batas hasil dilebihkan.
        url = SEARCH_URL + "?" + urllib.parse.urlencode({"q": query, "limit": min(100, len(dois) * 3)})
        for attempt in range(2):
            if self._requests:
                self.sleep(self.delay)
            self._requests += 1
            try:
                data = http.get_json(
                    url, headers={"Authorization": f"Bearer {self.api_key}"}, timeout=90, retries=2, backoff=10
                )
                results = data.get("results") if isinstance(data, dict) else None
                return [w for w in results or [] if isinstance(w, dict)]
            except http.HttpError as exc:
                if exc.status in (401, 403):
                    self._stop(f"kunci ditolak (HTTP {exc.status})")
                    return None
                if exc.status == 429 and attempt == 0:
                    self.log("  [CORE] batas per menit tercapai, jeda 60 detik")
                    self.sleep(60)
                    continue
                self._stop("jatah permintaan habis" if exc.status == 429 else f"galat HTTP {exc.status}")
                return None
            except Exception as exc:
                self._stop(f"gagal dihubungi ({str(exc)[:100]})")
                return None
        return None

    def find(self, papers: list[dict]) -> tuple[dict[str, dict], set[str]]:
        """Cari isi lengkap untuk daftar makalah.

        Kembalikan ({id: {"text", "url"}}, himpunan id yang berhasil diperiksa).
        Makalah tanpa DOI tidak dicari.
        """
        found: dict[str, dict] = {}
        checked: set[str] = set()
        queue = [(normalize_doi(p.get("doi")), p) for p in papers]
        queue = [(doi, p) for doi, p in queue if doi and '"' not in doi and "\\" not in doi]
        for start in range(0, len(queue), self.batch_size):
            if not self.enabled:
                break
            batch = queue[start:start + self.batch_size]
            works = self._search(list(dict.fromkeys(doi for doi, _ in batch)))
            if works is None:
                break
            if any(str(w.get("fullText")).startswith(NO_ACCESS) for w in works):
                # Jangan ditandai sudah diperiksa: hasilnya bukan "tidak punya isi lengkap".
                self._stop("kunci ini belum diberi akses ke isi lengkap")
                break
            for doi, paper in batch:
                checked.add(paper["id"])
                for work in works:
                    text = work.get("fullText")
                    if (
                        normalize_doi(work.get("doi")) == doi
                        and same_title(paper["title"], work.get("title") or "")
                        and usable_text(paper["title"], text)
                    ):
                        url = WORK_URL.format(id=work["id"]) if str(work.get("id", "")).isdigit() else ""
                        found[paper["id"]] = {"text": text[: self.max_chars], "url": url}
                        break
        return found, checked
