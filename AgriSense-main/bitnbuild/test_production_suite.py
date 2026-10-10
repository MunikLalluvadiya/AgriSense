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
    print(" [PASS] 11. Agro-meteorology forecast view functional with OpenWeatherMap data.")

    # Cleanup test data
    p.delete()
    user_test.delete()
    print(" [PASS] 12. Test cleanup completed.")

    print("\n" + "=" * 60)
    print("ALL 12 PRODUCTION TESTS PASSED WITH ZERO ERRORS!")
    print("=" * 60)

if __name__ == '__main__':
    run_tests()
