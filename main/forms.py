from django import forms
from django.contrib.auth.forms import PasswordChangeForm, UserCreationForm
from django.db import models
from .models import Truck, AdminUser, Load, Client, CompanySettings, LandingPageContent, ManualTruck, TelegramBotSettings # ManualTruck modelini import qilish

class TelegramBotSettingsForm(forms.ModelForm):
    class Meta:
        model = TelegramBotSettings
        fields = ['bot_token', 'welcome_message']
        widgets = {
            'bot_token': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200'}),
            'welcome_message': forms.Textarea(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'rows': 5}),
        }
        labels = {
            'bot_token': 'Telegram Bot Token',
            'welcome_message': 'Welcome Message',
        }

class LandingPageContentForm(forms.ModelForm):
    class Meta:
        model = LandingPageContent
        fields = '__all__'
        labels = {
            'hero_title': 'Asosiy Sarlavha',
            'hero_subtitle': 'Asosiy Sarlavha Ostidagi Matn',
            'hero_image': 'Asosiy Sahifa Rasmi',
            'shippers_title': 'Yuk Beruvchilar Uchun Sarlavha',
            'shippers_description': 'Yuk Beruvchilar Uchun Matn',
            'shippers_feature1': 'Yuk Beruvchilar Uchun 1-Xususiyat',
            'shippers_feature2': 'Yuk Beruvchilar Uchun 2-Xususiyat',
            'shippers_feature3': 'Yuk Beruvchilar Uchun 3-Xususiyat',
            'shippers_image': 'Yuk Beruvchilar Uchun Rasm',
            'shipper_button_type': "'Yuk Beruvchilar Uchun' tugma turi",
            'shipper_button_telegram_url': "'Telegram bot' uchun manzil (URL)",
            'shipper_button_phone_number': "'Telefon' uchun raqam",
            'drivers_title': 'Haydovchilar Uchun Sarlavha',
            'drivers_description': 'Haydovchilar Uchun Matn',
            'drivers_feature1': 'Haydovchilar Uchun 1-Xususiyat',
            'drivers_feature2': 'Haydovchilar Uchun 2-Xususiyat',
            'drivers_feature3': 'Haydovchilar Uchun 3-Xususiyat',
            'drivers_image': 'Haydovchilar Uchun Rasm',
            'driver_button_apk_url': "Haydovchilar uchun .apk yuklab olish manzili",
            'about_title': 'Biz Haqimizda Sarlavhasi',
            'about_description': 'Biz Haqimizda Matni',
            'contact_phone': 'Telefon Raqam',
            'contact_telegram': 'Telegram Manzil',
            'contact_instagram': 'Instagram Manzil',
        }
        widgets = {
            'hero_title': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'hero_subtitle': forms.Textarea(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'rows': 3}),
            'hero_image': forms.FileInput(attrs={'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100'}),
            'shippers_title': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'shippers_description': forms.Textarea(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'rows': 4}),
            'shippers_feature1': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'shippers_feature2': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'shippers_feature3': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'shippers_image': forms.FileInput(attrs={'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100'}),
            'shipper_button_type': forms.Select(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'shipper_button_telegram_url': forms.URLInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'placeholder': 'https://t.me/your_bot'}),
            'shipper_button_phone_number': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'placeholder': '+998901234567'}),
            'drivers_title': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'drivers_description': forms.Textarea(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'rows': 4}),
            'drivers_feature1': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'drivers_feature2': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'drivers_feature3': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'drivers_image': forms.FileInput(attrs={'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100'}),
            'driver_button_apk_url': forms.URLInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'placeholder': 'https://example.com/app.apk'}),
            'about_title': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'about_description': forms.Textarea(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'rows': 5}),
            'contact_phone': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'contact_telegram': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'placeholder': 'Telegram profil yoki bot havolasi'}),
            'contact_instagram': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200', 'placeholder': 'Instagram profil havolasi'}),
        }

class CompanySettingsForm(forms.ModelForm):
    class Meta:
        model = CompanySettings
        fields = ['profit_percentage']
        widgets = {
            'profit_percentage': forms.NumberInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200'}),
        }



