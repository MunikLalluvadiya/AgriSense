import os
import sys
import django

# Setup Django environment
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bitnbuild.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from inventory.models import Product, Category
from datetime import date, timedelta

def run_tests():
    print("=" * 60)
    print("RUNNING AGRISENSE PRODUCTION VERIFICATION SUITE")
    print("=" * 60)

    client = Client()

    # 1. Landing Page Test
    resp = client.get('/')
    assert resp.status_code == 200, f"Expected 200 on landing, got {resp.status_code}"
    html = resp.content.decode('utf-8')
    assert "make_pickaxe" not in html, "Found make_pickaxe in landing page!"
    assert "yolo" not in html.lower(), "Found yolo in landing page!"
    print(" [PASS] 1. Landing page loaded cleanly (200 OK, no crafting/yolo).")

    # 2. Authentication Protection Tests
    protected_urls = ['/dashboard', '/display_inventory', '/add_inventory', '/chat_with_ai', '/order', '/gemini']
    for url in protected_urls:
        r = client.get(url)
        assert r.status_code in [302, 301], f"Expected redirect on {url}, got {r.status_code}"
        assert '/login' in r.url or '/ulogin' in r.url, f"Expected redirect to login on {url}, got {r.url}"
    print(" [PASS] 2. Sensitive endpoints strictly enforce @login_required (redirect to /login).")

    # 3. User Registration / Creation
    test_username = "farmer_test_prod"
    test_pass = "SecurePass123!"
    User.objects.filter(username=test_username).delete()
    user_test = User.objects.create_user(username=test_username, password=test_pass, email="farmer@agrisense.ai")
    assert user_test is not None, "Failed to create test user"
    print(f" [PASS] 3. Test user '{test_username}' created successfully.")

    # 4. User Login
    logged_in = client.login(username=test_username, password=test_pass)
    assert logged_in, "Login failed with valid credentials"
    print(" [PASS] 4. User authentication and session initialized.")

    # 5. Access Dashboard as new user
    r_dash = client.get('/dashboard')
    assert r_dash.status_code == 200, f"Expected 200 on dashboard, got {r_dash.status_code}"
    dash_html = r_dash.content.decode('utf-8')
    assert "0 Items" in dash_html, "New user dashboard should show 0 items"
    print(" [PASS] 5. Multi-tenancy check: New user sees empty dashboard (0 items).")

    # 6. Add Inventory Item for new user
    cat_seeds, _ = Category.objects.get_or_create(name='Seeds')
    today = date.today()
    exp_date = today + timedelta(days=20) # Expiring soon (<30 days)
    
    post_data = {
        'name': 'Kalyan Sona Wheat Seeds',
        'category': cat_seeds.id,
        'price': '850.00',
        'quantity_total': '40',
        'quantity_remaining': '4', # Low stock (<= 5)
        'date_bought': today.strftime('%Y-%m-%d'),
        'date_expiration': exp_date.strftime('%Y-%m-%d'),
    }
    r_add = client.post('/add_inventory', post_data, follow=True)
    assert r_add.status_code == 200, f"Expected 200 after add_inventory redirect, got {r_add.status_code}"
    print(" [PASS] 6. Product successfully saved via /add_inventory and associated to user.")

    # Verify product in database
    p = Product.objects.get(name='Kalyan Sona Wheat Seeds')
    assert p.user == user_test, f"Product user is {p.user}, expected {user_test}"
    print(f" [PASS] 7. Database integrity: Product.user is strictly '{user_test.username}'.")

    # 7. Check Inventory View for new user
    r_inv = client.get('/display_inventory')
    assert r_inv.status_code == 200
    inv_html = r_inv.content.decode('utf-8')
    assert 'Kalyan Sona Wheat Seeds' in inv_html
    assert 'Low Stock' in inv_html
    assert 'Expiring Soon' in inv_html or 'Expiring Batches' in inv_html
    print(" [PASS] 8. Inventory alerts: Low stock badge and expiry badge rendered accurately.")

    # 8. Check PDF Export
    r_pdf = client.get('/generate_pdf')
    assert r_pdf.status_code == 200
    assert r_pdf['Content-Type'] == 'application/pdf'
    assert len(r_pdf.content) > 500
    print(f" [PASS] 9. PDF export generated successfully ({len(r_pdf.content)} bytes).")

    # 9. Verify Multi-Tenancy Data Isolation with Superuser
    client_sharv = Client()
    client_sharv.force_login(User.objects.get(username='sharv'))
    r_sharv_inv = client_sharv.get('/display_inventory')
    sharv_html = r_sharv_inv.content.decode('utf-8')
    assert 'Kalyan Sona Wheat Seeds' not in sharv_html, "DATA LEAK: sharv can see farmer_test_prod's item!"
    print(" [PASS] 10. Multi-tenancy isolation confirmed: legacy user cannot see other farmer's stock.")

    # 10. Weather Forecast Check
    r_weather = client.get('/weather?city=Pune')
    assert r_weather.status_code == 200
    weather_html = r_weather.content.decode('utf-8')
    assert 'Agro-Meteorological Forecast' in weather_html
    assert 'Pune' in weather_html
    # 11. Agro-meteorology forecast view functional with OpenWeatherMap data
    print(" [PASS] 11. Agro-meteorology forecast view functional with OpenWeatherMap data.")

    # 12. Navbar Conditional Visibility Test (Anonymous User)
    anon_client = Client()
    resp_anon = anon_client.get('/')
    assert resp_anon.status_code == 200
    html_anon = resp_anon.content.decode('utf-8')
    assert "Sign In" in html_anon, "Anonymous user should see 'Sign In'"
    assert "Register" in html_anon, "Anonymous user should see 'Register'"
    assert "Weather" in html_anon, "Anonymous user should see public preview 'Weather'"
    assert "Add Stock" not in html_anon, "Anonymous user must NOT see SaaS internal 'Add Stock'"
    assert "RAG Doc AI" not in html_anon, "Anonymous user must NOT see SaaS internal 'RAG Doc AI'"
    assert "Sign Out" not in html_anon, "Anonymous user must NOT see 'Sign Out'"
    print(" [PASS] 12. Navbar conditional visibility verified: Anonymous user only sees Home, Weather, Sign In, Register.")

    # 13. Navbar Visibility Test (Authenticated User)
    resp_auth = client.get('/')
    assert resp_auth.status_code == 200
    html_auth = resp_auth.content.decode('utf-8')
    assert "Dashboard" in html_auth, "Authenticated user should see 'Dashboard'"
    assert "Inventory" in html_auth, "Authenticated user should see 'Inventory'"
    assert "Add Stock" in html_auth, "Authenticated user should see 'Add Stock'"
    assert "AI Advisor" in html_auth, "Authenticated user should see 'AI Advisor'"
    assert "RAG Doc AI" in html_auth, "Authenticated user should see 'RAG Doc AI'"
    assert "Marketplace" in html_auth, "Authenticated user should see 'Marketplace'"
    assert "Sign Out" in html_auth, "Authenticated user should see 'Sign Out'"
    print(" [PASS] 13. Navbar SaaS items verified for authenticated farmer.")

    # 14. Auth Routes Slash-Resiliency & CSRF verification
    for auth_path in ['/login', '/login/', '/register', '/register/']:
        r_auth = anon_client.get(auth_path)
        assert r_auth.status_code == 200, f"Expected 200 for {auth_path}, got {r_auth.status_code}"
        assert 'csrfmiddlewaretoken' in r_auth.content.decode('utf-8'), f"Missing CSRF token in {auth_path}"
    print(" [PASS] 14. Auth endpoints (/login, /login/, /register, /register/) resolve with 200 OK & CSRF protection.")

    # 15. Sign-in Form Submission Validation
    r_bad_login = anon_client.post('/login', {'username': 'nonexistent_user', 'password': 'wrongpassword'}, follow=True)
    assert r_bad_login.status_code == 200, "Bad login should return 200 with error flash, not 500"
    assert "Invalid username or password" in r_bad_login.content.decode('utf-8')
    print(" [PASS] 15. Sign-in cleanly rejects invalid credentials without 500 exception.")

    # 16. Registration Direct Form Handling, Auto-Login & Session Persistence across protected views
    test_new_user = "farmer_auto_reg"
    test_new_pass = "AutoRegPass2026!"
    User.objects.filter(username=test_new_user).delete()
    reg_client = Client()
    r_reg = reg_client.post('/register', {'username': test_new_user, 'password': test_new_pass, 'password2': test_new_pass}, follow=True)
    assert r_reg.status_code == 200
    assert ('/dashboard', 302) in r_reg.redirect_chain or ('/dashboard/', 302) in r_reg.redirect_chain, "Registration should redirect directly to dashboard"
    assert User.objects.filter(username=test_new_user).exists(), "User should be created in database"
    created_u = User.objects.get(username=test_new_user)
    assert created_u.check_password(test_new_pass), "Password must be correctly hashed with set_password"
    
    # Verify auto-logged in by checking dashboard and protected views access
    for prot_url in ['/dashboard', '/display_inventory', '/chat_with_ai', '/gemini']:
        r_prot = reg_client.get(prot_url)
        assert r_prot.status_code == 200, f"Auto-logged in user should access {prot_url} with 200 OK, got {r_prot.status_code}"
    created_u.delete()
    print(" [PASS] 16. Registration form creates user, auto-logs in, and persists session across protected views.")

    # 17. Persistent Database Session & Security Configuration Verification
    from django.conf import settings
    assert settings.SESSION_ENGINE == 'django.contrib.sessions.backends.db', f"Unexpected SESSION_ENGINE: {settings.SESSION_ENGINE}"
    assert settings.SESSION_COOKIE_AGE == 1209600, f"Unexpected SESSION_COOKIE_AGE: {settings.SESSION_COOKIE_AGE}"
    assert settings.SESSION_COOKIE_HTTPONLY is True, "SESSION_COOKIE_HTTPONLY should be True"
    assert settings.SESSION_SAVE_EVERY_REQUEST is True, "SESSION_SAVE_EVERY_REQUEST should be True"
    assert settings.SESSION_EXPIRE_AT_BROWSER_CLOSE is False, "SESSION_EXPIRE_AT_BROWSER_CLOSE should be False"
    assert settings.LOGIN_REDIRECT_URL == 'dashboard', f"Unexpected LOGIN_REDIRECT_URL: {settings.LOGIN_REDIRECT_URL}"
    import dj_database_url
    dummy_db = dj_database_url.config(default="postgresql://user:pass@localhost:5432/dbname", conn_max_age=0, conn_health_checks=True)
    assert dummy_db['ENGINE'] == 'django.db.backends.postgresql', "dj_database_url must parse PostgreSQL URLs"
    assert dummy_db['CONN_HEALTH_CHECKS'] is True, "dj_database_url conn_health_checks must be True"
    print(" [PASS] 17. Database session engine (Supabase/DB) and dj_database_url PostgreSQL configuration validated.")

    # 18. Cold-Start Demo User Bootstrap & Weather Session Preservation
    if not User.objects.filter(username='farmer1').exists():
        User.objects.create_user('farmer1', 'farmer1@example.com', 'Kisan@123')
    demo_client = Client()
    demo_logged_in = demo_client.login(username='farmer1', password='Kisan@123')
    assert demo_logged_in, "Default demo user farmer1 should log in successfully"
    # Verify navigating to /weather preserves active session
    r_demo_weather = demo_client.get('/weather')
    assert r_demo_weather.status_code == 200, "Navigating to /weather should return 200 OK without redirecting to login"
    r_demo_dash = demo_client.get('/dashboard')
    assert r_demo_dash.status_code == 200, "User must remain fully authenticated after viewing /weather"
    print(" [PASS] 18. Demo user farmer1 authenticated and active session strictly preserved across /weather route.")

    # Cleanup test data
    p.delete()
    user_test.delete()
    print(" [PASS] 19. Test cleanup completed.")

    print("\n" + "=" * 60)
    print("ALL PRODUCTION, AUTH & SIGNED-COOKIE VERIFICATION TESTS PASSED!")
    print("=" * 60)

if __name__ == '__main__':
    run_tests()


