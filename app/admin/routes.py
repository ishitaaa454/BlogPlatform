"""Admin routes for managing users and posts."""
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.admin import bp
from app.models import User, Post, Role
from functools import wraps


def admin_required(f):
    """Decorator to ensure user is an admin."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/')
@login_required
@admin_required
def dashboard():
    """Display admin dashboard."""
    stats = {
        'total_users': User.query.count(),
        'total_posts': Post.query.count(),
        'published_posts': Post.query.filter_by(status='published').count(),
        'draft_posts': Post.query.filter_by(status='draft').count(),
    }
    
    return render_template('admin/dashboard.html', stats=stats)


@bp.route('/users')
@login_required
@admin_required
def users():
    """Display list of all users."""
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.created_at.desc())\
        .paginate(page=page, per_page=20, error_out=False)
    
    return render_template('admin/users.html', users=users)


@bp.route('/users/<int:id>/toggle_active', methods=['POST'])
@login_required
@admin_required
def toggle_user_active(id: int):
    """Toggle user active status.
    
    Args:
        id: User ID
    """
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash('You cannot deactivate your own account.', 'error')
        return redirect(url_for('admin.users'))
    
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'User {user.username} has been {status}.', 'success')
    return redirect(url_for('admin.users'))


@bp.route('/users/<int:id>/set_role', methods=['POST'])
@login_required
@admin_required
def set_user_role(id: int):
    """Set user role.
    
    Args:
        id: User ID
    """
    user = User.query.get_or_404(id)
    role_name = request.form.get('role')
    
    if role_name:
        role = Role.query.filter_by(name=role_name).first()
        if role:
            user.role = role
            db.session.commit()
            flash(f'Role updated for {user.username}.', 'success')
    
    return redirect(url_for('admin.users'))


@bp.route('/posts')
@login_required
@admin_required
def posts():
    """Display list of all posts."""
    page = request.args.get('page', 1, type=int)
    posts = Post.query.order_by(Post.created_at.desc())\
        .paginate(page=page, per_page=20, error_out=False)
    
    return render_template('admin/posts.html', posts=posts)


@bp.route('/posts/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_post(id: int):
    """Delete a post (admin only).
    
    Args:
        id: Post ID
    """
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    
    flash('Post deleted successfully!', 'success')
    return redirect(url_for('admin.posts'))
