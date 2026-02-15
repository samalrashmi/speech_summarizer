"""Tests for content filtering."""
import pytest

from speech_summarizer.content_filter import (
    EnterpriseContentFilter,
    PassthroughFilter,
    FilterResult
)


def test_passthrough_filter_allows_all():
    """Test that PassthroughFilter allows all content."""
    filter = PassthroughFilter()
    text = "This contains some inappropriate words"
    result = filter.filter(text)
    
    assert result.is_appropriate is True
    assert result.filtered_text == text
    assert len(result.violations) == 0


def test_enterprise_filter_detects_profanity():
    """Test that EnterpriseContentFilter detects profanity."""
    filter = EnterpriseContentFilter(strict_mode=False)
    text = "This is a fucking test"
    result = filter.filter(text)
    
    assert result.is_appropriate is False
    assert len(result.violations) > 0
    assert "█" in result.filtered_text or "*" in result.filtered_text


def test_enterprise_filter_strict_mode_rejects():
    """Test that strict mode rejects inappropriate content."""
    filter = EnterpriseContentFilter(strict_mode=True)
    text = "This shit is broken"
    result = filter.filter(text)
    
    assert result.is_appropriate is False
    assert len(result.violations) > 0
    assert result.filtered_text == text  # Strict mode returns original


def test_enterprise_filter_allows_clean_text():
    """Test that clean text passes through."""
    filter = EnterpriseContentFilter(strict_mode=True)
    text = "This is a professional business discussion about quarterly results"
    result = filter.filter(text)
    
    assert result.is_appropriate is True
    assert result.filtered_text == text
    assert len(result.violations) == 0


def test_enterprise_filter_sanitizes_in_non_strict():
    """Test that non-strict mode sanitizes violations."""
    filter = EnterpriseContentFilter(strict_mode=False)
    text = "You are such an asshole"
    result = filter.filter(text)
    
    assert result.is_appropriate is False
    assert "█" in result.filtered_text or "*" in result.filtered_text


def test_enterprise_filter_custom_words():
    """Test adding custom terms to blocklist."""
    filter = EnterpriseContentFilter(custom_words=['confidential', 'internal'])
    text = "This is confidential internal information"
    result = filter.filter(text)
    
    assert result.is_appropriate is False
    assert len(result.violations) >= 2


def test_enterprise_filter_empty_text():
    """Test handling of empty text."""
    filter = EnterpriseContentFilter()
    result = filter.filter("")
    
    assert result.is_appropriate is True
    assert result.filtered_text == ""
    assert len(result.violations) == 0


def test_enterprise_filter_is_appropriate_method():
    """Test the is_appropriate convenience method."""
    filter = EnterpriseContentFilter()
    
    assert filter.is_appropriate("Professional meeting discussion") is True
    assert filter.is_appropriate("This fucking sucks") is False


def test_filter_result_dataclass():
    """Test FilterResult dataclass properties."""
    result = FilterResult(
        is_appropriate=False,
        filtered_text="Clean text",
        violations=["bad", "worse"],
        original_text="Original bad worse text"
    )
    
    assert result.is_appropriate is False
    assert result.filtered_text == "Clean text"
    assert len(result.violations) == 2
    assert result.original_text == "Original bad worse text"
