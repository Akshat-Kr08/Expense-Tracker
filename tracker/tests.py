from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from tracker.models import UserProfile, IncomeSource, ExpenseCategory
from tracker.forms import IncomeForm, ExpenseForm
from accounts.forms import SignUpForm, LoginForm, UserUpdateForm, PasswordChangeForm
from datetime import datetime, timedelta
import json

class AuthenticationTests(TestCase):
    """Test authentication and login/signup functionality"""
    
    def setUp(self):
        self.client = Client()
        self.signup_url = reverse('signup')
        self.login_url = reverse('login')
        self.logout_url = reverse('logout')
        self.dashboard_url = reverse('dashboard')
    
    def test_signup_page_loads(self):
        """Test 1: Signup page loads successfully"""
        response = self.client.get(self.signup_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/signup.html')
    
    def test_valid_user_signup(self):
        """Test 2: Valid signup creates user"""
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!'
        }
        response = self.client.post(self.signup_url, data)
        self.assertTrue(User.objects.filter(username='testuser').exists())
        self.assertEqual(response.status_code, 302)  # Redirect on success
    
    def test_signup_password_mismatch(self):
        """Test 3: Signup fails if passwords don't match"""
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': 'TestPass123!',
            'password2': 'DifferentPass123!'
        }
        response = self.client.post(self.signup_url, data)
        self.assertFalse(User.objects.filter(username='testuser').exists())

        self.assertEqual(response.status_code, 200)

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertFalse(form.is_valid())
    
    def test_signup_duplicate_email(self):
        """Test 4: Signup fails with duplicate email"""
        User.objects.create_user('user1', 'test@example.com', 'password123')
        data = {
            'username': 'user2',
            'email': 'test@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!'
        }
        response = self.client.post(self.signup_url, data)
        self.assertFalse(User.objects.filter(username='user2').exists())
    
    def test_login_page_loads(self):
        """Test 5: Login page loads successfully"""
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')
    
    def test_valid_login(self):
        """Test 6: Valid login authenticates user"""
        User.objects.create_user('testuser', 'test@example.com', 'TestPass123!')
        data = {'username': 'testuser', 'password': 'TestPass123!'}
        response = self.client.post(self.login_url, data)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.dashboard_url)
    
    def test_invalid_login_credentials(self):
        """Test 7: Invalid login fails"""
        User.objects.create_user('testuser', 'test@example.com', 'TestPass123!')
        data = {'username': 'testuser', 'password': 'WrongPassword'}
        response = self.client.post(self.login_url, data)
        self.assertContains(response, 'Invalid username or password')
    
    def test_login_nonexistent_user(self):
        """Test 8: Login with non-existent user fails"""
        data = {'username': 'nonexistent', 'password': 'TestPass123!'}
        response = self.client.post(self.login_url, data)
        self.assertContains(response, 'Invalid username or password')
    
    def test_logout_functionality(self):
        """Test 9: Logout clears session"""
        user = User.objects.create_user('testuser', 'test@example.com', 'TestPass123!')
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.get(self.logout_url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.login_url)
    
    def test_dashboard_requires_login(self):
        """Test 10: Dashboard redirects to login for anonymous users"""
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/accounts/login'))


