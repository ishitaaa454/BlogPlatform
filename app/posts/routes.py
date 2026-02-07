"""Post routes for CRUD operations."""
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.posts import bp
from app.models import Post, Tag, Comment
from app.forms import PostForm, CommentForm
from app.utils import generate_slug, render_markdown, parse_tags, get_or_create_tags
from functools import wraps


def author_required(f):
    """Decorator to ensure user is the author of the post or is admin/moderator."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        post_id = kwargs.get('id')
        if post_id:
            post = Post.query.get_or_404(post_id)
            if post.author_id != current_user.id and not current_user.is_moderator():
                abort(403)
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/')
def index():
    """Display paginated list of published posts."""
    page = request.args.get('page', 1, type=int)
    posts = Post.query.filter_by(status='published')\
        .order_by(Post.published_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    
    return render_template('posts/index.html', posts=posts)


@bp.route('/<slug>')
def detail(slug: str):
    """Display a single post by slug.
    
    Args:
        slug: Post slug
    """
    post = Post.query.filter_by(slug=slug).first_or_404()
    
    # Only show published posts to non-authors
    if post.status != 'published':
        if not current_user.is_authenticated or \
           (post.author_id != current_user.id and not current_user.is_moderator()):
            abort(404)
    
    # Increment view count
    post.increment_views()
    
    # Render markdown content
    post.rendered_content = render_markdown(post.content)
    
    # Create comment form
    comment_form = CommentForm()
    
    # Get top-level comments (no parent) ordered by creation date
    top_comments = post.comments.filter_by(is_deleted=False, parent_id=None)\
        .order_by(Comment.created_at.desc())\
        .all()
    
    return render_template('posts/detail.html', post=post, comment_form=comment_form, top_comments=top_comments)


@bp.route('/new', methods=['GET', 'POST'])
@login_required
def new():
    """Create a new post."""
    form = PostForm()
    if form.validate_on_submit():
        slug = generate_slug(form.title.data, Post)
        post = Post(
            title=form.title.data,
            slug=slug,
            content=form.content.data,
            excerpt=form.excerpt.data,
            author_id=current_user.id,
            status=form.status.data
        )
        
        # Handle tags
        if form.tags.data:
            tag_names = parse_tags(form.tags.data)
            post.tags = get_or_create_tags(tag_names)
        
        # Set published_at if publishing
        if form.status.data == 'published':
            post.publish()
        
        db.session.add(post)
        db.session.commit()
        
        flash('Post created successfully!', 'success')
        return redirect(url_for('posts.detail', slug=post.slug))
    
    return render_template('posts/new.html', form=form)


@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@author_required
def edit(id: int):
    """Edit an existing post.
    
    Args:
        id: Post ID
    """
    post = Post.query.get_or_404(id)
    form = PostForm(obj=post)
    
    # Pre-populate tags
    if post.tags:
        form.tags.data = ', '.join([tag.name for tag in post.tags])
    
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.excerpt = form.excerpt.data
        post.status = form.status.data
        
        # Update slug if title changed
        if post.title != form.title.data:
            post.slug = generate_slug(form.title.data, Post, post.id)
        
        # Handle tags
        if form.tags.data:
            tag_names = parse_tags(form.tags.data)
            post.tags = get_or_create_tags(tag_names)
        else:
            post.tags = []
        
        # Update published_at if publishing
        if form.status.data == 'published' and not post.published_at:
            post.publish()
        elif form.status.data != 'published':
            post.published_at = None
        
        db.session.commit()
        
        flash('Post updated successfully!', 'success')
        return redirect(url_for('posts.detail', slug=post.slug))
    
    return render_template('posts/edit.html', form=form, post=post)


@bp.route('/<int:id>/delete', methods=['POST'])
@login_required
@author_required
def delete(id: int):
    """Delete a post.
    
    Args:
        id: Post ID
    """
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    
    flash('Post deleted successfully!', 'success')
    return redirect(url_for('posts.index'))
