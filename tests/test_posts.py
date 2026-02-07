"""Tests for post routes."""
import pytest
from app import db
from app.models import Post


def test_create_post_authenticated(client, logged_in_user):
    """Test post creation by authenticated user."""
    response = client.post('/posts/new', data={
        'title': 'My First Post',
        'content': 'Hello world! This is my first post.',
        'excerpt': 'First post excerpt',
        'status': 'published',
        'tags': 'test, blog'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'My First Post' in response.data
    
    # Verify post was created
    post = Post.query.filter_by(title='My First Post').first()
    assert post is not None
    assert post.author_id == logged_in_user.id
    assert post.status == 'published'


def test_view_post(client, test_post):
    """Test viewing a published post."""
    response = client.get(f'/posts/{test_post.slug}')
    assert response.status_code == 200
    assert test_post.title.encode() in response.data


def test_edit_post_author(client, logged_in_user, test_post):
    """Test editing own post."""
    # Make sure test_post belongs to logged_in_user
    test_post.author_id = logged_in_user.id
    db.session.commit()
    
    response = client.post(f'/posts/{test_post.id}/edit', data={
        'title': 'Updated Post Title',
        'content': 'Updated content',
        'excerpt': 'Updated excerpt',
        'status': 'published',
        'tags': ''
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Updated Post Title' in response.data


def test_delete_post_author(client, logged_in_user):
    """Test deleting own post."""
    post = Post(
        title='Post to Delete',
        slug='post-to-delete',
        content='Content',
        author_id=logged_in_user.id,
        status='published'
    )
    db.session.add(post)
    db.session.commit()
    
    response = client.post(f'/posts/{post.id}/delete', follow_redirects=True)
    assert response.status_code == 200
    
    # Verify post was deleted
    deleted_post = Post.query.get(post.id)
    assert deleted_post is None


def test_posts_index(client, test_post):
    """Test posts index page."""
    response = client.get('/posts/')
    assert response.status_code == 200
    assert test_post.title.encode() in response.data
