"""
RePlate - Selenium Integration Tests
Requirements: pip install selenium webdriver-manager
Run: pytest tests/test_selenium.py -v
Make sure the app is running at http://localhost:5000 before running these tests.
"""
import pytest
import time
import random
import string
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = 'http://localhost:5000'


# ─── FIXTURES ────────────────────────────────────────────────────────────────

@pytest.fixture(scope='session')
def driver():
    """Set up Chrome WebDriver."""
    options = Options()
    options.add_argument('--headless')          # Run without opening browser
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1280,800')

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(5)

    yield driver
    driver.quit()


@pytest.fixture(scope='session')
def wait(driver):
    return WebDriverWait(driver, 10)


def random_email():
    suffix = ''.join(random.choices(string.ascii_lowercase, k=6))
    return f'test_{suffix}@replate.com'


# ─── HOME PAGE TESTS ──────────────────────────────────────────────────────────

class TestHomePage:

    def test_home_page_loads(self, driver):
        driver.get(BASE_URL)
        assert 'RePlate' in driver.title or 'RePlate' in driver.page_source

    def test_home_has_nav(self, driver):
        driver.get(BASE_URL)
        nav = driver.find_element(By.TAG_NAME, 'nav')
        assert nav is not None

    def test_home_has_hero(self, driver):
        driver.get(BASE_URL)
        hero = driver.find_element(By.CLASS_NAME, 'hero')
        assert hero is not None

    def test_home_logo_visible(self, driver):
        driver.get(BASE_URL)
        logo = driver.find_element(By.CLASS_NAME, 'nav-logo')
        assert logo.is_displayed()

    def test_find_food_button_exists(self, driver):
        driver.get(BASE_URL)
        btn = driver.find_element(By.LINK_TEXT, 'Find Food Near Me →')
        assert btn.is_displayed()

    def test_find_food_button_navigates(self, driver, wait):
        driver.get(BASE_URL)
        btn = driver.find_element(By.LINK_TEXT, 'Find Food Near Me →')
        btn.click()
        wait.until(EC.url_contains('food_list'))
        assert 'food_list' in driver.current_url


# ─── REGISTER PAGE TESTS ──────────────────────────────────────────────────────

class TestRegisterPage:

    def test_register_page_loads(self, driver):
        driver.get(f'{BASE_URL}/register.html')
        assert 'RePlate' in driver.page_source

    def test_register_form_fields_exist(self, driver):
        driver.get(f'{BASE_URL}/register.html')
        assert driver.find_element(By.ID, 'name')
        assert driver.find_element(By.ID, 'email')
        assert driver.find_element(By.ID, 'password')

    def test_register_role_selector_exists(self, driver):
        driver.get(f'{BASE_URL}/register.html')
        customer = driver.find_element(By.ID, 'role-customer')
        restaurant = driver.find_element(By.ID, 'role-restaurant')
        assert customer.is_displayed()
        assert restaurant.is_displayed()

    def test_register_customer_success(self, driver, wait):
        driver.get(f'{BASE_URL}/register.html')
        email = random_email()

        driver.find_element(By.ID, 'name').send_keys('Test Customer')
        driver.find_element(By.ID, 'email').send_keys(email)
        driver.find_element(By.ID, 'phone').send_keys('9876543210')
        driver.find_element(By.ID, 'password').send_keys('test123')
        driver.find_element(By.ID, 'confirm-password').send_keys('test123')

        driver.find_element(By.ID, 'role-customer').click()
        driver.find_element(By.ID, 'reg-btn').click()

        # Should redirect to login after success
        wait.until(EC.url_contains('login'))
        assert 'login' in driver.current_url

    def test_register_restaurant_success(self, driver, wait):
        driver.get(f'{BASE_URL}/register.html')
        email = random_email()

        driver.find_element(By.ID, 'role-restaurant').click()
        driver.find_element(By.ID, 'name').send_keys('Test Restaurant')
        driver.find_element(By.ID, 'email').send_keys(email)
        driver.find_element(By.ID, 'phone').send_keys('9876543210')
        driver.find_element(By.ID, 'password').send_keys('test123')
        driver.find_element(By.ID, 'confirm-password').send_keys('test123')

        driver.find_element(By.ID, 'reg-btn').click()
        wait.until(EC.url_contains('login'))
        assert 'login' in driver.current_url

    def test_register_password_mismatch(self, driver):
        driver.get(f'{BASE_URL}/register.html')

        driver.find_element(By.ID, 'name').send_keys('Test User')
        driver.find_element(By.ID, 'email').send_keys(random_email())
        driver.find_element(By.ID, 'password').send_keys('pass123')
        driver.find_element(By.ID, 'confirm-password').send_keys('different')
        driver.find_element(By.ID, 'reg-btn').click()

        error = driver.find_element(By.ID, 'error-msg')
        assert error.is_displayed()
        assert 'match' in error.text.lower()

    def test_register_empty_form(self, driver):
        driver.get(f'{BASE_URL}/register.html')
        driver.find_element(By.ID, 'reg-btn').click()
        error = driver.find_element(By.ID, 'error-msg')
        assert error.is_displayed()


