"""Database models for the blog application."""
from datetime import datetime
from typing import Optional
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from sqlalchemy.orm import relationship


# Association table for many-to-many relationship between Post and Tag
post_tags = db.Table(
    'post_tags',
    db.Column('post_id', db.Integer, db.ForeignKey('post.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tag.id'), primary_key=True)
)


class Role(db.Model):
    """Role model for user permissions."""
    __tablename__ = 'role'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    users = relationship('User', back_populates='role')
    
    def __repr__(self) -> str:
        return f'<Role {self.name}>'


class User(UserMixin, db.Model):
    """User model for authentication and user management."""
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    bio = db.Column(db.Text)
    avatar = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_confirmed = db.Column(db.Boolean, default=False, nullable=False)
    confirmed_at = db.Column(db.DateTime)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), nullable=True)
    role = relationship('Role', back_populates='users')
    posts = relationship('Post', back_populates='author', lazy='dynamic')
    comments = relationship('Comment', back_populates='author', lazy='dynamic')
    
    def set_password(self, password: str) -> None:
        """Hash and set user password.
        
        Args:
            password: Plain text password
        """
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Check if provided password matches user's password.
        
        Args:
            password: Plain text password to check
        
        Returns:
            True if password matches, False otherwise
        """
        return check_password_hash(self.password_hash, password)
    
    def confirm(self) -> None:
        """Mark user as confirmed and set confirmation timestamp."""
        self.is_confirmed = True
        self.confirmed_at = datetime.utcnow()
    
    def update_last_seen(self) -> None:
        """Update user's last seen timestamp."""
        self.last_seen = datetime.utcnow()
        db.session.commit()
    
    def is_admin(self) -> bool:
        """Check if user has admin role.
        
        Returns:
            True if user is admin, False otherwise
        """
        return self.role and self.role.name == 'admin'
    
    def is_moderator(self) -> bool:
        """Check if user has moderator role.
        
        Returns:
            True if user is moderator, False otherwise
        """
        return self.role and (self.role.name == 'moderator' or self.role.name == 'admin')
    
    def __repr__(self) -> str:
        return f'<User {self.username}>'


class Tag(db.Model):
    """Tag model for categorizing posts."""
    __tablename__ = 'tag'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    slug = db.Column(db.String(50), unique=True, nullable=False, index=True)
    posts = relationship('Post', secondary=post_tags, back_populates='tags')
    
    def __repr__(self) -> str:
        return f'<Tag {self.name}>'


class Post(db.Model):
    """Post model for blog entries."""
    __tablename__ = 'post'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    slug = db.Column(db.String(200), unique=True, nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    excerpt = db.Column(db.Text)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='draft', nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = db.Column(db.DateTime, index=True)
    view_count = db.Column(db.Integer, default=0, nullable=False)
    
    # Relationships
    author = relationship('User', back_populates='posts')
    tags = relationship('Tag', secondary=post_tags, back_populates='posts')
    comments = relationship('Comment', back_populates='post', lazy='dynamic', cascade='all, delete-orphan')
    
    def publish(self) -> None:
        """Mark post as published and set published_at timestamp."""
        self.status = 'published'
        if not self.published_at:
            self.published_at = datetime.utcnow()
    
    def archive(self) -> None:
        """Mark post as archived."""
        self.status = 'archived'
    
    def increment_views(self) -> None:
        """Increment post view count."""
        self.view_count += 1
        db.session.commit()
    
    def __repr__(self) -> str:
        return f'<Post {self.title}>'


class Comment(db.Model):
    """Comment model for post comments and nested replies."""
    __tablename__ = 'comment'
    
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    
    # Relationships
    author = relationship('User', back_populates='comments')
    post = relationship('Post', back_populates='comments')
    parent = relationship('Comment', remote_side=[id], backref='replies')
    
    def soft_delete(self) -> None:
        """Soft delete comment by marking as deleted."""
        self.is_deleted = True
    
    def __repr__(self) -> str:
        return f'<Comment {self.id}>'
