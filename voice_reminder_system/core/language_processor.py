"""
Multilingual text processing system for Hindi, Marwadi, and English.
Handles language detection, text preprocessing, and phonetic mapping.
"""

import re
import unicodedata
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class Language(Enum):
    """Supported languages."""
    ENGLISH = "en"
    HINDI = "hi"
    MARWADI = "mwr"


@dataclass
class ProcessedText:
    """Container for processed text with metadata."""
    original_text: str
    processed_text: str
    detected_language: Language
    confidence: float
    phonetic_mapping: Optional[str] = None


class LanguageDetector:
    """Detects language based on character sets and patterns."""
    
    def __init__(self):
        # Unicode ranges for different scripts
        self.script_ranges = {
            'devanagari': (0x0900, 0x097F),  # Hindi/Marwadi
            'latin': (0x0041, 0x007A),       # English (basic)
            'latin_extended': (0x00C0, 0x024F)  # Extended Latin
        }
        
        # Common Hindi words for detection
        self.hindi_indicators = {
            'है', 'का', 'की', 'के', 'में', 'से', 'को', 'और', 'यह', 'वह',
            'एक', 'दो', 'तीन', 'चार', 'पांच', 'दवा', 'दवाई', 'गोली'
        }
        
        # Common Marwadi words/patterns
        self.marwadi_indicators = {
            'रो', 'री', 'रा', 'घणो', 'घणी', 'थारो', 'थारी', 'म्हारो', 'म्हारी',
            'दवाई', 'गोळी', 'खाणो', 'पीणो', 'सुबह', 'सांझ', 'गयो', 'हो गयो',
            'अच्छो', 'बुरो', 'काम', 'समय', 'होगो', 'करणो', 'आणो', 'जाणो'
        }
        
        # Common English medical/reminder words
        self.english_indicators = {
            'medicine', 'tablet', 'pill', 'dose', 'morning', 'evening', 'night',
            'take', 'eat', 'drink', 'time', 'reminder', 'medication', 'capsule'
        }
    
    def detect_language(self, text: str) -> Tuple[Language, float]:
        """
        Detect the primary language of the text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Tuple of (detected_language, confidence_score)
        """
        if not text or not text.strip():
            return Language.ENGLISH, 0.0
        
        text = text.lower().strip()
        
        # Count characters by script
        script_counts = {
            'devanagari': 0,
            'latin': 0,
            'other': 0
        }
        
        for char in text:
            code_point = ord(char)
            if self.script_ranges['devanagari'][0] <= code_point <= self.script_ranges['devanagari'][1]:
                script_counts['devanagari'] += 1
            elif (self.script_ranges['latin'][0] <= code_point <= self.script_ranges['latin'][1] or
                  self.script_ranges['latin_extended'][0] <= code_point <= self.script_ranges['latin_extended'][1]):
                script_counts['latin'] += 1
            elif not char.isspace() and not char.isdigit():
                script_counts['other'] += 1
        
        total_chars = sum(script_counts.values())
        if total_chars == 0:
            return Language.ENGLISH, 0.0
        
        # If predominantly Devanagari, check for Hindi vs Marwadi
        if script_counts['devanagari'] / total_chars > 0.5:
            return self._detect_hindi_vs_marwadi(text)
        
        # If predominantly Latin, assume English
        elif script_counts['latin'] / total_chars > 0.7:
            # Verify with English indicators
            english_matches = sum(1 for word in self.english_indicators if word in text)
            confidence = min(0.9, 0.6 + (english_matches * 0.1))
            return Language.ENGLISH, confidence
        
        # Mixed script or uncertain - use word matching
        return self._detect_by_keywords(text)
    
    def _detect_hindi_vs_marwadi(self, text: str) -> Tuple[Language, float]:
        """Distinguish between Hindi and Marwadi for Devanagari text."""
        hindi_matches = sum(1 for word in self.hindi_indicators if word in text)
        marwadi_matches = sum(1 for word in self.marwadi_indicators if word in text)
        
        # Check for specific Marwadi patterns
        marwadi_patterns = ['थारो', 'थारी', 'म्हारो', 'म्हारी', 'घणो', 'घणी', 'गयो', 'अच्छो', 'खाणो']
        pattern_matches = sum(1 for pattern in marwadi_patterns if pattern in text)
        
        # Weight pattern matches more heavily
        marwadi_score = marwadi_matches + (pattern_matches * 2)
        
        if marwadi_score > hindi_matches:
            confidence = min(0.9, 0.6 + (marwadi_score * 0.1))
            return Language.MARWADI, confidence
        else:
            confidence = min(0.9, 0.6 + (hindi_matches * 0.1))
            return Language.HINDI, confidence
    
    def _detect_by_keywords(self, text: str) -> Tuple[Language, float]:
        """Detect language based on keyword matching."""
        hindi_score = sum(1 for word in self.hindi_indicators if word in text)
        marwadi_score = sum(1 for word in self.marwadi_indicators if word in text)
        english_score = sum(1 for word in self.english_indicators if word in text)
        
        max_score = max(hindi_score, marwadi_score, english_score)
        
        if max_score == 0:
            return Language.ENGLISH, 0.3  # Default with low confidence
        
        if hindi_score == max_score:
            return Language.HINDI, min(0.8, 0.4 + (hindi_score * 0.1))
        elif marwadi_score == max_score:
            return Language.MARWADI, min(0.8, 0.4 + (marwadi_score * 0.1))
        else:
            return Language.ENGLISH, min(0.8, 0.4 + (english_score * 0.1))


