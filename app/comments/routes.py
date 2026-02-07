"""Comment routes for creating and managing comments."""
from flask import render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import login_required, current_user
from app import db
from app.comments import bp
from app.models import Comment, Post
from app.forms import CommentForm
from functools import wraps


def author_or_moderator_required(f):
    """Decorator to ensure user is the author of the comment or is moderator/admin."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        comment_id = kwargs.get('id')
        if comment_id:
            comment = Comment.query.get_or_404(comment_id)
            if comment.author_id != current_user.id and not current_user.is_moderator():
                abort(403)
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/create/<int:post_id>', methods=['POST'])
@login_required
def create(post_id: int):
    """Create a new comment on a post.
    
    Args:
        post_id: ID of the post to comment on
    """
    post = Post.query.get_or_404(post_id)
    form = CommentForm()
    
    if form.validate_on_submit():
        parent_id = request.form.get('parent_id', type=int)
        
        comment = Comment(
            content=form.content.data,
            author_id=current_user.id,
            post_id=post_id,
            parent_id=parent_id if parent_id else None
        )
        
        db.session.add(comment)
        db.session.commit()
        
        flash('Comment posted successfully!', 'success')
    else:
        flash('Error posting comment. Please try again.', 'error')
    
    return redirect(url_for('posts.detail', slug=post.slug))


@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@author_or_moderator_required
def edit(id: int):
    """Edit an existing comment.
    
    Args:
        id: Comment ID
    """
    comment = Comment.query.get_or_404(id)
    form = CommentForm(obj=comment)
    
    if form.validate_on_submit():
        comment.content = form.content.data
        db.session.commit()
        
        flash('Comment updated successfully!', 'success')
        return redirect(url_for('posts.detail', slug=comment.post.slug))
    
    return render_template('comments/edit.html', form=form, comment=comment)


@bp.route('/<int:id>/delete', methods=['POST'])
@login_required
@author_or_moderator_required
def delete(id: int):
    """Delete a comment (soft delete).
    
    Args:
        id: Comment ID
    """
    comment = Comment.query.get_or_404(id)
    post_slug = comment.post.slug
    
    comment.soft_delete()
    db.session.commit()
    
    flash('Comment deleted successfully!', 'success')
    return redirect(url_for('posts.detail', slug=post_slug))
