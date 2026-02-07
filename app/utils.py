"""Utility functions for the blog application."""
import re
from typing import Optional
from markdown import markdown
from bleach import clean, linkify
from slugify import slugify as slugify_func
from app import db


def generate_slug(text: str, model_class=None, existing_id: Optional[int] = None) -> str:
    """Generate a unique slug from text.
    
    Args:
        text: Text to convert to slug
        model_class: Model class to check for uniqueness (e.g., Post)
        existing_id: ID of existing record to exclude from uniqueness check
    
    Returns:
        Unique slug string
    """
    base_slug = slugify_func(text)
    slug = base_slug
    
    if model_class:
        counter = 1
        while True:
            query = model_class.query.filter_by(slug=slug)
            if existing_id:
                query = query.filter(model_class.id != existing_id)
            if not query.first():
                break
            slug = f"{base_slug}-{counter}"
            counter += 1
    
    return slug


def render_markdown(content: str) -> str:
    """Render markdown content to HTML with sanitization.
    
    Args:
        content: Markdown content string
    
    Returns:
        Sanitized HTML string
    """
    # Convert markdown to HTML
    html = markdown(
        content,
        extensions=['extra', 'codehilite', 'nl2br', 'sane_lists']
    )
    
    # Allowed HTML tags
    allowed_tags = [
        'p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'ul', 'ol', 'li', 'blockquote', 'code', 'pre', 'a', 'img',
        'table', 'thead', 'tbody', 'tr', 'th', 'td'
    ]
    
    # Allowed HTML attributes
    allowed_attrs = {
        'a': ['href', 'title'],
        'img': ['src', 'alt', 'title'],
        'code': ['class'],
        'pre': ['class']
    }
    
    # Clean and linkify
    cleaned = clean(html, tags=allowed_tags, attributes=allowed_attrs, strip=True)
    return linkify(cleaned)


def parse_tags(tag_string: str) -> list:
    """Parse comma-separated tag string into list of tag names.
    
    Args:
        tag_string: Comma-separated tag string
    
    Returns:
        List of cleaned tag names
    """
    if not tag_string:
        return []
    
    tags = [tag.strip() for tag in tag_string.split(',')]
    return [tag for tag in tags if tag]


def get_or_create_tags(tag_names: list) -> list:
    """Get existing tags or create new ones.
    
    Args:
        tag_names: List of tag names
    
    Returns:
        List of Tag objects
    """
    from app.models import Tag
    
    tag_objects = []
    for name in tag_names:
        slug = slugify_func(name)
        tag = Tag.query.filter_by(slug=slug).first()
        if not tag:
            tag = Tag(name=name, slug=slug)
            db.session.add(tag)
        tag_objects.append(tag)
    
    db.session.commit()
    return tag_objects
