from django.db.models import FloatField
from django.db import models
from django.utils import timezone
# Create yo
# ur models here.

class UPSDevice(models.Model):

    """
    Catálogo de UPS registradas.
    Permite tener múltiples equipos con sus respectivas IPs y puertos dinámicos.
    """

    STATUS_CHOICES = (
        ('online', 'En línea'),
        ('battery', 'Modo batería'),
        ('offline', 'Desconectado'),
    )

    name = models.CharField(
        max_length = 100,
        verbose_name = "Nombre del equipo",
        help_text = "Ej: UPS 1"
        )
    
    location = models.CharField(
        max_length = 150,
        verbose_name= "Ubicación",
        help_text = "Ej: Zona reservorios - mina raquira"        
    )

    host = models.CharField(
        max_length = 15,
        verbose_name = "IP del equipo",
        help_text = "Ej: 000.000.0.0"
    )

    port = models.CharField(
        max_length = 5,
        default = "7660",
        verbose_name = "Puerto TCP",
    )

    is_active = models.BooleanField(
        default = True,
        verbose_name = "Activo",
        help_text = "Marcar actividad"
    )

    status = models.CharField(
        max_length = 25,
        verbose_name = "Estado actual",
        default = 'offline',
        choices=STATUS_CHOICES,
    )

    status_changed_at = models.DateTimeField(
        default = timezone.now,
        null = True,
        blank = True,
        verbose_name = "Inicio del estado actual",
        help_text = "Fecha y hora en que la UPS cambió a su estado actual"
    )

    battery_nominal = models.FloatField(
        default = 12.0,
        verbose_name = "Voltaje nominal (V)",
        help_text = "Voltaje nominal de baterias"
    )

    last_seen = models.DateTimeField(
        null = True,
        blank = True,
        verbose_name = "Última lectura",
        help_text = "Fecha y hora de la última lectura"
    )

    battery_voltage = models.FloatField(
        default = 12.0,
        verbose_name = "Voltaje actual (V)",
        help_text = "Voltaje actual del banco de baterias"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name = "Fecha de creación",
        help_text = "Fecha de creación del registro"
    )

    class Meta:
        verbose_name = "Dispositivo UPS"
        verbose_name_plural = "Dispositivos UPS"

    def __str__(self):
        return f"{self.name} - {self.location}"

class TelemetryLog(models.Model):

    """
    Histórico de mediciones eléctricas para gráficas y análisis.
    """

    MODE_CHOICES = [
        ('grid', 'Red eléctrica'),
        ('battery', 'Batería'),
    ]

    device = models.ForeignKey(UPSDevice, on_delete=models.CASCADE)

    timestamp = models.DateTimeField(
        default = timezone.now, 
        db_index = True,
        verbose_name = " DD/MM/YYYY HH:MM",
    )

    vin = models.FloatField(
        verbose_name = "Voltaje entrada (V)",
        help_text = "Voltaje de entrada del UPS",
    )
    
    vin_fault = models.FloatField(
        default = 0.0,
        verbose_name = "Indicador de falla de entrada",
        help_text = "1 = Falla, 0 = Sin falla" 
    )

    vout = models.FloatField(
        verbose_name = "Voltaje de salida (V)",
    )

    load_pct = models.FloatField(
        verbose_name = "Carga (%)"
    )

    frequency = models.FloatField(
        verbose_name = "Frecuencia (Hz)"
    )

    battery_voltage = models.FloatField(
        verbose_name = "Voltaje batería (V)"
    )

    temperature = models.FloatField(
        default = 0.0,
        verbose_name = "Temperatura (°C)"
    )

    status_q1 = models.CharField(
        max_length = 8,
        default = "00000000",
        verbose_name = "Estado Q1"
    )

    mode = models.CharField(
        max_length = 25,
        choices = MODE_CHOICES,
        default = 'grid',
        verbose_name = "Modo de operación",
    )

    class Meta: 
        verbose_name = "Lectura de telemetría"
        verbose_name_plural = "Historial de telemetría"
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"[{self.timestamp.strftime('%Y-%m-%d %H:%M')}] {self.device.name} - In: {self.vin}V | Out: {self.vout}V | Load {self.load_pct}% | Mode: {self.mode}"