# ─── LOGIN PAGE TESTS ─────────────────────────────────────────────────────────

class TestLoginPage:

    def test_login_page_loads(self, driver):
        driver.get(f'{BASE_URL}/login.html')
        assert driver.find_element(By.ID, 'email')
        assert driver.find_element(By.ID, 'password')

    def test_login_wrong_credentials(self, driver, wait):
        driver.get(f'{BASE_URL}/login.html')
        driver.find_element(By.ID, 'email').send_keys('nobody@test.com')
        driver.find_element(By.ID, 'password').send_keys('wrongpass')
        driver.find_element(By.ID, 'login-btn').click()
        time.sleep(1)
        error = driver.find_element(By.ID, 'error-msg')
        assert error.is_displayed()

    def test_login_empty_form(self, driver):
        driver.get(f'{BASE_URL}/login.html')
        driver.find_element(By.ID, 'login-btn').click()
        error = driver.find_element(By.ID, 'error-msg')
        assert error.is_displayed()


# ─── FULL FLOW: REGISTER → LOGIN → DASHBOARD ──────────────────────────────────

class TestFullFlow:

    def test_restaurant_full_flow(self, driver, wait):
        """Register a restaurant, log in, reach dashboard."""
        email = random_email()
        password = 'Test@1234'

        # Register
        driver.get(f'{BASE_URL}/register.html')
        driver.find_element(By.ID, 'role-restaurant').click()
        driver.find_element(By.ID, 'name').clear()
        driver.find_element(By.ID, 'name').send_keys('Selenium Restaurant')
        driver.find_element(By.ID, 'email').clear()
        driver.find_element(By.ID, 'email').send_keys(email)
        driver.find_element(By.ID, 'phone').send_keys('9000000001')
        driver.find_element(By.ID, 'password').clear()
        driver.find_element(By.ID, 'password').send_keys(password)
        driver.find_element(By.ID, 'confirm-password').clear()
        driver.find_element(By.ID, 'confirm-password').send_keys(password)
        driver.find_element(By.ID, 'reg-btn').click()
        wait.until(EC.url_contains('login'))

        # Login
        driver.find_element(By.ID, 'email').send_keys(email)
        driver.find_element(By.ID, 'password').send_keys(password)
        driver.find_element(By.ID, 'login-btn').click()
        wait.until(EC.url_contains('restaurant_dashboard'))
        assert 'restaurant_dashboard' in driver.current_url

    def test_customer_full_flow(self, driver, wait):
        """Register a customer, log in, reach food listings."""
        email = random_email()
        password = 'Test@1234'

        # Register
        driver.get(f'{BASE_URL}/register.html')
        driver.find_element(By.ID, 'role-customer').click()
        driver.find_element(By.ID, 'name').clear()
        driver.find_element(By.ID, 'name').send_keys('Selenium Customer')
        driver.find_element(By.ID, 'email').clear()
        driver.find_element(By.ID, 'email').send_keys(email)
        driver.find_element(By.ID, 'phone').send_keys('9000000002')
        driver.find_element(By.ID, 'password').clear()
        driver.find_element(By.ID, 'password').send_keys(password)
        driver.find_element(By.ID, 'confirm-password').clear()
        driver.find_element(By.ID, 'confirm-password').send_keys(password)
        driver.find_element(By.ID, 'reg-btn').click()
        wait.until(EC.url_contains('login'))

        # Login
        driver.find_element(By.ID, 'email').send_keys(email)
        driver.find_element(By.ID, 'password').send_keys(password)
        driver.find_element(By.ID, 'login-btn').click()
        wait.until(EC.url_contains('food_list'))
        assert 'food_list' in driver.current_url


# ─── FOOD LISTINGS PAGE TESTS ─────────────────────────────────────────────────

class TestFoodListPage:

    def test_food_list_loads(self, driver):
        driver.get(f'{BASE_URL}/food_list.html')
        assert 'RePlate' in driver.page_source

    def test_food_list_has_search(self, driver):
        driver.get(f'{BASE_URL}/food_list.html')
        search = driver.find_element(By.ID, 'search-input')
        assert search.is_displayed()

    def test_food_list_has_filters(self, driver):
        driver.get(f'{BASE_URL}/food_list.html')
        price_filter = driver.find_element(By.ID, 'filter-price')
        sort_filter = driver.find_element(By.ID, 'filter-sort')
        assert price_filter.is_displayed()
        assert sort_filter.is_displayed()

    def test_food_list_grid_exists(self, driver):
        driver.get(f'{BASE_URL}/food_list.html')
        grid = driver.find_element(By.ID, 'food-grid')
        assert grid is not None
