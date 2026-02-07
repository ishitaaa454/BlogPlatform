"""RSS feed generation."""
from flask import url_for, request
from app.models import Post
from datetime import datetime


def generate_rss_feed():
    """Generate RSS feed XML for published posts.
    
    Returns:
        RSS feed XML string
    """
    posts = Post.query.filter_by(status='published')\
        .order_by(Post.published_at.desc())\
        .limit(20)\
        .all()
    
    base_url = request.url_root.rstrip('/')
    
    rss_items = []
    for post in posts:
        post_url = f"{base_url}{url_for('posts.detail', slug=post.slug)}"
        rss_items.append(f"""    <item>
        <title><![CDATA[{post.title}]]></title>
        <link>{post_url}</link>
        <guid>{post_url}</guid>
        <description><![CDATA[{post.excerpt or post.content[:200]}...]]></description>
        <pubDate>{post.published_at.strftime('%a, %d %b %Y %H:%M:%S +0000') if post.published_at else ''}</pubDate>
        <author>{post.author.email} ({post.author.username})</author>
    </item>""")
    
    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
    <channel>
        <title>Blog Platform</title>
        <link>{base_url}</link>
        <description>Latest blog posts</description>
        <language>en-us</language>
        <lastBuildDate>{datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S +0000')}</lastBuildDate>
{chr(10).join(rss_items)}
    </channel>
</rss>"""
    
    return rss_xml
