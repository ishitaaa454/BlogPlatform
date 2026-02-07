"""Main application routes."""
from flask import render_template, redirect, url_for, abort, Response, request
from app.main import bp
from app.models import User, Post
from app import db
from app.feeds import generate_rss_feed


@bp.route('/')
def index():
    """Display homepage with recent published posts."""
    posts = Post.query.filter_by(status='published')\
        .order_by(Post.published_at.desc())\
        .limit(5)\
        .all()
    
    return render_template('main/index.html', posts=posts)


@bp.route('/profile/<username>')
def profile(username: str):
    """Display user profile page.
    
    Args:
        username: Username of the user to display
    """
    user = User.query.filter_by(username=username).first_or_404()
    posts = Post.query.filter_by(author_id=user.id, status='published')\
        .order_by(Post.published_at.desc())\
        .limit(10)\
        .all()
    
    return render_template('main/profile.html', user=user, posts=posts)


@bp.route('/rss')
def rss():
    """Generate RSS feed."""
    rss_xml = generate_rss_feed()
    return Response(rss_xml, mimetype='application/rss+xml')


@bp.route('/sitemap.xml')
def sitemap():
    """Generate sitemap.xml."""
    base_url = request.url_root.rstrip('/')
    posts = Post.query.filter_by(status='published').all()
    
    sitemap_items = [
        f'    <url><loc>{base_url}</loc><changefreq>daily</changefreq><priority>1.0</priority></url>',
        f'    <url><loc>{base_url}/posts/</loc><changefreq>daily</changefreq><priority>0.8</priority></url>',
    ]
    
    for post in posts:
        post_url = f"{base_url}{url_for('posts.detail', slug=post.slug)}"
        sitemap_items.append(
            f'    <url><loc>{post_url}</loc><changefreq>weekly</changefreq><priority>0.6</priority></url>'
        )
    
    sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{chr(10).join(sitemap_items)}
</urlset>"""
    
    return Response(sitemap_xml, mimetype='application/xml')