class TruckForm(forms.ModelForm):
    class Meta:
        model = Truck
        fields = ['driver_profile', 'license_plate', 'vehicle_type', 'capacity', 'conditions', 'is_active']
        widgets = {
            'driver_profile': forms.Select(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm'}),
            'license_plate': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Davlat raqami"}),
            'vehicle_type': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Transport turi"}),
            'capacity': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Yuk ko'tarish hajmi"}),
            'conditions': forms.Textarea(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'rows': 3, 'placeholder': 'Holati/Shartlari'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded dark:bg-slate-800 dark:border-slate-700'}),
        }

class ManualTruckForm(forms.ModelForm):
    class Meta:
        model = ManualTruck
        fields = ['full_name', 'phone_number', 'license_plate', 'address', 'truck_type', 'capacity', 'conditions', 'status']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Haydovchi ismi"}),
            'phone_number': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Telefon raqami"}),
            'license_plate': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Davlat raqami"}),
            'address': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Manzili"}),
            'truck_type': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Yuk mashina turi"}),
            'capacity': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Sig'imi"}),
            'conditions': forms.Textarea(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'rows': 3, 'placeholder': 'Holati/Shartlari'}),
            'status': forms.Select(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200'}),
        }

class AdminUserUpdateForm(forms.ModelForm):
    class Meta:
        model = AdminUser
        fields = ['full_name', 'email', 'profile_picture']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200'}),
            'email': forms.EmailInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200'}),
            'profile_picture': forms.FileInput(attrs={'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 dark:file:bg-slate-700 dark:file:text-blue-300 dark:hover:file:bg-slate-600'}),
        }

class AdminUserEditForm(forms.ModelForm):
    role = forms.ChoiceField(choices=[(role, role.replace('_', ' ').title()) for role in dict(AdminUser.ROLE_CHOICES).keys() if role != 'SUPERUSER'], widget=forms.Select(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200'}))
    class Meta:
        model = AdminUser
        fields = ['full_name', 'email', 'phone_number', 'role', 'is_active']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'email': forms.EmailInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'phone_number': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm dark:text-gray-200'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded dark:bg-slate-800 dark:border-slate-700'}),
        }

class AdminPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': 'Eski parol'})
        self.fields['new_password1'].widget.attrs.update({'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': 'Yangi parol'})
        self.fields['new_password2'].widget.attrs.update({'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': 'Yangi parolni tasdiqlash'})

class AdminUserCreationForm(forms.ModelForm):
    phone_number = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:focus:border-blue-500 sm:text-sm dark:text-gray-200'}))
    role = forms.ChoiceField(choices=[(role, role.replace('_', ' ').title()) for role in dict(AdminUser.ROLE_CHOICES).keys() if role != 'SUPERUSER'], widget=forms.Select(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': 'Parol'}))
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': 'Parolni tasdiqlash'}))

    class Meta:
        model = AdminUser
        fields = ['username', 'email', 'full_name', 'phone_number', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Foydalanuvchi nomi"}),
            'email': forms.EmailInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Elektron pochta"}),
            'full_name': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "To'liq ism"}),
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

            'username': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Foydalanuvchi nomi"}),

            'email': forms.EmailInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Elektron pochta"}),

            'full_name': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "To'liq ism"}),

            'is_superuser': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded dark:bg-slate-800 dark:border-slate-700'}),

            'is_staff': forms.CheckboxInput(attrs={'class': 'w-4 h-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded dark:bg-slate-800 dark:border-slate-700'}),

        }



    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['is_superuser'].initial = True

        self.fields['is_staff'].initial = True



