"""
Unit tests for multilingual text processing system.
"""

import pytest
from voice_reminder_system.core.language_processor import (
    Language,
    LanguageDetector,
    PronunciationDictionary,
    TextNormalizer,
    MultilingualTextProcessor,
    ProcessedText
)


class TestLanguageDetector:
    """Test cases for language detection."""
    
    def setup_method(self):
        self.detector = LanguageDetector()
    
    def test_detect_english_text(self):
        """Test detection of English text."""
        text = "Take your medicine with water"
        language, confidence = self.detector.detect_language(text)
        
        assert language == Language.ENGLISH
        assert confidence > 0.5
    
    def test_detect_hindi_text(self):
        """Test detection of Hindi text."""
        text = "अपनी दवा पानी के साथ लें"
        language, confidence = self.detector.detect_language(text)
        
        assert language == Language.HINDI
        assert confidence > 0.5
    
    def test_detect_marwadi_text(self):
        """Test detection of Marwadi text."""
        text = "थारी दवाई पाणी के साथ खाणो"
        language, confidence = self.detector.detect_language(text)
        
        assert language == Language.MARWADI
        assert confidence > 0.5
    
    def test_detect_mixed_script_text(self):
        """Test detection with mixed scripts."""
        text = "Take दवा at 9 AM"
        language, confidence = self.detector.detect_language(text)
        
        # Should detect based on dominant script or keywords
        assert language in [Language.ENGLISH, Language.HINDI]
        assert confidence > 0.0
    
    def test_detect_empty_text(self):
        """Test detection with empty text."""
        language, confidence = self.detector.detect_language("")
        
        assert language == Language.ENGLISH
        assert confidence == 0.0
    
    def test_detect_numbers_only(self):
        """Test detection with numbers only."""
        text = "123 456"
        language, confidence = self.detector.detect_language(text)
        
        assert language == Language.ENGLISH
        assert confidence >= 0.0
    
    def test_hindi_vs_marwadi_distinction(self):
        """Test distinction between Hindi and Marwadi."""
        hindi_text = "यह दवा है"
        marwadi_text = "थारो दवाई घणो अच्छो है"
        
        hindi_lang, hindi_conf = self.detector.detect_language(hindi_text)
        marwadi_lang, marwadi_conf = self.detector.detect_language(marwadi_text)
        
        assert hindi_lang == Language.HINDI
        assert marwadi_lang == Language.MARWADI


class TestPronunciationDictionary:
    """Test cases for pronunciation dictionary."""
    
    def setup_method(self):
        self.pronunciation_dict = PronunciationDictionary()
    
    def test_get_english_pronunciation(self):
        """Test getting English pronunciations."""
        pronunciation = self.pronunciation_dict.get_pronunciation("medicine", Language.ENGLISH)
        assert pronunciation == "MED-i-sin"
        
        pronunciation = self.pronunciation_dict.get_pronunciation("tablet", Language.ENGLISH)
        assert pronunciation == "TAB-let"
    
    def test_get_hindi_pronunciation(self):
        """Test getting Hindi pronunciations."""
        pronunciation = self.pronunciation_dict.get_pronunciation("दवा", Language.HINDI)
        assert pronunciation == "da-vaa"
        
        pronunciation = self.pronunciation_dict.get_pronunciation("गोली", Language.HINDI)
        assert pronunciation == "go-lee"
    
    def test_get_marwadi_pronunciation(self):
        """Test getting Marwadi pronunciations."""
        pronunciation = self.pronunciation_dict.get_pronunciation("दवाई", Language.MARWADI)
        assert pronunciation == "da-vaa-ee"
        
        pronunciation = self.pronunciation_dict.get_pronunciation("थारो", Language.MARWADI)
        assert pronunciation == "thaa-ro"
    
    def test_case_insensitive_lookup(self):
        """Test case-insensitive pronunciation lookup."""
        pronunciation = self.pronunciation_dict.get_pronunciation("MEDICINE", Language.ENGLISH)
        assert pronunciation == "MED-i-sin"
        
        pronunciation = self.pronunciation_dict.get_pronunciation("Medicine", Language.ENGLISH)
        assert pronunciation == "MED-i-sin"
    
    def test_unknown_word(self):
        """Test pronunciation lookup for unknown words."""
        pronunciation = self.pronunciation_dict.get_pronunciation("unknownword", Language.ENGLISH)
        assert pronunciation is None
    
    def test_add_custom_pronunciation(self):
        """Test adding custom pronunciations."""
        self.pronunciation_dict.add_pronunciation("aspirin", "AS-pi-rin", Language.ENGLISH)
        pronunciation = self.pronunciation_dict.get_pronunciation("aspirin", Language.ENGLISH)
        assert pronunciation == "AS-pi-rin"


