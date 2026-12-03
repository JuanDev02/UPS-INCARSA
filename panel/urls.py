from django.urls import path
from . import views

app_name = 'panel'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/logout/', views.api_logout, name='api_logout'),
    
    path('api/me/', views.api_me, name='api_me'),
    path('api/usuarios/', views.api_usuarios, name='api_usuarios'),
    path('api/flota/', views.api_flota, name='api_flota'),
    path('api/dispositivos/', views.api_Dispositivos, name='api_dispositivos'),
    path('api/dispositivos/<int:device_id>/', views.api_Dispositivos, name='api_dispositivo_detail'),

    path('api/dispositivos/<int:device_id>/telemetria/', views.api_TelemetryDevice, name='api_TelemetryDevice'),
    path('api/telemetria/live/', views.api_TelemetryDevice, name='api_telemetria_live'),

    path('api/historico/', views.api_Historico, name='api_Historico'),
    path('api/dispositivos/<int:device_id>/historico/', views.api_Historico, name='api_device_historico'),

    path('api/eventos/', views.api_Eventos, name='api_Eventos'),
    path('api/dispositivos/<int:device_id>/eventos/', views.api_Eventos, name='api_device_eventos'),

    path('api/alertas/config/', views.api_AlertConfig, name='api_alert_config'),
    path('api/dispositivos/<int:device_id>/alertas/', views.api_AlertConfig, name='api_device_alert_config'),

    path('api/radioenlaces/', views.api_Radioenlaces, name='api_radioenlaces'),
    path('api/radioenlaces/verificar/', views.api_RadioenlacesVerificar, name='api_radioenlaces_verificar'),
    path('api/radioenlaces/password-masivo/', views.api_RadioenlacesBulkPassword, name='api_radioenlaces_bulk_password'),
    path('api/radioenlaces/eventos/', views.api_RadioEventos, name='api_radioenlaces_eventos'),
    path('api/radioenlaces/<int:radio_id>/', views.api_Radioenlaces, name='api_radioenlace_detail'),
    path('api/radioenlaces/<int:radio_id>/verificar/', views.api_RadioenlacesVerificar, name='api_radioenlace_verificar_uno'),
    path('api/radioenlaces/<int:radio_id>/observaciones/', views.api_RadioenlaceObservaciones, name='api_radioenlace_observaciones'),
    path('api/radioenlaces/<int:radio_id>/eventos/', views.api_RadioEventos, name='api_radioenlace_eventos'),
    path('api/radioenlaces/<int:radio_id>/airos/', views.api_RadioAirosStatus, name='api_radioenlace_airos'),
]