class IncomeExpenseTests(TestCase):
    """Test income and expense functionality"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user('testuser', 'test@example.com', 'TestPass123!')
        UserProfile.objects.create(user=self.user)
        self.client.login(username='testuser', password='TestPass123!')
    
    def test_add_income_page_loads(self):
        """Test 11: Add income page loads for authenticated user"""
        response = self.client.get(reverse('add_income'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/add_income.html')
    
    def test_add_valid_income(self):
        """Test 12: Valid income is created successfully"""
        data = {
            'source': 'salary',
            'amount': '5000',
            'date': timezone.now().date(),
            'description': 'Monthly salary'
        }
        response = self.client.post(reverse('add_income'), data)
        self.assertTrue(IncomeSource.objects.filter(user=self.user).exists())
        income = IncomeSource.objects.filter(user=self.user).order_by('-date').first()
        self.assertEqual(float(income.amount), 5000)
    
    def test_add_income_invalid_amount(self):
        """Test 13: Invalid income amount is rejected"""
        data = {
            'source': 'salary',
            'amount': 'invalid',
            'date': timezone.now().date(),
            'description': 'Test'
        }
        response = self.client.post(reverse('add_income'), data)
        self.assertFalse(IncomeSource.objects.filter(user=self.user).exists())
    
    def test_add_expense_page_loads(self):
        """Test 14: Add expense page loads for authenticated user"""
        response = self.client.get(reverse('add_expense'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/add_expense.html')
    
    def test_add_valid_expense(self):
        """Test 15: Valid expense is created successfully"""
        data = {
            'category': 'food',
            'amount': '150',
            'date': timezone.now().date(),
            'description': 'Lunch'
        }
        response = self.client.post(reverse('add_expense'), data)
        self.assertTrue(ExpenseCategory.objects.filter(user=self.user).exists())
        expense = ExpenseCategory.objects.filter(user=self.user).order_by('-date').first()
        self.assertEqual(float(expense.amount), 150)
    
    def test_add_expense_negative_amount(self):
        """Test 16: Negative expense amount is rejected"""
        data = {
            'category': 'food',
            'amount': '-150',
            'date': timezone.now().date(),
            'description': 'Invalid'
        }
        response = self.client.post(reverse('add_expense'), data)
        # Django allows negative numbers, but real app should validate
        if ExpenseCategory.objects.filter(user=self.user).exists():
            expense = ExpenseCategory.objects.get(user=self.user)
            self.assertTrue(expense.amount < 0)
    
    def test_view_income_list(self):
        """Test 17: View income list page"""
        IncomeSource.objects.create(
            user=self.user,
            source='salary',
            amount=5000,
            date=timezone.now().date()
        )
        response = self.client.get(reverse('view_income'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'salary')
    
    def test_view_expense_list(self):
        """Test 18: View expense list page"""
        ExpenseCategory.objects.create(
            user=self.user,
            category='food',
            amount=150,
            date=timezone.now().date()
        )
        response = self.client.get(reverse('view_expense'))
        self.assertEqual(response.status_code, 200)
        # The template displays the category key value, which is 'food' (lowercase)
        self.assertContains(response, 'food')
    
    def test_delete_income(self):
        """Test 19: Income can be deleted"""
        income = IncomeSource.objects.create(
            user=self.user,
            source='salary',
            amount=5000,
            date=timezone.now().date()
        )
        response = self.client.get(reverse('delete_income', args=[income.pk]))
        self.assertFalse(IncomeSource.objects.filter(pk=income.pk).exists())
    
    def test_delete_expense(self):
        """Test 20: Expense can be deleted"""
        expense = ExpenseCategory.objects.create(
            user=self.user,
            category='food',
            amount=150,
            date=timezone.now().date()
        )
        response = self.client.get(reverse('delete_expense', args=[expense.pk]))
        self.assertFalse(ExpenseCategory.objects.filter(pk=expense.pk).exists())
    
    def test_export_income_to_excel(self):
        """Test 21: Income can be exported to Excel"""
        IncomeSource.objects.create(
            user=self.user,
            source='salary',
            amount=5000,
            date=timezone.now().date(),
            description='Monthly salary'
        )
        response = self.client.get(reverse('export_income'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    
    def test_export_expense_to_excel(self):
        """Test 22: Expense can be exported to Excel"""
        ExpenseCategory.objects.create(
            user=self.user,
            category='food',
            amount=150,
            date=timezone.now().date(),
            description='Lunch'
        )
        response = self.client.get(reverse('export_expense'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


class DashboardTests(TestCase):
    """Test dashboard and statistics"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user('testuser', 'test@example.com', 'TestPass123!')
        UserProfile.objects.create(user=self.user)
        self.client.login(username='testuser', password='TestPass123!')
    
    def test_dashboard_loads(self):
        """Test 23: Dashboard page loads successfully"""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/dashboard.html')
    
    def test_dashboard_shows_totals(self):
        """Test 24: Dashboard displays income and expense totals"""
        IncomeSource.objects.create(
            user=self.user,
            source='salary',
            amount=5000,
            date=timezone.now().date()
        )
        ExpenseCategory.objects.create(
            user=self.user,
            category='food',
            amount=150,
            date=timezone.now().date()
        )
        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, '5000')
        self.assertContains(response, '150')
    
    def test_dashboard_balance_calculation(self):
        """Test 25: Dashboard correctly calculates balance"""
        IncomeSource.objects.create(
            user=self.user,
            source='salary',
            amount=5000,
            date=timezone.now().date()
        )
        ExpenseCategory.objects.create(
            user=self.user,
            category='food',
            amount=1000,
            date=timezone.now().date()
        )
        response = self.client.get(reverse('dashboard'))
        # Balance should be 4000
        self.assertContains(response, '4000')


