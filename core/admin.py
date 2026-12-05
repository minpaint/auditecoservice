from django.contrib import admin
from .models import LeadRequest, Service, ServiceFAQ, StaticPageContent, Testimonial, Vacancy


class ServiceFAQInline(admin.TabularInline):
    model = ServiceFAQ
    extra = 1


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'parent', 'featured_on_home', 'is_regional', 'order', 'is_active')
    list_filter = ('featured_on_home', 'is_regional', 'is_active', 'parent')
    search_fields = ('title', 'short_title', 'summary')
    prepopulated_fields = {'slug': ('short_title',)}
    inlines = [ServiceFAQInline]


@admin.register(StaticPageContent)
class StaticPageContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug')
    search_fields = ('title', 'slug')


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('client_name', 'category', 'cooperation_period', 'featured_on_home', 'order')
    list_filter = ('category', 'featured_on_home')
    search_fields = ('client_name', 'quote')


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ('title', 'experience', 'is_active', 'created_at')
    list_filter = ('is_active',)
    prepopulated_fields = {'slug': ('title',)}


@admin.register(LeadRequest)
class LeadRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'company', 'service', 'request_type', 'status', 'created_at')
    list_filter = ('status', 'request_type', 'created_at')
    search_fields = ('name', 'phone', 'email', 'company', 'message')
    readonly_fields = ('created_at', 'source_page')
    list_editable = ('status',)