class PowerEvent(models.Model):

    """
    Auditoría de eventos críticos (cortes de luz, restauraciones, desconexiones).
    """


    EVENT_TYPE_CHOICES = [
        ('battery_mode', 'Corte de luz (Modo batería)'),
        ('grid_restored', 'Red eléctrica restaurada'),
        ('esp_disconnect', 'Pérdida de conexión'),
        ('esp_reconnect', 'Reconexión de equipo'),
        ('battery_low', 'Batería baja'),
        ('overload', 'Sobrecarga')
    ]

    SEVERITY_CHOICES = [
        ('info', 'Informativo'),
        ('warning', 'Advertencia'),
        ('critical', 'Crítico'),
        ('emergency', 'Emergencia')
    ]

    device = models.ForeignKey(
        UPSDevice, 
        on_delete=models.CASCADE, 
        related_name='events', 
        verbose_name="UPS"
    )

    event_type = models.CharField(
        max_length=50, 
        choices=EVENT_TYPE_CHOICES, 
        verbose_name="Tipo de evento"
    )
    
    severity = models.CharField(
        max_length=20, 
        choices=SEVERITY_CHOICES, 
        default='info', 
        verbose_name="Severidad"
    )
    
    started_at = models.DateTimeField(
        default=timezone.now, 
        verbose_name="Inicio"
    )

    ended_at = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="Fin / Restauración"
    )

    duration_seconds = models.PositiveIntegerField(
        null=True, 
        blank=True, 
        verbose_name="Duración (segundos)"
    )
    
    detail = models.TextField(
        verbose_name="Detalle del evento"
    )
    
    notified = models.BooleanField(
        default=False, 
        verbose_name="Notificación enviada"
    )

    class Meta: 
        verbose_name = "Evento eléctrico"
        verbose_name_plural = "Eventos de energía"
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.device.name} - {self.get_event_type_display()} ({self.started_at.strftime('%d/%m %H:%M')})"

    def save(self, *args, **kwargs):
        if self.started_at and self.ended_at:
            self.duration_seconds = int((self.ended_at - self.started_at).total_seconds())
        super().save(*args, **kwargs)

class AlertConfig(models.Model):
    """
    Configuración de alertas y credenciales (ej. Telegram).
    """
    device = models.OneToOneField(UPSDevice, on_delete=models.CASCADE, null=True, blank=True, related_name='alert_config', verbose_name="UPS (Vacío = Configuración Global)")
    
    telegram_bot_token = models.CharField(
        max_length=150, 
        blank=True, 
        verbose_name="Telegram Bot Token"
    )

    telegram_chat_id = models.CharField(
        max_length=100, 
        blank=True, 
        verbose_name="Telegram Chat ID"
    )
    
    notify_on_battery = models.BooleanField(
        default=True, 
        verbose_name="Alertar en corte de luz"
    )

    notify_on_restore = models.BooleanField(
        default=True, 
        verbose_name="Alertar en restauración de red"
    )

    notify_on_offline = models.BooleanField(
        default=True, 
        verbose_name="Alerta de desconexión de ESP32"
        )
    
    voltage_min_alert = models.FloatField(
        default=100.0, 
        verbose_name="Voltaje Mínimo Alerta (V)"
    )

    voltage_max_alert = models.FloatField(
        default=135.0, 
        verbose_name="Voltaje Máximo Alerta (V)"
    )

    load_max_alert = models.FloatField(
        default=85.0, 
        verbose_name="Carga Máxima Alerta (%)"
    )

    class Meta:
        verbose_name = "Configuración de Alertas"
        verbose_name_plural = "Configuraciones de Alertas"

    def __str__(self):
        return f"Alertas {'Globales' if not self.device else f'para {self.device.name}'}"


