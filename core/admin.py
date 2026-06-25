from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Constituency, SubCounty, Parish, Village, Notice, Project, Petition


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'get_full_name', 'role', 'constituency', 'is_active']
    list_filter = ['role', 'constituency', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Role & Scope', {'fields': ('role', 'phone', 'bio', 'photo', 'constituency', 'subcounty', 'parish', 'village')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role & Scope', {'fields': ('role', 'phone', 'constituency', 'subcounty', 'parish', 'village')}),
    )


class SubCountyInline(admin.TabularInline):
    model = SubCounty
    extra = 1


@admin.register(Constituency)
class ConstituencyAdmin(admin.ModelAdmin):
    inlines = [SubCountyInline]


class ParishInline(admin.TabularInline):
    model = Parish
    extra = 1


@admin.register(SubCounty)
class SubCountyAdmin(admin.ModelAdmin):
    list_display = ['name', 'constituency']
    list_filter = ['constituency']
    inlines = [ParishInline]


class VillageInline(admin.TabularInline):
    model = Village
    extra = 1


@admin.register(Parish)
class ParishAdmin(admin.ModelAdmin):
    list_display = ['name', 'subcounty']
    list_filter = ['subcounty__constituency']
    inlines = [VillageInline]


@admin.register(Village)
class VillageAdmin(admin.ModelAdmin):
    list_display = ['name', 'parish']
    list_filter = ['parish__subcounty__constituency']


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'constituency', 'created_at']
    list_filter = ['constituency']


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'status', 'constituency', 'budget']
    list_filter = ['status', 'constituency']


@admin.register(Petition)
class PetitionAdmin(admin.ModelAdmin):
    list_display = ['title', 'submitter', 'status', 'created_at']
    list_filter = ['status', 'constituency']
