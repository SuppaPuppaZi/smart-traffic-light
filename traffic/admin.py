from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Direction, VehicleType, Intersection, PassageDetail, TrafficHistory, UserProfile


class DirectionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
admin.site.register(Direction, DirectionAdmin)


class VehicleTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'average_length')
admin.site.register(VehicleType, VehicleTypeAdmin)


class IntersectionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'address', 'traffic_light')
admin.site.register(Intersection, IntersectionAdmin)


class PassageDetailAdmin(admin.ModelAdmin):
    list_display = ('id', 'history', 'vehicle_type', 'count')
admin.site.register(PassageDetail, PassageDetailAdmin)


class TrafficHistoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'datetime_on', 'datetime_off', 'cars_passed', 'cars_waiting', 'direction')
admin.site.register(TrafficHistory, TrafficHistoryAdmin)


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Роль пользователя'
    max_num = 1
    min_num = 1


class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_role')
    
    def get_role(self, obj):
        try:
            return obj.userprofile.get_role_display()
        except UserProfile.DoesNotExist:
            UserProfile.objects.create(user=obj, role='admin' if obj.is_superuser else 'analyst')
            return obj.userprofile.get_role_display()
    get_role.short_description = 'Роль'


admin.site.unregister(User)
admin.site.register(User, UserAdmin)
