**Date: 2025-12-25**

### **Plan for Dynamic Profile Settings on "Sozlamalar" Page**

The goal is to make the "Profil sozlamalari" (Profile settings) and "Parolni o'zgartirish" (Change Password) sections of the `index.html` template fully functional by integrating Django forms and backend logic.

---

#### **1. Update `main/forms.py` (Verify this is the current state)**

**File:** `main/forms.py`

```python
from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from .models import Truck, AdminUser

class TruckForm(forms.ModelForm):
    class Meta:
        model = Truck
        fields = ['driver_profile', 'license_plate', 'vehicle_type', 'is_active']

class AdminUserUpdateForm(forms.ModelForm):
    class Meta:
        model = AdminUser
        fields = ['full_name', 'email', 'profile_picture']
        # Add widgets for styling if needed, e.g.:
        # widgets = {
        #     'full_name': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200'}),
        #     'email': forms.EmailInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200'}),
        #     'profile_picture': forms.FileInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200'}),
        # }


class AdminPasswordChangeForm(PasswordChangeForm):
    # Customizes widgets for existing fields from Django's PasswordChangeForm
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({
            'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200',
            'placeholder': 'Eski parol'
        })
        self.fields['new_password1'].widget.attrs.update({
            'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200',
            'placeholder': 'Yangi parol'
        })
        self.fields['new_password2'].widget.attrs.update({
            'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200',
            'placeholder': 'Yangi parolni tasdiqlash'
        })

```

---

#### **2. Update `main/views.py` (Verify this is the current state)**

**File:** `main/views.py`

**A. Add necessary imports:**
Ensure these imports are at the top of the file:

```python
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from .forms import TruckForm, AdminUserUpdateForm, AdminPasswordChangeForm # Add new forms
```

**B. Modify the `dashboard` view to pass `admin_user_email`:**
Update the line setting `admin_user_email` in the `context`:

```python
    if request.user.is_authenticated:
        context['admin_user_full_name'] = request.user.full_name if request.user.full_name else request.user.username
        context['admin_user_email'] = request.user.email # Pass email
        context['admin_user_profile_picture_url'] = request.user.profile_picture.url if request.user.profile_picture and request.user.profile_picture.name else None
```

**C. Add a new `settings_view` function:**

This view will handle the logic for displaying the settings page and processing form submissions for profile and password updates. This function should be added within `main/views.py`.

```python
@login_required
@user_passes_test(is_superuser)
def settings_view(request):
    if request.method == 'POST':
        profile_form = AdminUserUpdateForm(request.POST, request.FILES, instance=request.user)
        password_form = AdminPasswordChangeForm(user=request.user, data=request.POST)

        if 'profile_update' in request.POST: # Check if profile update form was submitted
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profil muvaffaqiyatli yangilandi!')
            else:
                messages.error(request, 'Profilni yangilashda xato yuz berdi.')
        
        elif 'password_change' in request.POST: # Check if password change form was submitted
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user) # Important! Update the session
                messages.success(request, 'Parol muvaffaqiyatli o\'zgartirildi!')
            else:
                messages.error(request, 'Parolni o\'zgartirishda xato yuz berdi.')
        
        # Redirect back to settings page to show messages and updated forms
        return redirect('settings') 

    else: # GET request
        profile_form = AdminUserUpdateForm(instance=request.user)
        password_form = AdminPasswordChangeForm(user=request.user)
    
    context = {
        'profile_form': profile_form,
        'password_form': password_form,
        # Pass other necessary context for the settings page, e.g., user details
        'admin_user_full_name': request.user.full_name if request.user.full_name else request.user.username,
        'admin_user_email': request.user.email,
        'admin_user_profile_picture_url': request.user.profile_picture.url if request.user.profile_picture and request.user.profile_picture.name else None,
        # Also include any other context variables that 'index.html' needs from the dashboard view
        # For simplicity, for now we only pass settings-related context.
        # If 'index.html' needs more global context (like total_trucks etc.),
        # this view would need to replicate that logic from the 'dashboard' view.
    }
    return render(request, 'index.html', context)
```

---

#### **3. Update `main/urls.py` (Verify this is the current state)**

**File:** `main/urls.py`

Add a URL pattern for the `settings_view`:

```python
from django.urls import path
from . import views

urlpatterns = [
    # ... other url patterns ...
    path('settings/', views.settings_view, name='settings'),
]
```

---

#### **4. Update `main/templates/index.html` (Apply these changes by overwriting the specific sections)**

**File:** `main/templates/index.html`

**A. Update the "Profil sozlamalari" section:**
Locate the HTML block starting with `<h3 class="text-xl font-semibold text-gray-700 dark:text-gray-200 mb-4 border-b dark:border-gray-700 pb-3">Profil sozlamalari</h3>` and ending just before `<h3 class="text-xl font-semibold text-gray-700 dark:text-gray-200 mb-4 border-b dark:border-gray-700 pb-3 mt-8">Parolni o'zgartirish</h3>`.

Replace that entire block with the following `new_profile_form_section`:

