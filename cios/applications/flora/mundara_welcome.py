"""Illustrated presentation for the existing managed-auth endpoints."""
from html import escape

from .mundara_experience import _art, _document

ACCOUNT_STYLE = """
<style>
.account-entry .mundara-welcome,.profile-panel{background:#fffdf6;border:1px solid #cbd5c6;border-radius:14px}
.account-entry .mundara-welcome{padding:clamp(18px,4vw,44px)}
.account-entry h1,.profile-panel h1{font:clamp(1.9rem,4vw,3.25rem)/1.06 Georgia,serif;margin:.2em 0 .55em}
.account-entry .welcome-side>img{height:clamp(145px,26vw,310px)}
.account-entry form{display:grid;grid-template-columns:1fr auto;align-items:center;gap:.7rem}
.account-entry form>label,.account-entry form>p{grid-column:1/-1}
.account-entry form input:not([type=hidden]),.account-entry form select{width:100%;min-height:46px;border:1px solid #a9b9a6;border-radius:7px;background:#fffefa;padding:.55rem .7rem;font-size:1rem}
.account-entry form>button[type=submit]{grid-column:2;justify-self:end;min-height:44px;padding:.55rem 1.1rem;border:1px solid #174d3f;border-radius:7px;background:#174d3f;color:#fff;font-weight:650}
.account-entry form>button[type=submit]:focus-visible,.account-entry .account-password-toggle:focus-visible{outline:3px solid #70539b;outline-offset:3px}
.account-entry .welcome-links{border-top:1px solid #d6dfd2;padding-top:1rem;gap:.6rem}
.account-entry .welcome-links a{display:inline-flex;align-items:center;min-height:44px}
.account-password-toggle{min-height:44px;touch-action:manipulation;justify-self:start;padding:.45rem .8rem;border-radius:7px}
.account-entry .account-password-toggle{background:#eaf0e5;color:#173e32;border:1px solid #9aae9c}
.profile-section-group{display:grid;gap:.2rem;min-width:0}
.profile-section-group h3{font-size:.86rem;margin:.35rem .5rem 0;color:#47634f}
.profile-step{grid-template-columns:minmax(0,1fr);min-height:44px}
.profile-summary{display:flex;align-items:baseline;gap:.5rem 1rem;flex-wrap:wrap;border-bottom:1px solid #dce4d8;margin-bottom:1.25rem}
.profile-summary h1{margin-bottom:.35em}
.profile-form [role=status]{margin:.7rem 0;color:#254e3b;font-weight:600;min-height:1.4em}
.profile-form [role=status]:empty{min-height:0;margin:0}
@media(max-width:740px){.account-entry .welcome-side{order:-1}.account-entry .welcome-side>img{height:112px}.profile-section-group{align-content:start}}
</style>
"""

PASSWORD_CONTROL = """
<script>(() => {
  const root = document.getElementById('content');
  const password = root.querySelector('input[name=password][type=password]');
  if (!password) return;
  const toggle = root.querySelector('[data-password-toggle]') || document.createElement('button');
  if (!password.id) password.id = 'mundara-account-password';
  toggle.type = 'button';
  toggle.classList.add('account-password-toggle');
  toggle.setAttribute('aria-controls', password.id);
  if (!toggle.isConnected) password.closest('label').after(toggle);
  function display(show) {
    toggle.textContent = show ? 'Hide password' : 'Show password';
    toggle.setAttribute('aria-pressed', String(show));
  }
  display(false);
  toggle.hidden = false;
  toggle.addEventListener('pointerdown', event => {
    if (document.activeElement === password) event.preventDefault();
  });
  toggle.addEventListener('click', () => {
    const value = password.value;
    const show = password.type === 'password';
    password.type = show ? 'text' : 'password';
    if (password.value !== value) password.value = value;
    display(password.type === 'text');
  });
  addEventListener('pagehide', () => {
    password.type = 'password';
    display(false);
  });
})();</script>
"""


def page(title, content, path='/auth/sign-in'):
    banner = '<header class="hero profile-banner">'+_art('home')+'<span>United Kingdom</span></header>'
    password_control = PASSWORD_CONTROL if 'name="password"' in content else ''
    return _document(title, banner + ACCOUNT_STYLE +
                     '<main id="content" class="welcome-grid account-entry" tabindex="-1">'
                     f'<section class="mundara-welcome"><h1>{escape(title)}</h1>{content}</section>'
                     '<aside class="welcome-side">'+_art('uk')+'</aside></main>' + password_control, path, warm=True)


def signin(csrf):
    from .security_web import form

    fields = ('<label>Email<input type="email" name="user_id" maxlength="254" autocomplete="username" '
              'autocapitalize="none" spellcheck="false" required></label>'
              '<label>Password<input id="welcome-password" type="password" name="password" maxlength="1024" '
              'autocomplete="current-password" required></label>'
              '<button type="button" class="account-password-toggle" data-password-toggle hidden>Show password</button>')
    links = ('<nav class="welcome-links" aria-label="Help with sign-in">'
             '<a href="/auth/forgot-password">Forgot your password?</a>'
             '<a href="/auth/register">Request access</a>'
             '<a href="/mundara/uk">Continue exploring as a guest</a></nav>')
    return page('Welcome to Mundara', '<p>Sign in to your workspace to continue your commercial work.</p>'
                + form('/auth/sign-in', csrf, fields, 'Sign in') + links)