class PronunciationDictionary:
    """Manages pronunciation mappings for different languages."""
    
    def __init__(self):
        self.pronunciations = self._load_pronunciation_mappings()
    
    def _load_pronunciation_mappings(self) -> Dict[Language, Dict[str, str]]:
        """Load pronunciation dictionaries for each language."""
        return {
            Language.ENGLISH: self._get_english_pronunciations(),
            Language.HINDI: self._get_hindi_pronunciations(),
            Language.MARWADI: self._get_marwadi_pronunciations()
        }
    
    def _get_english_pronunciations(self) -> Dict[str, str]:
        """Common English medical term pronunciations."""
        return {
            'medicine': 'MED-i-sin',
            'tablet': 'TAB-let',
            'capsule': 'CAP-sule',
            'dosage': 'DO-sage',
            'morning': 'MOR-ning',
            'evening': 'EE-ve-ning',
            'breakfast': 'BREAK-fast',
            'lunch': 'LUNCH',
            'dinner': 'DIN-ner',
            'before': 'be-FORE',
            'after': 'AF-ter',
            'with': 'WITH',
            'without': 'with-OUT'
        }
    
    def _get_hindi_pronunciations(self) -> Dict[str, str]:
        """Hindi medical term pronunciations in Roman script."""
        return {
            'दवा': 'da-vaa',
            'दवाई': 'da-vaa-ee',
            'गोली': 'go-lee',
            'खुराक': 'khu-raak',
            'सुबह': 'su-bah',
            'शाम': 'shaam',
            'रात': 'raat',
            'खाना': 'khaa-na',
            'पानी': 'paa-nee',
            'पहले': 'peh-le',
            'बाद': 'baad',
            'साथ': 'saath',
            'बिना': 'bi-naa',
            'समय': 'sa-may',
            'याद': 'yaad'
        }
    
    def _get_marwadi_pronunciations(self) -> Dict[str, str]:
        """Marwadi medical term pronunciations in Roman script."""
        return {
            'दवाई': 'da-vaa-ee',
            'गोळी': 'go-lee',
            'खुराक': 'khu-raak',
            'सुबह': 'su-bah',
            'सांझ': 'saanjh',
            'रात': 'raat',
            'खाणो': 'khaa-no',
            'पीणो': 'pee-no',
            'पहले': 'peh-le',
            'बाद': 'baad',
            'साथ': 'saath',
            'बिना': 'bi-naa',
            'समय': 'sa-may',
            'थारो': 'thaa-ro',
            'म्हारो': 'mhaa-ro'
        }
    
    def get_pronunciation(self, word: str, language: Language) -> Optional[str]:
        """Get pronunciation for a word in the specified language."""
        word_lower = word.lower().strip()
        return self.pronunciations.get(language, {}).get(word_lower)
    
    def add_pronunciation(self, word: str, pronunciation: str, language: Language):
        """Add a new pronunciation mapping."""
        if language not in self.pronunciations:
            self.pronunciations[language] = {}
        self.pronunciations[language][word.lower().strip()] = pronunciation