```html
                            <h3 class="text-xl font-semibold text-gray-700 dark:text-gray-200 mb-4 border-b dark:border-gray-700 pb-3">Profil sozlamalari</h3>
                            <form method="post" enctype="multipart/form-data" id="profile-settings-form" action="{% url 'settings' %}">
                                {% csrf_token %}
                                {% if profile_form.non_field_errors %}
                                    <div class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative mb-4" role="alert">
                                        {% for error in profile_form.non_field_errors %}
                                            <p>{{ error }}</p>
                                        {% endfor %}
                                    </div>
                                {% endif %}
                                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                                    <div>
                                        <label class="block text-gray-700 dark:text-gray-300 text-sm font-bold mb-2" for="{{ profile_form.full_name.id_for_label }}">Ism</label>
                                        {{ profile_form.full_name }}
                                        {% if profile_form.full_name.errors %}
                                            {% for error in profile_form.full_name.errors %}
                                                <p class="text-red-500 text-xs italic">{{ error }}</p>
                                            {% endfor %}
                                        {% endif %}
                                    </div>
                                    <div>
                                        <label class="block text-gray-700 dark:text-gray-300 text-sm font-bold mb-2" for="{{ profile_form.email.id_for_label }}">Email</label>
                                        {{ profile_form.email }}
                                        {% if profile_form.email.errors %}
                                            {% for error in profile_form.email.errors %}
                                                <p class="text-red-500 text-xs italic">{{ error }}</p>
                                            {% endfor %}
                                        {% endif %}
                                    </div>
                                    <div class="md:col-span-2">
                                        <label class="block text-gray-700 dark:text-gray-300 text-sm font-bold mb-2" for="{{ profile_form.profile_picture.id_for_label }}">Profil rasmi</label>
                                        {{ profile_form.profile_picture }}
                                        {% if profile_form.profile_picture.errors %}
                                            {% for error in profile_form.profile_picture.errors %}
                                                <p class="text-red-500 text-xs italic">{{ error }}</p>
                                            {% endfor %}
                                        {% endif %}
                                        {% if admin_user_profile_picture_url %}
                                            <p class="text-sm text-gray-500 dark:text-gray-400 mt-2">Joriy rasm: <img src="{{ admin_user_profile_picture_url }}" alt="{{ admin_user_full_name }}" class="w-16 h-16 rounded-full object-cover inline-block ml-2"></p>
                                        {% endif %}
                                    </div>
                                </div>
                                <div class="mt-6 text-right">
                                    <button type="submit" name="profile_update" class="bg-blue-500 text-white font-bold py-2 px-6 rounded-md hover:bg-blue-600 transition-colors">Saqlash</button>
                                </div>
                            </form>
```

**B. Update the "Parolni o'zgartirish" section:**
Locate the HTML block starting with `<h3 class="text-xl font-semibold text-gray-700 dark:text-gray-200 mb-4 border-b dark:border-gray-700 pb-3 mt-8">Parolni o'zgartirish</h3>` and ending just before `<div class="bg-white dark:bg-slate-900 p-6 rounded-lg shadow-md">` (the notification settings block).

Replace that entire block with the following `new_password_form_section`:

```html
                            <h3 class="text-xl font-semibold text-gray-700 dark:text-gray-200 mb-4 border-b dark:border-gray-700 pb-3 mt-8">Parolni o'zgartirish</h3>
                            <form method="post" id="password-change-form" action="{% url 'settings' %}">
                                {% csrf_token %}
                                {% if password_form.non_field_errors %}
                                    <div class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative mb-4" role="alert">
                                        {% for error in password_form.non_field_errors %}
                                            <p>{{ error }}</p>
                                        {% endfor %}
                                    </div>
                                {% endif %}
                                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                                    <div>
                                        <label class="block text-gray-700 dark:text-gray-300 text-sm font-bold mb-2" for="{{ password_form.old_password.id_for_label }}">Eski parol</label>
                                        {{ password_form.old_password }}
                                        {% if password_form.old_password.errors %}
                                            {% for error in password_form.old_password.errors %}
                                                <p class="text-red-500 text-xs italic">{{ error }}</p>
                                            {% endfor %}
                                        {% endif %}
                                    </div>
                                    <div>
                                        <label class="block text-gray-700 dark:text-gray-300 text-sm font-bold mb-2" for="{{ password_form.new_password1.id_for_label }}">Yangi parol</label>
                                        {{ password_form.new_password1 }}
                                        {% if password_form.new_password1.errors %}
                                            {% for error in password_form.new_password1.errors %}
                                                <p class="text-red-500 text-xs italic">{{ error }}</p>
                                            {% endfor %}
                                        {% endif %}
                                    </div>
                                    <div>
                                        <label class="block text-gray-700 dark:text-gray-300 text-sm font-bold mb-2" for="{{ password_form.new_password2.id_for_label }}">Yangi parolni tasdiqlash</label>
                                        {{ password_form.new_password2 }}
                                        {% if password_form.new_password2.errors %}
                                            {% for error in password_form.new_password2.errors %}
                                                <p class="text-red-500 text-xs italic">{{ error }}</p>
                                            {% endfor %}
                                        {% endif %}
                                    </div>
                                </div>
                                <div class="mt-6 text-right">
                                    <button type="submit" name="password_change" class="bg-blue-500 text-white font-bold py-2 px-6 rounded-md hover:bg-blue-600 transition-colors">Parolni o'zgartirish</button>
                                </div>
                            </form>
```