class LoadForm(forms.ModelForm):
    client_name = forms.CharField(max_length=255, widget=forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Mijozning to'liq ismi"}))
    client_number = forms.CharField(max_length=255, widget=forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Mijozning telefon raqami"}))

    class Meta:
        model = Load
        fields = ['name', 'price', 'adress_from', 'adress_to', 'weight_description', 'total_weight', 'weight_unit', 'required_vehicle']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Yuk nomi"}),
            'price': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Narx"}),
            'adress_from': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Yuklash manzili"}),
            'adress_to': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Yetkazish manzili"}),
            'weight_description': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Og'irligi (tavsif)"}),
            'total_weight': forms.NumberInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': 'Raqamda Og`irligi'}),
            'weight_unit': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "O'lchov birligi (masalan, tonna)"}),
            'required_vehicle': forms.TextInput(attrs={'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200', 'placeholder': "Kerakli transport turi"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        # This logic should only run for new loads, not when editing existing ones.
        if not self.instance.pk:
            client_name = cleaned_data.get('client_name')
            client_number = cleaned_data.get('client_number')
            name = cleaned_data.get('name')
            adress_from = cleaned_data.get('adress_from')
            adress_to = cleaned_data.get('adress_to')

            # Check if a client with the same name (case-insensitive) or number exists
            client_exists_query = Client.objects.filter(
                models.Q(name__iexact=client_name) | models.Q(number=client_number)
            )
            
            if client_exists_query.exists():
                # If client exists, check for active loads with the same details
                duplicate_loads = Load.objects.filter(
                    client__in=client_exists_query,
                    name__iexact=name,
                    adress_from__iexact=adress_from,
                    adress_to__iexact=adress_to,
                    is_active=True
                )
                if duplicate_loads.exists():
                    raise forms.ValidationError("Ushbu ma'lumotlarga ega faol yuk allaqachon mavjud. Iltimos, uni biriktiring yoki o'chirib, qayta yarating.")

        return cleaned_data


    def save(self, commit=True):
        client_number = self.cleaned_data.get('client_number')
        client_name = self.cleaned_data.get('client_name')
        client, created = Client.objects.get_or_create(
            number=client_number,
            defaults={'name': client_name}
        )
        self.instance.client = client
        return super().save(commit)


class PublicLoadForm(forms.ModelForm):
    client_name = forms.CharField(max_length=255, label="Ismingiz", widget=forms.TextInput(attrs={'placeholder': "To'liq ismingizni kiriting"}))
    client_number = forms.CharField(max_length=20, label="Telefon raqamingiz", widget=forms.TextInput(attrs={'placeholder': "Masalan, +998901234567"}))

    class Meta:
        model = Load
        fields = ['name', 'price', 'adress_from', 'adress_to', 'weight_description', 'total_weight', 'weight_unit', 'required_vehicle']
        labels = {
            'name': 'Yuk nomi',
            'price': 'Narx',
            'adress_from': 'Yuklash manzili',
            'adress_to': 'Yetkazish manzili',
            'weight_description': "Og'irligi (tavsif)",
            'total_weight': "Og'irligi (raqamda)",
            'weight_unit': "O'lchov birligi",
            'required_vehicle': "Kerakli transport turi",
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': "Masalan, Meva va sabzavotlar"}),
            'price': forms.NumberInput(attrs={'placeholder': "Kelishiladi"}),
            'adress_from': forms.TextInput(attrs={'placeholder': "Masalan, Toshkent, Chorsu bozori"}),
            'adress_to': forms.TextInput(attrs={'placeholder': "Masalan, Samarqand, Registon maydoni"}),
            'weight_description': forms.TextInput(attrs={'placeholder': "Masalan, 10 tonna, 30 kub"}),
            'total_weight': forms.NumberInput(attrs={'placeholder': "Masalan, 10"}),
            'weight_unit': forms.TextInput(attrs={'placeholder': "Masalan, tonna"}),
            'required_vehicle': forms.TextInput(attrs={'placeholder': "Masalan, Isuzu"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Tailwind CSS classes to all fields
        for field_name, field in self.fields.items():
            field.widget.attrs.update({
                'class': 'mt-1 block w-full px-3 py-2 bg-white dark:bg-slate-800 border border-gray-300 dark:border-slate-700 rounded-md shadow-sm placeholder-gray-400 dark:placeholder-gray-500 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm dark:text-gray-200'
            })
    
    def clean(self):
        cleaned_data = super().clean()
        client_name = cleaned_data.get('client_name')
        client_number = cleaned_data.get('client_number')
        name = cleaned_data.get('name')
        adress_from = cleaned_data.get('adress_from')
        adress_to = cleaned_data.get('adress_to')

        client_exists_query = Client.objects.filter(
            models.Q(name__iexact=client_name) | models.Q(number=client_number)
        )
        
        if client_exists_query.exists():
            duplicate_loads = Load.objects.filter(
                client__in=client_exists_query,
                name__iexact=name,
                adress_from__iexact=adress_from,
                adress_to__iexact=adress_to,
                is_active=True
            )
            if duplicate_loads.exists():
                raise forms.ValidationError("Ushbu ma'lumotlarga ega faol yuk allaqachon mavjud.")

        return cleaned_data
            
    def save(self, commit=True):
        client_number = self.cleaned_data.get('client_number')
        client_name = self.cleaned_data.get('client_name')
        
        # Get or create the client
        client, created = Client.objects.get_or_create(
            number=client_number,
            defaults={'name': client_name}
        )
        
        # Assign the client to the load instance
        load = super().save(commit=False)
        load.client = client
        
        if commit:
            load.save()
        return load