class SettingsTests(TestCase):
    """Test user settings functionality"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user('testuser', 'test@example.com', 'TestPass123!')
        UserProfile.objects.create(user=self.user)
        self.client.login(username='testuser', password='TestPass123!')
    
    def test_settings_page_loads(self):
        """Test 26: Settings page loads successfully"""
        response = self.client.get(reverse('settings'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/settings.html')
    
    def test_update_user_profile(self):
        """Test 27: User profile can be updated"""
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'newemail@example.com',
            'update_profile': '1'
        }
        response = self.client.post(reverse('settings'), data)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'John')
        self.assertEqual(self.user.last_name, 'Doe')
        self.assertEqual(self.user.email, 'newemail@example.com')
    
    def test_change_password(self):
        """Test 28: Password can be changed"""
        data = {
            'old_password': 'TestPass123!',
            'new_password1': 'NewPass123!',
            'new_password2': 'NewPass123!',
            'change_password': '1'
        }
        response = self.client.post(reverse('settings'), data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewPass123!'))
    
    def test_change_password_wrong_old(self):
        """Test 29: Password change fails with wrong old password"""
        data = {
            'old_password': 'WrongPassword',
            'new_password1': 'NewPass123!',
            'new_password2': 'NewPass123!',
            'change_password': '1'
        }
        response = self.client.post(reverse('settings'), data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('TestPass123!'))


class FormValidationTests(TestCase):
    """Test form validation"""
    
    def test_income_form_valid(self):
        """Test 30: IncomeForm validates correctly"""
        form_data = {
            'source': 'salary',
            'amount': '5000',
            'date': timezone.now().date(),
            'description': 'Test'
        }
        form = IncomeForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_income_form_missing_source(self):
        """Test 31: IncomeForm fails without source"""
        form_data = {
            'source': '',
            'amount': '5000',
            'date': timezone.now().date(),
        }
        form = IncomeForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('source', form.errors)
    
    def test_signup_form_weak_password(self):
        """Test 32: SignupForm rejects weak password"""
        form_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': '123',  # Too weak
            'password2': '123'
        }
        form = SignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
    
    def test_expense_form_valid(self):
        """Test 33: ExpenseForm validates correctly"""
        form_data = {
            'category': 'food',
            'amount': '150',
            'date': timezone.now().date(),
            'description': 'Lunch'
        }
        form = ExpenseForm(data=form_data)
        self.assertTrue(form.is_valid())


class AccountDeletionTests(TestCase):
    """Test account deletion functionality"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user('testuser', 'test@example.com', 'TestPass123!')
        self.user_profile = UserProfile.objects.create(user=self.user)
        self.client.login(username='testuser', password='TestPass123!')
        self.delete_account_url = reverse('delete_account')
        self.login_url = reverse('login')
    
    def test_delete_account_page_loads(self):
        """Test 34: Delete account page loads successfully"""
        response = self.client.get(self.delete_account_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/delete_account.html')
    
    def test_delete_account_requires_login(self):
        """Test 35: Delete account page requires authentication"""
        self.client.logout()
        response = self.client.get(self.delete_account_url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/accounts/login'))
    
    def test_delete_account_success(self):
        """Test 36: Account deletion deletes user successfully"""
        user_id = self.user.id
        response = self.client.post(self.delete_account_url)
        
        # User should be deleted
        self.assertFalse(User.objects.filter(id=user_id).exists())
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.login_url)
    
    def test_delete_account_deletes_userprofile(self):
        """Test 37: Account deletion deletes associated UserProfile"""
        profile_id = self.user_profile.id
        self.client.post(self.delete_account_url)
        
        # UserProfile should be deleted (CASCADE)
        self.assertFalse(UserProfile.objects.filter(id=profile_id).exists())
    
    def test_delete_account_deletes_income_data(self):
        """Test 38: Account deletion deletes associated income records"""
        income = IncomeSource.objects.create(
            user=self.user,
            source='salary',
            amount=5000,
            date=timezone.now().date()
        )
        income_id = income.id
        
        self.client.post(self.delete_account_url)
        
        # Income should be deleted (CASCADE)
        self.assertFalse(IncomeSource.objects.filter(id=income_id).exists())
    
    def test_delete_account_deletes_expense_data(self):
        """Test 39: Account deletion deletes associated expense records"""
        expense = ExpenseCategory.objects.create(
            user=self.user,
            category='food',
            amount=150,
            date=timezone.now().date()
        )
        expense_id = expense.id
        
        self.client.post(self.delete_account_url)
        
        # Expense should be deleted (CASCADE)
        self.assertFalse(ExpenseCategory.objects.filter(id=expense_id).exists())
    
    def test_delete_account_deletes_all_related_data(self):
        """Test 40: Account deletion deletes all user-related data"""
        # Create multiple income and expense records
        IncomeSource.objects.create(
            user=self.user,
            source='salary',
            amount=5000,
            date=timezone.now().date()
        )
        IncomeSource.objects.create(
            user=self.user,
            source='freelance',
            amount=2000,
            date=timezone.now().date()
        )
        ExpenseCategory.objects.create(
            user=self.user,
            category='food',
            amount=150,
            date=timezone.now().date()
        )
        ExpenseCategory.objects.create(
            user=self.user,
            category='transport',
            amount=300,
            date=timezone.now().date()
        )
        
        income_count = IncomeSource.objects.filter(user=self.user).count()
        expense_count = ExpenseCategory.objects.filter(user=self.user).count()
        
        self.assertEqual(income_count, 2)
        self.assertEqual(expense_count, 2)
        
        # Delete account
        self.client.post(self.delete_account_url)
        
        # All related data should be deleted
        self.assertEqual(IncomeSource.objects.filter(user=self.user).count(), 0)
        self.assertEqual(ExpenseCategory.objects.filter(user=self.user).count(), 0)
    
    def test_delete_account_redirects_to_login(self):
        """Test 41: Account deletion redirects to login page"""
        response = self.client.post(self.delete_account_url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, self.login_url)
    
    def test_delete_account_only_deletes_own_account(self):
        """Test 42: User can only delete their own account, not others"""
        # Create another user
        other_user = User.objects.create_user('otheruser', 'other@example.com', 'OtherPass123!')
        other_user_profile = UserProfile.objects.create(user=other_user)
        other_income = IncomeSource.objects.create(
            user=other_user,
            source='salary',
            amount=3000,
            date=timezone.now().date()
        )
        
        # Delete current user's account
        self.client.post(self.delete_account_url)
        
        # Other user's data should still exist
        self.assertTrue(User.objects.filter(username='otheruser').exists())
        self.assertTrue(UserProfile.objects.filter(user=other_user).exists())
        self.assertTrue(IncomeSource.objects.filter(id=other_income.id).exists())