class TestTextNormalizer:
    """Test cases for text normalization."""
    
    def setup_method(self):
        self.normalizer = TextNormalizer()
    
    def test_normalize_english_text(self):
        """Test English text normalization."""
        text = "Take 2 tablets at 9 am"
        normalized = self.normalizer.normalize_text(text, Language.ENGLISH)
        
        assert "two" in normalized
        assert "morning" in normalized
        assert "tablets" in normalized
    
    def test_normalize_hindi_text(self):
        """Test Hindi text normalization."""
        text = "2 गोली खाएं"
        normalized = self.normalizer.normalize_text(text, Language.HINDI)
        
        assert "दो" in normalized
        assert "गोली" in normalized
    
    def test_normalize_marwadi_text(self):
        """Test Marwadi text normalization."""
        text = "3 गोळी खाणो"
        normalized = self.normalizer.normalize_text(text, Language.MARWADI)
        
        assert "तीन" in normalized
        assert "गोली" in normalized  # Should normalize गोळी to गोली
    
    def test_basic_cleanup(self):
        """Test basic text cleanup."""
        text = "  Take   medicine!!!   "
        normalized = self.normalizer.normalize_text(text, Language.ENGLISH)
        
        assert normalized.strip() == normalized
        assert "  " not in normalized  # No double spaces
    
    def test_special_character_removal(self):
        """Test removal of special characters."""
        text = "Take medicine@#$%"
        normalized = self.normalizer.normalize_text(text, Language.ENGLISH)
        
        assert "@#$%" not in normalized
        assert "medicine" in normalized
    
    def test_empty_text_normalization(self):
        """Test normalization of empty text."""
        normalized = self.normalizer.normalize_text("", Language.ENGLISH)
        assert normalized == ""
        
        normalized = self.normalizer.normalize_text(None, Language.ENGLISH)
        assert normalized == ""