class Radioenlaces(models.Model):

    STATE=[
        ('Online', 'En línea'),
        ('Offline', 'Desconectado'),
    ]

    PROTOCOL = [
        ('http', 'HTTP'),
        ('https', 'HTTPS'),
    ]

    zone = models.CharField(
        max_length = 100,
        default= "Milpa 1",
        verbose_name= "Zona planta"
    )

    plants = models.CharField(
        max_length = 100,
        default = "Sin planta",
        verbose_name = "Plantas"
    )
    area = models.CharField(
        max_length = 100,
        default= "Sin area",
        verbose_name= "Área del radioenlace"
    )

    publicIP = models.GenericIPAddressField(
        null = True,
        blank = True,
        verbose_name= "IP del radioenlace"
    )

    port = models.IntegerField(
        default = 0,
        verbose_name = "Puerto"
    )

    state = models.CharField(
        max_length = 20,
        choices = STATE,
        default= "Offline",
        verbose_name = "Estado"
    )

    state_changed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Último cambio de estado"
    )

    protocol = models.CharField(
        max_length = 10,
        choices = PROTOCOL,
        default = 'http',
        verbose_name = "Protocolo"
    )

    username = models.CharField(
        max_length = 100,
        default = "ubnt",
        verbose_name = "Usuario"
    )

    password = models.CharField(
        max_length = 255,
        blank = True,
        verbose_name = "Contraseña"
    )
    class Meta:
        verbose_name = "Radioenlaces"
        verbose_name_plural = "Configuraciones de radioenlaces"

    def save(self, *args, **kwargs):
        from panel.radio_utils import encrypt_password
        if self.password:
            self.password = encrypt_password(self.password)
        super().save(*args, **kwargs)

    def get_plain_password(self):
        """Retorna la contraseña descifrada para autenticarse con la antena."""
        from panel.radio_utils import decrypt_password
        return decrypt_password(self.password)

    def __str__(self):
        return f"{self.zone} - {self.area}"

        
class observations(models.Model):

    radioenlace = models.ForeignKey(
        Radioenlaces, 
        on_delete = models.CASCADE,
        related_name= 'observaciones',
        verbose_name = "radioenlace"
    )
    observation = models.CharField(
        max_length = 200,
        default="Sin observación",
        verbose_name = "Observación de radioenlace"
    )


    created_at = models.DateTimeField(
        auto_now_add= True,
        verbose_name = "Fecha de creación"
    )

    class Meta:
        verbose_name = "Observación"
        verbose_name_plural = "Observaciones"

    def __str__(self):
        return f"{self.radioenlace} - {self.created_at:%Y-%m-%d %H:%M}"


class RadioEvent(models.Model):
    """Historial de caídas y reconexiones de los radioenlaces."""
    EVENT_TYPES = [
        ('offline', 'Desconectado'),
        ('online', 'En línea'),
    ]

    radioenlace = models.ForeignKey(
        Radioenlaces,
        on_delete=models.CASCADE,
        related_name='events',
        verbose_name="Radioenlace"
    )
    event_type = models.CharField(
        max_length=20,
        choices=EVENT_TYPES,
        default='offline',
        verbose_name="Tipo de evento"
    )
    started_at = models.DateTimeField(
        default=timezone.now,
        verbose_name="Inicio"
    )
    ended_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fin"
    )
    duration_seconds = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Duración (segundos)"
    )
    detail = models.TextField(
        blank=True,
        verbose_name="Detalle"
    )

    class Meta:
        ordering = ['-started_at']
        verbose_name = "Evento de Radioenlace"
        verbose_name_plural = "Eventos de Radioenlaces"

    def __str__(self):
        return f"{self.radioenlace} - {self.get_event_type_display()} ({self.started_at:%Y-%m-%d %H:%M})"
