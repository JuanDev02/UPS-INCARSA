(function(){
  "use strict";

  /* ==========================================================================
     CENTINELA · MÓDULO DE RADIOENLACES Y OBSERVACIONES (radioenlaces.js)
     ==========================================================================
     Se integra en el componente Alpine `centinelaApp` desde scripts.js
     preservando getters computados y métodos reactivos.
     ========================================================================== */

  window.createRadioenlacesModule = function({ getCsrfToken, toast }) {
    return {
      radioenlaces: [],
      _prevRadioStates: null,
      radioSearch: '',
      radioFilter: 'all',
      radioZoneFilter: 'all',
      radioPlantFilter: 'all',
      radioChecking: false,
      modalRadioOpen: false,
      radioSaving: false,
      radioForm: {
        id: null,
        zone: 'Milpa 1',
        plants: 'Sin planta',
        area: '',
        protocol: 'http',
        publicIP: '',
        port: '',
        username: 'ubnt',
        password: ''
      },

      modalObsOpen: false,
      obsTarget: null,
      obsList: [],
      newObservationText: '',
      obsSaving: false,

      modalBulkPassOpen: false,
      bulkPassSaving: false,
      bulkPassForm: {
        password: '',
        password_confirm: ''
      },

      modalRadioEventsOpen: false,
      radioEventsLoading: false,
      radioEventsFilter: 'all',
      radioEventsList: [],

      modalAirosOpen: false,
      airosTarget: null,
      airosLoading: false,
      airosError: '',
      airosData: null,
      _airosTimer: null,

      get radioKpis() {
        const total = this.radioenlaces.length;
        const online = this.radioenlaces.filter(r => r.state === 'Online').length;
        const offline = total - online;
        return { total, online, offline };
      },

      get radioZones() {
        const set = new Set();
        for(const r of this.radioenlaces) {
          if(r.zone) set.add(r.zone);
        }
        return Array.from(set).sort((a, b) => a.localeCompare(b));
      },

      get radioPlants() {
        const set = new Set();
        for(const r of this.radioenlaces) {
          if(this.radioZoneFilter !== 'all' && r.zone !== this.radioZoneFilter) continue;
          if(r.plants) set.add(r.plants);
        }
        return Array.from(set).sort((a, b) => a.localeCompare(b));
      },

      get filteredRadioenlaces() {
        const q = (this.radioSearch || '').trim().toLowerCase();
        return this.radioenlaces.filter(r => {
          if(this.radioFilter !== 'all' && r.state !== this.radioFilter) return false;
          if(this.radioZoneFilter !== 'all' && r.zone !== this.radioZoneFilter) return false;
          if(this.radioPlantFilter !== 'all' && r.plants !== this.radioPlantFilter) return false;
          if(!q) return true;
          return (
            (r.zone || '').toLowerCase().includes(q) ||
            (r.plants || '').toLowerCase().includes(q) ||
            (r.area || '').toLowerCase().includes(q) ||
            (r.publicIP || '').toLowerCase().includes(q)
          );
        });
      },

      async fetchRadioenlaces(notifyChanges = false) {
        try {
          const res = await fetch('/api/radioenlaces/');
          const data = await res.json();
          if(data.ok && Array.isArray(data.radioenlaces)) {
            if(notifyChanges && this._prevRadioStates) {
              for(const r of data.radioenlaces) {
                const prev = this._prevRadioStates[r.id];
                if(prev && prev !== r.state) {
                  if(r.state === 'Offline') {
                    toast(`Radioenlace desconectado: ${r.zone} - ${r.area}`, true);
                  } else if(r.state === 'Online') {
                    toast(`Radioenlace en línea: ${r.zone} - ${r.area}`);
                  }
                }
              }
            }
            const nextMap = {};
            for(const r of data.radioenlaces) {
              nextMap[r.id] = r.state;
            }
            this._prevRadioStates = nextMap;
            this.radioenlaces = data.radioenlaces;
          }
        } catch(e) {
          console.error('Error cargando radioenlaces:', e);
        }
      },

      async verifyRadioenlaces(silent = false) {
        if(this.radioChecking) return;
        this.radioChecking = true;
        try {
          const res = await fetch('/api/radioenlaces/verificar/', {
            method: 'POST',
            headers: { 'X-CSRFToken': getCsrfToken() }
          });
          const data = await res.json();
          if(data.ok && Array.isArray(data.radioenlaces)) {
            this.radioenlaces = data.radioenlaces;
            if(!silent) {
              toast(`Estado verificado (${data.checked} antenas)`);
            }
          } else if(!silent) {
            toast(data.error || 'Error verificando radioenlaces', true);
          }
        } catch(e) {
          if(!silent) toast('Error de red al verificar radioenlaces', true);
        } finally {
          this.radioChecking = false;
        }
      },

      openRadioModal(radio = null) {
        if(radio) {
          this.radioForm = {
            id: radio.id,
            zone: radio.zone || '',
            plants: radio.plants || '',
            area: radio.area || '',
            protocol: radio.protocol || 'http',
            publicIP: radio.publicIP || '',
            port: radio.port || '',
            username: radio.username || 'ubnt',
            password: ''
          };
        } else {
          this.radioForm = {
            id: null,
            zone: 'Milpa 1',
            plants: 'Sin planta',
            area: '',
            protocol: 'http',
            publicIP: '',
            port: '',
            username: 'ubnt',
            password: ''
          };
        }
        this.modalRadioOpen = true;
      },

      closeRadioModal() {
        this.modalRadioOpen = false;
      },

      async saveRadioenlace() {
        if(this.radioSaving) return;
        this.radioSaving = true;
        try {
          const isEdit = Boolean(this.radioForm.id);
          const url = isEdit ? `/api/radioenlaces/${this.radioForm.id}/` : '/api/radioenlaces/';
          const res = await fetch(url, {
            method: isEdit ? 'PATCH' : 'POST',
            headers: {
              'Content-Type': 'application/json',
              'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({
              zone: this.radioForm.zone,
              plants: this.radioForm.plants,
              area: this.radioForm.area,
              protocol: this.radioForm.protocol,
              publicIP: this.radioForm.publicIP,
              port: parseInt(this.radioForm.port, 10) || 0,
              username: this.radioForm.username,
              password: this.radioForm.password
            })
          });
          const data = await res.json();
          if(data.ok) {
            this.closeRadioModal();
            await this.fetchRadioenlaces();
            toast(data.message || 'Radioenlace guardado');
          } else {
            toast(data.error || 'Error guardando radioenlace', true);
          }
        } catch(e) {
          toast('Error de red al guardar radioenlace', true);
        } finally {
          this.radioSaving = false;
        }
      },

      async deleteRadioenlace(r) {
        if(!r || !r.id) return;
        const ok = window.confirm(`¿Eliminar el radioenlace "${r.zone} - ${r.area}" y todas sus observaciones?`);
        if(!ok) return;
        try {
          const res = await fetch(`/api/radioenlaces/${r.id}/`, {
            method: 'DELETE',
            headers: { 'X-CSRFToken': getCsrfToken() }
          });
          const data = await res.json();
          if(data.ok) {
            await this.fetchRadioenlaces();
            toast(data.message || 'Radioenlace eliminado');
          } else {
            toast(data.error || 'Error eliminando radioenlace', true);
          }
        } catch(e) {
          toast('Error de red al eliminar radioenlace', true);
        }
      },

      async openObsModal(radio) {
        this.obsTarget = radio;
        this.obsList = [];
        this.newObservationText = '';
        this.modalObsOpen = true;
        try {
          const res = await fetch(`/api/radioenlaces/${radio.id}/observaciones/`);
          const data = await res.json();
          if(data.ok && Array.isArray(data.observaciones)) {
            this.obsList = data.observaciones;
          }
        } catch(e) {
          toast('Error cargando observaciones', true);
        }
      },

      closeObsModal() {
        this.modalObsOpen = false;
        this.obsTarget = null;
      },

      async addObservation() {
        if(!this.obsTarget || this.obsSaving) return;
        const text = (this.newObservationText || '').trim();
        if(!text) return;
        this.obsSaving = true;
        try {
          const res = await fetch(`/api/radioenlaces/${this.obsTarget.id}/observaciones/`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({ observation: text })
          });
          const data = await res.json();
          if(data.ok && data.observacion) {
            this.obsList.unshift(data.observacion);
            this.newObservationText = '';
            await this.fetchRadioenlaces();
            toast('Observación agregada');
          } else {
            toast(data.error || 'Error guardando observación', true);
          }
        } catch(e) {
          toast('Error de red al guardar observación', true);
        } finally {
          this.obsSaving = false;
        }
      },

      openBulkPasswordModal() {
        this.bulkPassForm = { password: '', password_confirm: '' };
        this.modalBulkPassOpen = true;
      },

      closeBulkPasswordModal() {
        this.modalBulkPassOpen = false;
      },

      async saveBulkPassword() {
        if(this.bulkPassSaving) return;
        const p1 = this.bulkPassForm.password || '';
        const p2 = this.bulkPassForm.password_confirm || '';
        if(!p1) {
          toast('Ingresa la nueva contraseña', true);
          return;
        }
        if(p1 !== p2) {
          toast('Las contraseñas no coinciden', true);
          return;
        }
        const ok = window.confirm(`¿Actualizar la contraseña guardada de los ${this.radioenlaces.length} radioenlaces?`);
        if(!ok) return;

        this.bulkPassSaving = true;
        try {
          const res = await fetch('/api/radioenlaces/password-masivo/', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({
              password: p1,
              password_confirm: p2
            })
          });
          const data = await res.json();
          if(data.ok) {
            this.closeBulkPasswordModal();
            await this.fetchRadioenlaces();
            toast(data.message || 'Contraseñas actualizadas');
          } else {
            toast(data.error || 'Error actualizando contraseñas', true);
          }
        } catch(e) {
          toast('Error de red al actualizar contraseñas', true);
        } finally {
          this.bulkPassSaving = false;
        }
      },

      getRadioDuration(radio) {
        if(!radio || !radio.state_changed_at) return '';
        const startMs = new Date(radio.state_changed_at).getTime();
        if(!Number.isFinite(startMs)) return '';
        const diffSec = Math.max(0, Math.floor((this.currentTime - startMs) / 1000));
        const days = Math.floor(diffSec / 86400);
        const hrs = Math.floor((diffSec % 86400) / 3600);
        const mins = Math.floor((diffSec % 3600) / 60);
        const secs = diffSec % 60;
        const pad = n => String(n).padStart(2, '0');
        return days > 0
          ? `${days}d ${pad(hrs)}:${pad(mins)}:${pad(secs)}`
          : `${pad(hrs)}:${pad(mins)}:${pad(secs)}`;
      },

      async openRadioEventsModal() {
        this.modalRadioEventsOpen = true;
        await this.fetchRadioEvents();
      },

      closeRadioEventsModal() {
        this.modalRadioEventsOpen = false;
      },

      async fetchRadioEvents() {
        this.radioEventsLoading = true;
        try {
          const res = await fetch(`/api/radioenlaces/eventos/?filter=${encodeURIComponent(this.radioEventsFilter)}`);
          const data = await res.json();
          if(data.ok && Array.isArray(data.events)) {
            this.radioEventsList = data.events;
          }
        } catch(e) {
          toast('Error cargando historial de caídas', true);
        } finally {
          this.radioEventsLoading = false;
        }
      },

      exportRadioEventsCsv() {
        if(!this.radioEventsList.length) return;
        const headers = ['Zona', 'Planta', 'Area', 'Destino', 'Inicio', 'Fin', 'Duracion'];
        const esc = v => `"${String(v ?? '').replace(/"/g, '""')}"`;
        const rows = this.radioEventsList.map(ev => [
          ev.zone, ev.plants, ev.area, ev.endpoint, ev.started_at, ev.ended_at, ev.duration_text
        ].map(esc).join(','));
        const csv = '\uFEFF' + [headers.join(','), ...rows].join('\n');
        const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `radioenlaces_caidas_${new Date().toISOString().slice(0,10)}.csv`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
        toast('CSV exportado correctamente');
      },

      signalBadgeClass(sig) {
        if(sig === null || sig === undefined) return 'offline';
        const val = Number(sig);
        if(val >= -65) return 'online';
        if(val >= -75) return 'offline';
        return 'battery';
      },

      async openAirosModal(radio) {
        if(this._airosTimer) {
          clearInterval(this._airosTimer);
          this._airosTimer = null;
        }
        this.airosTarget = radio;
        this.airosData = null;
        this.airosError = '';
        this.modalAirosOpen = true;
        await this.refreshAirosStatus(false);
        this._airosTimer = setInterval(() => {
          if(this.modalAirosOpen && this.airosTarget) {
            this.refreshAirosStatus(true);
          }
        }, 5000);
      },

      closeAirosModal() {
        this.modalAirosOpen = false;
        this.airosTarget = null;
        if(this._airosTimer) {
          clearInterval(this._airosTimer);
          this._airosTimer = null;
        }
      },

      async refreshAirosStatus(silent = false) {
        if(!this.airosTarget || this.airosLoading) return;
        if(!silent || !this.airosData) {
          this.airosLoading = true;
        }
        if(!silent) {
          this.airosError = '';
        }
        try {
          const res = await fetch(`/api/radioenlaces/${this.airosTarget.id}/airos/`);
          const data = await res.json();
          if(data.ok) {
            this.airosData = data;
            this.airosError = '';
          } else if(!silent || !this.airosData) {
            this.airosError = data.error || 'No se pudieron obtener métricas de la antena.';
          }
        } catch(e) {
          if(!silent || !this.airosData) {
            this.airosError = 'Error de red consultando las métricas de la antena.';
          }
        } finally {
          this.airosLoading = false;
        }
      }
    };
  };

  // Tooltip personalizado para elementos con atributo [data-tip]
  let tipEl = null;
  let activeTipTarget = null;

  function hideTip() {
    activeTipTarget = null;
    if (tipEl) tipEl.classList.remove('show');
  }

  function showTip(target) {
    const text = target.getAttribute('data-tip');
    if (!text) return hideTip();
    if (!tipEl) {
      tipEl = document.createElement('div');
      tipEl.className = 'centinela-tooltip';
      document.body.appendChild(tipEl);
    }
    activeTipTarget = target;
    tipEl.textContent = text;
    tipEl.classList.add('show');

    const rect = target.getBoundingClientRect();
    const tipRect = tipEl.getBoundingClientRect();
    let top = rect.top - tipRect.height - 8;
    if (top < 8) top = rect.bottom + 8;
    let left = rect.left + (rect.width / 2) - (tipRect.width / 2);
    left = Math.max(8, Math.min(left, window.innerWidth - tipRect.width - 8));

    tipEl.style.top = `${Math.round(top)}px`;
    tipEl.style.left = `${Math.round(left)}px`;
  }

  document.addEventListener('mouseover', (e) => {
    const target = e.target.closest('[data-tip]');
    if (target) showTip(target);
  });
  document.addEventListener('mouseout', (e) => {
    if (!activeTipTarget) return;
    if (!e.relatedTarget || !activeTipTarget.contains(e.relatedTarget)) {
      hideTip();
    }
  });
  document.addEventListener('scroll', hideTip, true);
  document.addEventListener('click', hideTip, true);
})();
