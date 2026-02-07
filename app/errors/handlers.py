"""Error handler functions."""
from flask import render_template
from app.errors import bp


@bp.app_errorhandler(404)
def not_found_error(error) -> tuple:
    """Handle 404 Not Found errors.
    
    Args:
        error: Error object
    
    Returns:
        Rendered template and status code
    """
    return render_template('errors/404.html'), 404


@bp.app_errorhandler(403)
def forbidden_error(error) -> tuple:
    """Handle 403 Forbidden errors.
    
    Args:
        error: Error object
    
    Returns:
        Rendered template and status code
    """
    return render_template('errors/403.html'), 403


@bp.app_errorhandler(500)
def internal_error(error) -> tuple:
    """Handle 500 Internal Server errors.
    
    Args:
        error: Error object
    
    Returns:
        Rendered template and status code
    """
    return render_template('errors/500.html'), 500