class TestMultilingualTextProcessor:
    """Test cases for the main multilingual text processor."""
    
    def setup_method(self):
        self.processor = MultilingualTextProcessor()
    
    def test_process_english_text(self):
        """Test processing English text."""
        text = "Take 2 tablets with water"
        result = self.processor.process_text(text)
        
        assert isinstance(result, ProcessedText)
        assert result.original_text == text
        assert result.detected_language == Language.ENGLISH
        assert result.confidence > 0.0
        assert result.processed_text is not None
        assert result.phonetic_mapping is not None
    
    def test_process_hindi_text(self):
        """Test processing Hindi text."""
        text = "दवा पानी के साथ लें"
        result = self.processor.process_text(text)
        
        assert result.original_text == text
        assert result.detected_language == Language.HINDI
        assert result.confidence > 0.0
        assert result.processed_text is not None
    
    def test_process_marwadi_text(self):
        """Test processing Marwadi text."""
        text = "दवाई पाणी के साथ खाणो"
        result = self.processor.process_text(text)
        
        assert result.original_text == text
        assert result.detected_language == Language.MARWADI
        assert result.confidence > 0.0
        assert result.processed_text is not None
    
    def test_process_with_target_language(self):
        """Test processing with specified target language."""
        text = "Take medicine"
        result = self.processor.process_text(text, target_language=Language.ENGLISH)
        
        assert result.detected_language == Language.ENGLISH
        assert result.confidence == 1.0  # Should be 1.0 when language is specified
    
    def test_process_empty_text(self):
        """Test processing empty text."""
        result = self.processor.process_text("")
        
        assert result.original_text == ""
        assert result.processed_text == ""
        assert result.detected_language == Language.ENGLISH
        assert result.confidence == 0.0
    
    def test_phonetic_mapping_generation(self):
        """Test phonetic mapping generation."""
        text = "medicine tablet"
        result = self.processor.process_text(text, target_language=Language.ENGLISH)
        
        assert result.phonetic_mapping is not None
        assert "MED-i-sin" in result.phonetic_mapping
        assert "TAB-let" in result.phonetic_mapping
    
    def test_add_custom_pronunciation(self):
        """Test adding custom pronunciations."""
        self.processor.add_custom_pronunciation("paracetamol", "pa-ra-SEE-ta-mol", Language.ENGLISH)
        
        text = "paracetamol tablet"
        result = self.processor.process_text(text, target_language=Language.ENGLISH)
        
        assert "pa-ra-SEE-ta-mol" in result.phonetic_mapping
    
    def test_get_supported_languages(self):
        """Test getting supported languages."""
        languages = self.processor.get_supported_languages()
        
        assert Language.ENGLISH in languages
        assert Language.HINDI in languages
        assert Language.MARWADI in languages
        assert len(languages) == 3
    
    def test_medication_specific_processing(self):
        """Test processing medication-specific text."""
        # English medication reminder
        english_text = "Take 1 tablet of medicine after breakfast"
        english_result = self.processor.process_text(english_text)
        
        assert english_result.detected_language == Language.ENGLISH
        assert "one" in english_result.processed_text
        assert "tablet" in english_result.processed_text
        
        # Hindi medication reminder
        hindi_text = "नाश्ते के बाद 1 गोली लें"
        hindi_result = self.processor.process_text(hindi_text)
        
        assert hindi_result.detected_language == Language.HINDI
        assert "एक" in hindi_result.processed_text
    
    def test_time_related_processing(self):
        """Test processing time-related expressions."""
        # English time expressions
        english_text = "Take medicine at 9 am and 6 pm"
        english_result = self.processor.process_text(english_text)
        
        assert "morning" in english_result.processed_text
        assert "evening" in english_result.processed_text
        
        # Hindi time expressions
        hindi_text = "सुबह और शाम दवा लें"
        hindi_result = self.processor.process_text(hindi_text)
        
        assert hindi_result.detected_language == Language.HINDI
        assert "सुबह" in hindi_result.processed_text
        assert "शाम" in hindi_result.processed_text


class TestLanguageSpecificFeatures:
    """Test language-specific features and edge cases."""
    
    def setup_method(self):
        self.processor = MultilingualTextProcessor()
    
    def test_devanagari_script_handling(self):
        """Test proper handling of Devanagari script."""
        # Test various Devanagari characters
        text = "दवा गोली खुराक समय"
        result = self.processor.process_text(text)
        
        assert result.detected_language in [Language.HINDI, Language.MARWADI]
        assert all(char in result.processed_text for char in "दवा गोली")
    
    def test_mixed_language_text(self):
        """Test handling of mixed language text."""
        text = "Take दवा at सुबह time"
        result = self.processor.process_text(text)
        
        # Should handle mixed text gracefully
        assert result.processed_text is not None
        assert result.confidence > 0.0
    
    def test_regional_variations(self):
        """Test handling of regional language variations."""
        # Marwadi specific words
        marwadi_text = "थारो दवाई घणो अच्छो है"
        result = self.processor.process_text(marwadi_text)
        
        assert result.detected_language == Language.MARWADI
        
        # Hindi equivalent
        hindi_text = "आपकी दवा बहुत अच्छी है"
        result = self.processor.process_text(hindi_text)
        
        assert result.detected_language == Language.HINDI
    
    def test_number_word_conversion(self):
        """Test conversion of numbers to words in different languages."""
        # Test English numbers
        english_text = "Take 3 tablets"
        english_result = self.processor.process_text(english_text, Language.ENGLISH)
        assert "three" in english_result.processed_text
        
        # Test Hindi numbers
        hindi_text = "3 गोली लें"
        hindi_result = self.processor.process_text(hindi_text, Language.HINDI)
        assert "तीन" in hindi_result.processed_text
        
        # Test Marwadi numbers
        marwadi_text = "5 गोली खाणो"
        marwadi_result = self.processor.process_text(marwadi_text, Language.MARWADI)
        assert "पांच" in marwadi_result.processed_text


if __name__ == "__main__":
    pytest.main([__file__])