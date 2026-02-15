"""Content filtering module for enterprise compliance."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from better_profanity import profanity

# Load the default profanity word list
profanity.load_censor_words()


@dataclass
class FilterResult:
    """Result of content filtering operation."""
    
    is_appropriate: bool
    filtered_text: str
    violations: List[str]
    original_text: str


class IContentFilter(ABC):
    """Interface for content filtering implementations."""
    
    @abstractmethod
    def filter(self, text: str) -> FilterResult:
        """
        Filter content for inappropriate language.
        
        Args:
            text: Input text to filter
            
        Returns:
            FilterResult with filtered text and violation details
        """
        raise NotImplementedError


class EnterpriseContentFilter(IContentFilter):
    """
    Enterprise-grade content filter using better_profanity library.
    
    Detects and sanitizes:
    - Profanity and vulgar language
    - Offensive terms
    - Inappropriate content
    """
    
    def __init__(
        self,
        custom_words: Optional[List[str]] = None,
        strict_mode: bool = True
    ) -> None:
        """
        Initialize content filter.
        
        Args:
            custom_words: Additional words to block
            strict_mode: If True, reject entire text on violations; if False, sanitize
        """
        self._strict_mode = strict_mode
        
        # Add custom words to profanity library
        if custom_words:
            profanity.add_censor_words(custom_words)
    
    def filter(self, text: str) -> FilterResult:
        """Filter text for inappropriate content."""
        if not text or not text.strip():
            return FilterResult(
                is_appropriate=True,
                filtered_text=text,
                violations=[],
                original_text=text
            )
        
        # Check for profanity
        contains_profanity = profanity.contains_profanity(text)
        
        if contains_profanity:
            # Get censored version
            censored_text = profanity.censor(text, '█')
            
            # Extract violation words
            violations = [word for word in text.split() 
                         if profanity.contains_profanity(word)]
            
            # In strict mode, reject text
            if self._strict_mode:
                return FilterResult(
                    is_appropriate=False,
                    filtered_text=text,
                    violations=violations,
                    original_text=text
                )
            
            # In non-strict mode, return sanitized version
            return FilterResult(
                is_appropriate=False,
                filtered_text=censored_text,
                violations=violations,
                original_text=text
            )
        
        # Text is clean
        return FilterResult(
            is_appropriate=True,
            filtered_text=text,
            violations=[],
            original_text=text
        )
    
    def add_custom_term(self, term: str) -> None:
        """Add a custom term to the blocklist."""
        profanity.add_censor_words([term])
    
    def is_appropriate(self, text: str) -> bool:
        """Quick check if text is appropriate without full filtering."""
        return not profanity.contains_profanity(text)


class PassthroughFilter(IContentFilter):
    """No-op filter that allows all content (for testing/development)."""
    
    def filter(self, text: str) -> FilterResult:
        """Return text unchanged."""
        return FilterResult(
            is_appropriate=True,
            filtered_text=text,
            violations=[],
            original_text=text
        )
