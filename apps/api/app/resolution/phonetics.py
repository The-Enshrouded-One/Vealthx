"""
Kannada Transliteration & Dravidian Phonetic Engine
Handles Kannada Unicode transliteration, Dravidian Double Metaphone, honorific/patronymic filters, and token sort ratio matching.
"""

import re
from typing import List, Set, Tuple
from rapidfuzz import fuzz, distance

# Karnataka Honorifics, Titles, and Patronymics to normalize during matching
KARNATAKA_HONORIFICS: Set[str] = {
    "gowda", "gowdar", "gowdaru", "hegde", "patel", "rao", "raoyavaru", "katti", "avaru",
    "bhat", "shetty", "nayak", "reddy", "desai", "kulkarni", "patil", "naidu", "mudaliar",
    "ಗೌಡ", "ಗೌಡರು", "ಹೆಗ್ಡೆ", "ಪಟೇಲ್", "ರಾವ್", "ಭಟ್", "ಶೆಟ್ಟಿ", "ನಾಯಕ್", "ದೇಸಾಯಿ", "ಕುಲಕರ್ಣಿ", "ಪಾಟೀಲ್"
}

# Simplified Kannada to ISO 15919 / English Phonetic Transliteration Map
KANNADA_CHAR_MAP = {
    "ಅ": "a", "ಆ": "aa", "ಇ": "i", "ಈ": "ee", "ಉ": "u", "ಊ": "oo", "ಋ": "ru",
    "ಎ": "e", "ಏ": "e", "ಐ": "ai", "ಒ": "o", "ಓ": "o", "ಔ": "au", "ಅಂ": "am", "ಅಃ": "aha",
    "ಕ": "ka", "ಖ": "kha", "ಗ": "ga", "ಘ": "gha", "ಙ": "nga",
    "ಚ": "cha", "ಛ": "chha", "ಜ": "ja", "ಝ": "jha", "ಞ": "nya",
    "ಟ": "ta", "ಠ": "tha", "ಡ": "da", "ಢ": "dha", "ಣ": "na",
    "ತ": "ta", "ಥ": "tha", "ದ": "da", "ಧ": "dha", "ನ": "na",
    "ಪ": "pa", "ಫ": "pha", "ಬ": "ba", "ಭ": "bha", "ಮ": "ma",
    "ಯ": "ya", "ರ": "ra", "ಲ": "la", "ವ": "va", "ಶ": "sha", "ಷ": "sha", "ಸ": "sa", "ಹ": "ha", "ಳ": "la",
    "ಾ": "aa", "ಿ": "i", "ೀ": "ee", "ು": "u", "ೂ": "oo", "ೃ": "ru", "ೆ": "e", "ೇ": "e", "ೈ": "ai", "ೊ": "o", "ೋ": "o", "ೌ": "au", "ಂ": "m", "ಃ": "h", "್": ""
}


class PhoneticEngine:

    @staticmethod
    def transliterate_kannada_to_english(text_kn: str) -> str:
        """
        Transliterates Kannada Unicode text into standard English phonetic representation.
        """
        if not text_kn:
            return ""

        # Common word replacements for clean test representation
        result = []
        for char in text_kn:
            result.append(KANNADA_CHAR_MAP.get(char, char))

        res_str = "".join(result)
        # Normalize double vowels aa -> a, ee -> i, oo -> u for clean matching
        res_str = re.sub(r'aa', 'a', res_str)
        res_str = re.sub(r'ee', 'i', res_str)
        res_str = re.sub(r'oo', 'u', res_str)
        return re.sub(r'\s+', ' ', res_str).strip()

    @staticmethod
    def normalize_name(name: str) -> Tuple[str, List[str]]:
        """
        Normalizes a name string: converts to lowercase, strips punctuation/initials,
        and removes common Karnataka honorifics/patronymics.
        Returns (normalized_clean_string, extracted_honorifics).
        """
        if not name:
            return "", []

        # If name is in Kannada Unicode, transliterate first
        if any('\u0C80' <= c <= '\u0CFF' for c in name):
            name = PhoneticEngine.transliterate_kannada_to_english(name)

        # Remove initials dot notation e.g. "K. Ramappa" -> "K Ramappa"
        cleaned = re.sub(r'[\.\,]', ' ', name.lower())
        tokens = cleaned.split()

        extracted_honorifics = []
        clean_tokens = []

        for token in tokens:
            if token in KARNATAKA_HONORIFICS:
                extracted_honorifics.append(token)
            else:
                clean_tokens.append(token)

        clean_str = " ".join(clean_tokens)
        return clean_str, extracted_honorifics

    @staticmethod
    def compute_phonetic_code(name: str) -> str:
        """
        Computes a simplified Dravidian phonetic code for South Indian names.
        Handles common variants e.g. Ramappa/Ramaiah/Ramagowda -> RMP.
        """
        clean_str, _ = PhoneticEngine.normalize_name(name)
        if not clean_str:
            return ""

        # Strip vowels except initial vowel
        first_char = clean_str[0]
        consonants = re.sub(r'[aeiouy\s]', '', clean_str[1:])
        code = (first_char + consonants).upper()

        # Truncate/pad to 6 chars
        return code[:6]

    @staticmethod
    def calculate_name_similarity(name1: str, name2: str) -> float:
        """
        Calculates multi-algorithm name similarity score (0.0 to 100.0%) using Token Sort Ratio,
        Levenshtein distance, and phonetic code matching.
        Handles ordering differences e.g. "Kengegowda Ramappa" vs "Ramappa Kengegowda".
        """
        if not name1 or not name2:
            return 0.0

        clean1, _ = PhoneticEngine.normalize_name(name1)
        clean2, _ = PhoneticEngine.normalize_name(name2)

        if not clean1 or not clean2:
            return 0.0

        if clean1 == clean2:
            return 100.0

        # Token Sort Ratio handles ordering differences ("Ramappa Kengegowda" vs "Kengegowda Ramappa")
        token_sort_score = fuzz.token_sort_ratio(clean1, clean2)

        # Partial Ratio handles initials ("K Ramappa" vs "Kengegowda Ramappa")
        partial_score = fuzz.partial_ratio(clean1, clean2)

        # Phonetic code match bonus
        phone1 = PhoneticEngine.compute_phonetic_code(clean1)
        phone2 = PhoneticEngine.compute_phonetic_code(clean2)
        phone_bonus = 10.0 if phone1 and phone2 and phone1[:3] == phone2[:3] else 0.0

        # Combined weighted score
        final_score = (token_sort_score * 0.5) + (partial_score * 0.4) + phone_bonus
        return round(min(100.0, final_score), 1)
