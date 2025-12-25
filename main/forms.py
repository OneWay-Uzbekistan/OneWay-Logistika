from django import forms
from django.contrib.auth.forms import PasswordChangeForm, UserCreationForm
from .models import Truck, AdminUser, Load, Client

class TruckForm(forms.ModelForm):
    class Meta:
        model = Truck
        fields = ['driver_profile', 'license_plate', 'vehicle_type', 'is_active']

class AdminUserUpdateForm(forms.ModelForm):
    class Meta:
        model = AdminUser
        fields = ['full_name', 'email', 'profile_picture']

class AdminPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Eski parol'})
        self.fields['new_password1'].widget.attrs.update({'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Yangi parol'})
        self.fields['new_password2'].widget.attrs.update({'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Yangi parolni tasdiqlash'})

class AdminUserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Parol'}))
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Parolni tasdiqlash'}))

    class Meta:
        model = AdminUser
        fields = ['username', 'email', 'full_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Foydalanuvchi nomi'}),
            'email': forms.EmailInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Elektron pochta'}),
            'full_name': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'To\'liq ism'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', "Parollar mos kelmaydi.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

class SuperuserCreationForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = AdminUser
        fields = AdminUserCreationForm.Meta.fields + ['is_superuser', 'is_staff']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Foydalanuvchi nomi'}),
            'email': forms.EmailInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Elektron pochta'}),
            'full_name': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'To\'liq ism'}),
            'is_superuser': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['is_superuser'].initial = True
        self.fields['is_staff'].initial = True

class LoadForm(forms.ModelForm):
    class Meta:
        model = Load
        fields = ['name', 'client', 'price', 'adress_from', 'adress_to', 'weight', 'required_vehicle']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Yuk nomi'}),
            'client': forms.Select(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200'}),
            'price': forms.NumberInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Narx'}),
            'adress_from': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Yuklash manzili'}),
            'adress_to': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Yetkazish manzili'}),
            'weight': forms.NumberInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Og\'irligi (kg)'}),
            'required_vehicle': forms.TextInput(attrs={'class': 'w-full p-2 border dark:border-gray-600 rounded-md bg-white dark:bg-slate-800 text-gray-800 dark:text-gray-200', 'placeholder': 'Kerakli transport turi'}),
        }


