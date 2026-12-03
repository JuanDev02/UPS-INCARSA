from django import forms
from django.contrib import admin
from .models import UPSDevice, TelemetryLog, PowerEvent, AlertConfig, Radioenlaces, observations, RadioEvent

@admin.register(UPSDevice)
class UPSDeviceAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'host', 'port', 'is_active', 'status']
    list_filter = ['is_active', 'status']
    search_fields = ['name', 'location', 'host']

@admin.register(TelemetryLog)
class TelemetryLogAdmin(admin.ModelAdmin):
    list_display = ['device', 'timestamp', 'vin', 'vout', 'load_pct', 'mode']
    list_filter = ['device', 'mode']
    search_fields = ['device__name']
    date_hierarchy = 'timestamp'

@admin.register(PowerEvent)
class PowerEventAdmin(admin.ModelAdmin):
    list_display = ['device', 'event_type', 'started_at', 'ended_at', 'duration_seconds', 'severity']
    list_filter = ['device', 'event_type', 'severity']
    search_fields = ['device__name']
    date_hierarchy = 'started_at'

@admin.register(AlertConfig)
class AlertConfigAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'notify_on_battery', 'notify_on_restore', 'notify_on_offline')

class ObservationsInline(admin.TabularInline):

    model = observations
    extra = 1

class RadioenlacesForm(forms.ModelForm):

    class Meta:
        model = Radioenlaces
        fields = '__all__'
        widgets = {
            'password': forms.PasswordInput(render_value=True), #render_value mantiene el valor de la contraseña sin tener que reescribirla con cada edicion 
        }

@admin.register(Radioenlaces)
class RadioenlacesAdmin(admin.ModelAdmin):
    list_display = ('zone', 'plants', 'area', 'publicIP', 'port', 'state', 'username', 'protocol')
    list_filter = ['state', 'zone', 'area', 'protocol']
    search_fields = ['zone', 'area', 'publicIP']
    inlines = [ObservationsInline]

@admin.register(observations)
class ObservationsAdmin(admin.ModelAdmin):
    list_display = ['radioenlace', 'observation', 'created_at']
    list_filter = ['radioenlace']
    search_fields = ['observation']


@admin.register(RadioEvent)
class RadioEventAdmin(admin.ModelAdmin):
    list_display = ['radioenlace', 'event_type', 'started_at', 'ended_at', 'duration_seconds']
    list_filter = ['event_type', 'radioenlace']
    search_fields = ['radioenlace__zone', 'radioenlace__area']
    date_hierarchy = 'started_at'
# Register your models here.