class TextNormalizer:
    """Normalizes text for different languages."""
    
    def __init__(self):
        self.number_mappings = self._load_number_mappings()
    
    def _load_number_mappings(self) -> Dict[Language, Dict[str, str]]:
        """Load number word mappings for each language."""
        return {
            Language.ENGLISH: {
                '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five',
                '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine', '10': 'ten'
            },
            Language.HINDI: {
                '1': 'एक', '2': 'दो', '3': 'तीन', '4': 'चार', '5': 'पांच',
                '6': 'छह', '7': 'सात', '8': 'आठ', '9': 'नौ', '10': 'दस'
            },
            Language.MARWADI: {
                '1': 'एक', '2': 'दो', '3': 'तीन', '4': 'चार', '5': 'पांच',
                '6': 'छह', '7': 'सात', '8': 'आठ', '9': 'नौ', '10': 'दस'
            }
        }
    
    def normalize_text(self, text: str, language: Language) -> str:
        """
        Normalize text for the specified language.
        
        Args:
            text: Input text to normalize
            language: Target language for normalization
            
        Returns:
            Normalized text
        """
        if not text:
            return ""
        
        # Basic cleanup
        normalized = self._basic_cleanup(text)
        
        # Language-specific normalization
        if language == Language.ENGLISH:
            normalized = self._normalize_english(normalized)
        elif language == Language.HINDI:
            normalized = self._normalize_hindi(normalized)
        elif language == Language.MARWADI:
            normalized = self._normalize_marwadi(normalized)
        
        return normalized.strip()
    
    def _basic_cleanup(self, text: str) -> str:
        """Basic text cleanup common to all languages."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\u0900-\u097F.,!?-]', '', text)
        
        return text.strip()
    
    def _normalize_english(self, text: str) -> str:
        """English-specific normalization."""
        # Convert numbers to words
        for digit, word in self.number_mappings[Language.ENGLISH].items():
            text = re.sub(r'\b' + digit + r'\b', word, text)
        
        # Expand common abbreviations
        abbreviations = {
            'mg': 'milligrams',
            'ml': 'milliliters',
            'am': 'morning',
            'pm': 'evening',
            'tab': 'tablet',
            'caps': 'capsule'
        }
        
        for abbr, full in abbreviations.items():
            text = re.sub(r'\b' + abbr + r'\b', full, text, flags=re.IGNORECASE)
        
        return text
    
    def _normalize_hindi(self, text: str) -> str:
        """Hindi-specific normalization."""
        # Convert digits to Hindi number words
        for digit, word in self.number_mappings[Language.HINDI].items():
            text = re.sub(r'\b' + digit + r'\b', word, text)
        
        # Normalize common variations
        normalizations = {
            'दवाई': 'दवा',
            'गोळी': 'गोली',
            'टैबलेट': 'गोली'
        }
        
        for variant, standard in normalizations.items():
            text = text.replace(variant, standard)
        
        return text
    
    def _normalize_marwadi(self, text: str) -> str:
        """Marwadi-specific normalization."""
        # Convert digits to Marwadi number words (similar to Hindi)
        for digit, word in self.number_mappings[Language.MARWADI].items():
            text = re.sub(r'\b' + digit + r'\b', word, text)
        
        # Normalize Marwadi-specific variations
        normalizations = {
            'गोळी': 'गोली',
            'खाणो': 'खाना',
            'पीणो': 'पीना'
        }
        
        for variant, standard in normalizations.items():
            text = text.replace(variant, standard)
        
        return text


class MultilingualTextProcessor:
    """Main class for multilingual text processing."""
    
    def __init__(self):
        self.detector = LanguageDetector()
        self.pronunciation_dict = PronunciationDictionary()
        self.normalizer = TextNormalizer()
    
    def process_text(self, text: str, target_language: Optional[Language] = None) -> ProcessedText:
        """
        Process text with language detection, normalization, and phonetic mapping.
        
        Args:
            text: Input text to process
            target_language: Optional target language (if None, auto-detect)
            
        Returns:
            ProcessedText object with all processing results
        """
        if not text or not text.strip():
            return ProcessedText(
                original_text=text,
                processed_text="",
                detected_language=Language.ENGLISH,
                confidence=0.0
            )
        
        # Detect language if not specified
        if target_language is None:
            detected_language, confidence = self.detector.detect_language(text)
        else:
            detected_language = target_language
            confidence = 1.0
        
        # Normalize text
        normalized_text = self.normalizer.normalize_text(text, detected_language)
        
        # Generate phonetic mapping
        phonetic_mapping = self._generate_phonetic_mapping(normalized_text, detected_language)
        
        return ProcessedText(
            original_text=text,
            processed_text=normalized_text,
            detected_language=detected_language,
            confidence=confidence,
            phonetic_mapping=phonetic_mapping
        )
    
    def _generate_phonetic_mapping(self, text: str, language: Language) -> str:
        """Generate phonetic representation of the text."""
        words = text.split()
        phonetic_words = []
        
        for word in words:
            # Clean word of punctuation
            clean_word = re.sub(r'[^\w\u0900-\u097F]', '', word)
            if not clean_word:
                phonetic_words.append(word)
                continue
            
            # Get pronunciation if available
            pronunciation = self.pronunciation_dict.get_pronunciation(clean_word, language)
            if pronunciation:
                phonetic_words.append(pronunciation)
            else:
                # Use original word if no pronunciation mapping
                phonetic_words.append(word)
        
        return ' '.join(phonetic_words)
    
    def add_custom_pronunciation(self, word: str, pronunciation: str, language: Language):
        """Add custom pronunciation mapping."""
        self.pronunciation_dict.add_pronunciation(word, pronunciation, language)
    
    def get_supported_languages(self) -> List[Language]:
        """Get list of supported languages."""
        return list(Language)