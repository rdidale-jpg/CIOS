"""Illustrated presentation for the existing managed-auth endpoints."""
from html import escape

from .mundara_experience import _art, _document


def page(title, content, path='/auth/sign-in'):
    banner = '<header class="hero profile-banner">'+_art('home')+'<span>United Kingdom</span></header>'
    return _document(title, banner +
                     '<main id="content" class="welcome-grid" tabindex="-1">'
                     f'<section class="mundara-welcome"><h1>{escape(title)}</h1>{content}</section>'
                     '<aside class="welcome-side">'+_art('uk')+
                     '<p>Understand the changes that matter</p></aside></main>', path, warm=True)


def signin(csrf):
    from .security_web import form
    fields = ('<label>Email<input type="email" name="user_id" maxlength="254" autocomplete="username" required></label>'
              '<label>Password<input id="welcome-password" type="password" name="password" maxlength="1024" '
              'autocomplete="current-password" required></label>'
              '<button type="button" id="password-visibility" aria-controls="welcome-password" aria-pressed="false" hidden>'
              'Show password</button>')
    links = ('<nav class="welcome-links" aria-label="Help with sign-in">'
             '<a href="/auth/forgot-password">Forgot your password?</a>'
             '<a href="/auth/register">Request access</a>'
             '<a href="/mundara/uk">Continue exploring as a guest</a></nav>')
    script = '''<script>(() => {
      const password = document.getElementById('welcome-password');
      const toggle = document.getElementById('password-visibility');
      toggle.hidden = false;
      toggle.addEventListener('click', () => {
        const show = password.type === 'password';
        password.type = show ? 'text' : 'password';
        toggle.setAttribute('aria-pressed', String(show));
        toggle.textContent = show ? 'Hide password' : 'Show password';
      });
    })();</script>'''
    return page('Welcome to Mundara', form('/auth/sign-in', csrf, fields, 'Sign in') + links + script)
