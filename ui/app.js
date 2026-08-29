// Frontend Logic for CS2 Pro Config Manager (Instant Install, Live Preview, Restore Button)
let currentPlayerModal = null;
let currentModalCategories = {};
let currentDiffPlayer = null;
let currentPreviewPlayerName = null;

function onReady() {
    if (typeof injectIcons === 'function') injectIcons();
    initNavigation();
    initWindowControls();
    initPointerCaptureDrag();
    initEventListeners();
    
    if (window.pywebview && window.pywebview.api) {
        initAppStartup();
    } else {
        window.addEventListener('pywebviewready', initAppStartup);
        let retryCount = 0;
        const checkTimer = setInterval(() => {
            retryCount++;
            if (window.pywebview && window.pywebview.api) {
                clearInterval(checkTimer);
                initAppStartup();
            } else if (retryCount > 20) {
                clearInterval(checkTimer);
            }
        }, 100);
    }
}

document.addEventListener('DOMContentLoaded', onReady);

// Core Startup Routine
async function initAppStartup() {
    try {
        await checkSystemStatus();
        await loadDashboardPreview();
        loadProPlayers();
        loadMyConfig();
        loadBackups();
    } catch (e) {
        console.error('App startup error:', e);
    }
}

// Toast notification helper
function showToast(message) {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.innerHTML = `<span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(8px)';
        setTimeout(() => toast.remove(), 200);
    }, 3000);
}

// Navigation between tabs
function initNavigation() {
    const navItems = document.querySelectorAll('.win-nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            navItems.forEach(n => n.classList.remove('active'));
            item.classList.add('active');

            const page = item.dataset.page;
            document.querySelectorAll('.page-view').forEach(view => {
                view.classList.remove('active');
            });
            const target = document.getElementById(`view-${page}`);
            if (target) target.classList.add('active');

            if (page === 'dashboard') loadDashboardPreview();
            if (page === 'my-config') loadMyConfig();
            if (page === 'backups') loadBackups();
            if (page === 'settings') checkSystemStatus();
        });
    });
}

// Win11 Window Controls
function initWindowControls() {
    document.getElementById('btn-minimize').addEventListener('click', () => {
        if (window.pywebview) window.pywebview.api.minimize();
    });
    
    const btnMax = document.getElementById('btn-maximize');
    btnMax.addEventListener('click', async () => {
        if (window.pywebview) {
            const isZoomed = await window.pywebview.api.toggle_maximize();
            if (isZoomed) {
                btnMax.setAttribute('data-fluent-icon', 'restore');
            } else {
                btnMax.setAttribute('data-fluent-icon', 'maximize');
            }
            if (typeof injectIcons === 'function') injectIcons();
        }
    });
    
    document.getElementById('btn-close').addEventListener('click', () => {
        if (window.pywebview) window.pywebview.api.close();
    });
}

// Pointer Capture Window Dragging
function initPointerCaptureDrag() {
    let isDragging = false, startX = 0, startY = 0;
    document.querySelectorAll('.pywebview-drag-region').forEach(el => {
        el.addEventListener('pointerdown', (e) => {
            if (e.target.closest('.no-drag, button, input, select, a, textarea')) return;
            if (e.button === 0) {
                isDragging = true;
                startX = e.screenX;
                startY = e.screenY;
                el.setPointerCapture(e.pointerId);
                e.preventDefault();
            }
        });
        el.addEventListener('pointermove', (e) => {
            if (!isDragging) return;
            const dx = e.screenX - startX, dy = e.screenY - startY;
            if (dx !== 0 || dy !== 0) {
                startX = e.screenX;
                startY = e.screenY;
                if (window.pywebview) window.pywebview.api.move_delta(dx, dy);
            }
        });
        el.addEventListener('pointerup', (e) => {
            if (isDragging) {
                isDragging = false;
                try { el.releasePointerCapture(e.pointerId); } catch (err) {}
            }
        });
    });
}

// Helper to parse CFG text into dictionary
function parseCfgDict(cfgText) {
    const kv = {};
    if (!cfgText) return kv;
    cfgText.split('\n').forEach(line => {
        const clean = line.trim();
        if (!clean || clean.startsWith('//')) return;
        const parts = clean.split(/\s+/);
        if (parts.length >= 2) {
            const k = parts[0].replace(/["']/g, '').toLowerCase();
            const v = parts.slice(1).join(' ').replace(/["';]/g, '').trim();
            kv[k] = v;
        }
    });
    return kv;
}

// Load Dashboard Rich Visual Preview (Current Active CS2 Config)
async function loadDashboardPreview() {
    if (!window.pywebview || !window.pywebview.api) return;
    try {
        const state = await window.pywebview.api.get_app_state();
        const sw = document.getElementById('dash-active-switch');
        const label = document.getElementById('dash-switch-label');
        const profileName = document.getElementById('dash-profile-name');
        const btnRestore = document.getElementById('btn-restore-my-cfg');

        sw.checked = !!state.active_config_enabled;
        if (sw.checked) {
            label.innerText = 'ВКЛ';
            label.style.color = '#60cdff';
        } else {
            label.innerText = 'ОТКЛ';
            label.style.color = 'var(--win-text-tertiary)';
        }

        // Show who is installed
        if (state.is_custom_installed && state.installed_player_name) {
            profileName.innerText = `Конфиг ${state.installed_player_name}`;
            profileName.style.color = 'var(--win-accent)';
            btnRestore.style.display = 'inline-flex';
        } else {
            profileName.innerText = 'Мой личный конфиг';
            profileName.style.color = '#ffffff';
            btnRestore.style.display = 'none';
        }

        // Load active config text
        const userCfg = await window.pywebview.api.get_current_user_config();
        const kv = parseCfgDict(userCfg.content);

        // Render Crosshair in Visual Canvas with CS2 background
        const canvas = document.getElementById('dash-crosshair-canvas');
        if (canvas && typeof generateCrosshairSVG === 'function') {
            canvas.innerHTML = generateCrosshairSVG(kv);
        }

        // Fill parameters accurately
        document.getElementById('val-ch-size').innerText = kv.cl_crosshairsize || '1';
        document.getElementById('val-ch-gap').innerText = kv.cl_crosshairgap || '-3.7';
        document.getElementById('val-ch-thick').innerText = kv.cl_crosshairthickness || '1.1';
        document.getElementById('val-ch-dot').innerText = (kv.cl_crosshairdot === 'true' || kv.cl_crosshairdot === '1') ? 'Вкл' : 'Откл';

        document.getElementById('val-sens').innerText = kv.sensitivity || '1.25';
        document.getElementById('val-zoom-sens').innerText = kv.zoom_sensitivity_ratio || '1.00';
        document.getElementById('val-vm-fov').innerText = kv.viewmodel_fov || '68';
        
        const ox = kv.viewmodel_offset_x || '2.5';
        const oy = kv.viewmodel_offset_y || '0';
        const oz = kv.viewmodel_offset_z || '-1.5';
        document.getElementById('val-vm-offsets').innerText = `${ox} / ${oy} / ${oz}`;
        document.getElementById('val-radar-scale').innerText = kv.cl_radar_scale || kv.cl_hud_radar_scale || '0.90';
        document.getElementById('val-fps-max').innerText = kv.fps_max || '999';

        const codeBadge = document.getElementById('dash-crosshair-code-text');
        codeBadge.innerText = kv.apply_crosshair_code || 'CSGO-CUSTOM';

    } catch (e) {
        console.error('loadDashboardPreview error:', e);
    }
}

// System Status Check
async function checkSystemStatus() {
    if (!window.pywebview || !window.pywebview.api) return;
    try {
        const status = await window.pywebview.api.get_system_status();
        const dot = document.getElementById('cs2-status-dot');
        const text = document.getElementById('cs2-status-text');
        
        if (status.cs2_found) {
            dot.className = 'status-dot';
            text.innerText = 'CS2 обнаружен';
        } else {
            dot.className = 'status-dot offline';
            text.innerText = 'CS2 не найден';
        }

        const cs2Disp = document.getElementById('settings-cs2-path-display');
        const userDisp = document.getElementById('settings-userdata-path-display');
        const inputCs2 = document.getElementById('input-custom-cs2-path');
        
        if (cs2Disp) cs2Disp.innerText = status.cs2_cfg_path || 'Не обнаружено';
        if (userDisp) userDisp.innerText = status.userdata_path || 'Не обнаружено';
        if (inputCs2 && status.cs2_cfg_path) inputCs2.value = status.cs2_cfg_path;
    } catch (e) {
        console.error(e);
    }
}

// Reliable Fallback Avatar Helper
function getPlayerAvatarUrl(name, originalUrl) {
    if (originalUrl && originalUrl.startsWith('http')) return originalUrl;
    return `https://api.dicebear.com/7.x/identicon/svg?seed=${name}&backgroundColor=1c202e`;
}

// Load Pro Players from Instant Cache
async function loadProPlayers() {
    if (!window.pywebview || !window.pywebview.api) return;
    try {
        const search = document.getElementById('search-players').value;
        const team = document.getElementById('filter-team').value;
        const players = await window.pywebview.api.get_players(search, team);
        
        const container = document.getElementById('players-grid-container');
        container.innerHTML = '';

        if (players.length === 0) {
            container.innerHTML = '<div style="color: var(--win-text-tertiary); grid-column: 1/-1; padding: 40px; text-align: center;">Ничего не найдено</div>';
            return;
        }

        players.forEach(p => {
            const card = document.createElement('div');
            card.className = 'player-card';
            card.style.cursor = 'pointer';
            
            const avatarUrl = getPlayerAvatarUrl(p.name, p.avatar);
            const fallbackAvatar = `https://api.dicebear.com/7.x/identicon/svg?seed=${p.name}&backgroundColor=1c202e`;

            card.innerHTML = `
                <div class="player-card-header" onclick="openPlayerPreview('${p.name}')">
                    <img class="player-avatar" src="${avatarUrl}" alt="${p.name}" onerror="this.onerror=null; this.src='${fallbackAvatar}';">
                    <div class="player-info">
                        <h3>${p.name}</h3>
                        <div class="player-team">${p.team} • ${p.role || 'Pro'}</div>
                    </div>
                </div>
                
                <div class="player-specs-grid" onclick="openPlayerPreview('${p.name}')">
                    <div>
                        <div class="spec-label">Sens / DPI</div>
                        <div class="spec-value">${p.sens || '2.0'} @ ${p.dpi || '400'}</div>
                    </div>
                    <div>
                        <div class="spec-label">eDPI</div>
                        <div class="spec-value" style="color: var(--win-accent);">${p.edpi || '800'}</div>
                    </div>
                    <div>
                        <div class="spec-label">Разрешение</div>
                        <div class="spec-value">${p.res || '1280x960'}</div>
                    </div>
                    <div>
                        <div class="spec-label">Мышь</div>
                        <div class="spec-value" style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">${p.mouse || 'Gaming Mouse'}</div>
                    </div>
                </div>

                <div style="display: flex; gap: 8px; margin-top: auto;">
                    <button class="win-btn win-btn-secondary" style="flex: 1;" onclick="openPlayerPreview('${p.name}')">
                        Предпросмотр
                    </button>
                    <button class="win-btn win-btn-primary" style="flex: 1.2;" onclick="openModularInstaller('${p.name}')">
                        Установить
                    </button>
                </div>
            `;
            container.appendChild(card);
        });
    } catch (e) {
        console.error(e);
    }
}

// OPEN PLAYER PREVIEW MODAL
window.openPlayerPreview = async function(playerName) {
    currentPreviewPlayerName = playerName;
    const res = await window.pywebview.api.get_player_config_data(playerName);
    if (!res.success) {
        showToast('Ошибка загрузки данных игрока');
        return;
    }

    const p = res.player;
    const kv = parseCfgDict(res.raw_cfg);

    document.getElementById('prev-modal-name').innerText = p.name;
    document.getElementById('prev-modal-team').innerText = `${p.team} • ${p.role || 'Pro Player'}`;
    document.getElementById('prev-modal-avatar').src = getPlayerAvatarUrl(p.name, p.avatar);

    document.getElementById('prev-modal-sens').innerText = kv.sensitivity || p.sens || '2.00';
    document.getElementById('prev-modal-edpi').innerText = `${p.dpi || '400'} / ${p.edpi || '800'}`;
    document.getElementById('prev-modal-res').innerText = p.res || '1280x960';
    document.getElementById('prev-modal-hz').innerText = p.hz || '360Hz';
    document.getElementById('prev-modal-mouse').innerText = p.mouse || 'Gaming Mouse';

    // Render Player Crosshair
    const canvas = document.getElementById('prev-modal-crosshair-canvas');
    if (canvas && typeof generateCrosshairSVG === 'function') {
        canvas.innerHTML = generateCrosshairSVG(kv);
    }

    // Parameters Grid
    const grid = document.getElementById('prev-modal-params-grid');
    grid.innerHTML = `
        <div class="param-row"><span class="param-name">Размер прицела</span><span class="param-val">${kv.cl_crosshairsize || '1.5'}</span></div>
        <div class="param-row"><span class="param-name">Зазор прицела</span><span class="param-val">${kv.cl_crosshairgap || '-3'}</span></div>
        <div class="param-row"><span class="param-name">Толщина прицела</span><span class="param-val">${kv.cl_crosshairthickness || '1'}</span></div>
        <div class="param-row"><span class="param-name">Точка</span><span class="param-val">${kv.cl_crosshairdot === '1' ? 'Вкл' : 'Откл'}</span></div>
        <div class="param-row"><span class="param-name">Viewmodel FOV</span><span class="param-val">${kv.viewmodel_fov || '68'}</span></div>
        <div class="param-row"><span class="param-name">Offset X / Y / Z</span><span class="param-val">${kv.viewmodel_offset_x || '2.5'} / ${kv.viewmodel_offset_y || '0'} / ${kv.viewmodel_offset_z || '-1.5'}</span></div>
        <div class="param-row"><span class="param-name">Масштаб Радара</span><span class="param-val">${kv.cl_radar_scale || kv.cl_hud_radar_scale || '0.90'}</span></div>
        <div class="param-row"><span class="param-name">Ограничение FPS</span><span class="param-val">${kv.fps_max || '999'}</span></div>
    `;

    document.getElementById('modal-player-preview').classList.add('active');
    if (typeof injectIcons === 'function') injectIcons();
};

// Open Smart Filtered Comparison (Diff)
window.openQuickDiff = async function(playerName, category = 'all') {
    currentDiffPlayer = playerName;
    document.getElementById('modal-diff-title').innerText = `Сравнение: Мой конфиг vs ${playerName}`;
    const container = document.getElementById('diff-content-container');
    container.innerHTML = '<div style="color: var(--win-text-secondary); text-align: center; padding: 20px;">Анализ параметров...</div>';
    document.getElementById('modal-diff').classList.add('active');
    
    const diffRes = await window.pywebview.api.compare_config_with_player(playerName, category);
    if (!diffRes.success) {
        container.innerHTML = `<div style="color: #e74c3c; padding: 20px;">${diffRes.message}</div>`;
        return;
    }

    if (diffRes.differences.length === 0) {
        container.innerHTML = '<div style="color: #00e676; padding: 20px; text-align: center;">Конфигурации в этой категории полностью идентичны!</div>';
        return;
    }

    let html = `
        <div style="display: flex; gap: 8px; margin-bottom: 14px; flex-wrap: wrap;">
            <button class="win-btn ${category === 'all' ? 'win-btn-primary' : 'win-btn-secondary'}" style="height: 26px; font-size: 11.5px; padding: 0 10px;" onclick="openQuickDiff('${playerName}', 'all')">Все (${diffRes.total_differences})</button>
            <button class="win-btn ${category === 'crosshair' ? 'win-btn-primary' : 'win-btn-secondary'}" style="height: 26px; font-size: 11.5px; padding: 0 10px;" onclick="openQuickDiff('${playerName}', 'crosshair')">Прицел</button>
            <button class="win-btn ${category === 'viewmodel' ? 'win-btn-primary' : 'win-btn-secondary'}" style="height: 26px; font-size: 11.5px; padding: 0 10px;" onclick="openQuickDiff('${playerName}', 'viewmodel')">Руки</button>
            <button class="win-btn ${category === 'sens' ? 'win-btn-primary' : 'win-btn-secondary'}" style="height: 26px; font-size: 11.5px; padding: 0 10px;" onclick="openQuickDiff('${playerName}', 'sens')">Сенса</button>
            <button class="win-btn ${category === 'hud' ? 'win-btn-primary' : 'win-btn-secondary'}" style="height: 26px; font-size: 11.5px; padding: 0 10px;" onclick="openQuickDiff('${playerName}', 'hud')">HUD / Радар</button>
            <button class="win-btn ${category === 'binds' ? 'win-btn-primary' : 'win-btn-secondary'}" style="height: 26px; font-size: 11.5px; padding: 0 10px;" onclick="openQuickDiff('${playerName}', 'binds')">Бинды</button>
        </div>

        <table style="width: 100%; border-collapse: collapse; font-size: 12px; font-family: 'Cascadia Code', monospace;">
            <thead>
                <tr style="border-bottom: 1px solid var(--win-border-divider); color: var(--win-text-tertiary); text-align: left;">
                    <th style="padding: 8px 6px;">Команда / Бинд</th>
                    <th style="padding: 8px 6px;">У ${playerName}</th>
                    <th style="padding: 8px 6px;">У Вас в игре</th>
                </tr>
            </thead>
            <tbody>
    `;

    diffRes.differences.forEach(d => {
        const isChanged = d.status === 'changed';
        const color = isChanged ? 'var(--win-accent)' : '#fcc251';
        html += `
            <tr style="border-bottom: 1px solid var(--win-border-subtle);">
                <td style="padding: 7px 6px; color: #fff;">${d.command}</td>
                <td style="padding: 7px 6px; color: ${color}; font-weight: 600;">${d.player_val}</td>
                <td style="padding: 7px 6px; color: var(--win-text-secondary);">${d.user_val}</td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    container.innerHTML = html;
};

// Open Modular Config Installer Modal
window.openModularInstaller = async function(playerName) {
    currentPlayerModal = playerName;
    document.getElementById('modal-player-name').innerText = `Установка конфига: ${playerName}`;
    
    const res = await window.pywebview.api.get_player_config_data(playerName);
    if (res.success) {
        currentModalCategories = res.categories;
        document.getElementById('cat-count-crosshair').innerText = `${res.categories.crosshair.length} параметров прицела`;
        document.getElementById('cat-count-viewmodel').innerText = `${res.categories.viewmodel.length} параметров рук`;
        document.getElementById('cat-count-hud').innerText = `${res.categories.hud_radar.length} параметров радара/худа`;
        document.getElementById('cat-count-sens').innerText = `Чувствительность (${res.player.sens || '2.0'})`;
        document.getElementById('cat-count-fps').innerText = `${res.categories.video_fps.length} параметров FPS/Оптимизации`;
        document.getElementById('cat-count-binds').innerText = `${res.categories.binds.length} биндов (осторожно)`;
    }

    document.getElementById('modal-installer').classList.add('active');
    if (typeof injectIcons === 'function') injectIcons();
};

// Apply Modular Config (Direct into autoexec.cfg + Instant UI update)
async function applyModularConfig() {
    if (!currentPlayerModal || !window.pywebview) return;
    
    const selected = {
        crosshair: document.getElementById('check-crosshair').checked,
        viewmodel: document.getElementById('check-viewmodel').checked,
        hud_radar: document.getElementById('check-hud').checked,
        sensitivity: document.getElementById('check-sensitivity').checked,
        video_fps: document.getElementById('check-fps').checked,
        binds: document.getElementById('check-binds').checked,
        other: true
    };
    
    const autoBackup = document.getElementById('check-auto-backup').checked;
    const res = await window.pywebview.api.apply_modular_config(currentPlayerModal, selected, autoBackup);
    
    if (res.success) {
        showToast(`Успешно: конфиг ${currentPlayerModal} установлен в игру!`);
        document.getElementById('modal-installer').classList.remove('active');
        document.getElementById('modal-player-preview').classList.remove('active');
        
        // Instant Switch to Dashboard & Update View
        document.querySelector('[data-page=dashboard]').click();
        await loadDashboardPreview();
        loadBackups();
    } else {
        showToast(`Ошибка: ${res.message}`);
    }
}

// 1-Click Restore Original Config
async function restoreOriginalConfig() {
    if (!window.pywebview) return;
    if (!confirm('Вернуть ваш оригинальный личный конфиг CS2?')) return;
    
    const res = await window.pywebview.api.restore_original_user_config();
    if (res.success) {
        showToast('Ваш оригинальный конфиг возвращен!');
        await loadDashboardPreview();
        loadMyConfig();
    } else {
        showToast(`Ошибка: ${res.message}`);
    }
}

// Load My Config & Editor
async function loadMyConfig() {
    if (!window.pywebview || !window.pywebview.api) return;
    const res = await window.pywebview.api.get_current_user_config();
    const editor = document.getElementById('my-cfg-editor');
    if (res.success && res.content) {
        editor.value = res.content;
    } else {
        editor.value = `// autoexec.cfg пока пуст\nfps_max "999"\ncl_showfps "1"\n`;
    }
}

// Force re-extract live settings from Steam Userdata
async function extractLiveSettings() {
    if (!window.pywebview || !window.pywebview.api) return;
    const res = await window.pywebview.api.extract_user_ingame_settings();
    if (res.success) {
        document.getElementById('my-cfg-editor').value = res.content;
        showToast(`Считано: ${res.convars_count} параметров и ${res.binds_count} биндов из CS2`);
        loadDashboardPreview();
    }
}

// Save Current Config
async function saveCurrentConfig() {
    if (!window.pywebview || !window.pywebview.api) return;
    const content = document.getElementById('my-cfg-editor').value;
    const res = await window.pywebview.api.save_current_user_config(content);
    if (res.success) {
        showToast('Конфиг сохранен в autoexec.cfg');
        loadDashboardPreview();
        loadBackups();
    } else {
        showToast(`Ошибка: ${res.message}`);
    }
}

// Save Custom Profile
async function saveCustomProfile() {
    if (!window.pywebview || !window.pywebview.api) return;
    const profileName = prompt('Введите название вашего профиля:', 'Мой_Идеальный_Конфиг');
    if (!profileName) return;
    
    const content = document.getElementById('my-cfg-editor').value;
    const res = await window.pywebview.api.save_as_custom_profile(profileName, content);
    if (res.success) {
        showToast(`Профиль "${profileName}" сохранён`);
    } else {
        showToast(`Ошибка: ${res.message}`);
    }
}

// Load Backups
async function loadBackups() {
    if (!window.pywebview || !window.pywebview.api) return;
    const backups = await window.pywebview.api.get_backups_list();
    const container = document.getElementById('backups-list-container');
    container.innerHTML = '';

    if (backups.length === 0) {
        container.innerHTML = '<div style="color: var(--win-text-tertiary); padding: 40px; text-align: center;">Пока нет резервных копий. Они создаются автоматически перед изменениями!</div>';
        return;
    }

    backups.forEach(b => {
        const item = document.createElement('div');
        item.className = 'backup-item';
        item.innerHTML = `
            <div>
                <div class="backup-title">${b.label || b.name}</div>
                <div class="backup-meta">${b.created_at} • Файлов: ${b.files_count || 1}</div>
            </div>
            <button class="win-btn win-btn-secondary" onclick="restoreBackup('${b.name}')">
                Восстановить
            </button>
        `;
        container.appendChild(item);
    });
}

// Restore Backup
window.restoreBackup = async function(backupName) {
    if (!confirm(`Восстановить настройки из копии "${backupName}"?`)) return;
    const res = await window.pywebview.api.restore_backup(backupName);
    if (res.success) {
        showToast(`Конфиг восстановлен из копии!`);
        loadDashboardPreview();
        loadMyConfig();
    } else {
        showToast(`Ошибка: ${res.message}`);
    }
};

// Create Manual Backup
async function createManualBackup() {
    const label = prompt('Название резервной копии:', 'Ручной_Снимок');
    if (label === null) return;
    const res = await window.pywebview.api.create_backup(label);
    if (res.success) {
        showToast('Резервная копия создана');
        loadBackups();
    } else {
        showToast('Ошибка создания бэкапа');
    }
}

// Event Listeners
function initEventListeners() {
    // Restore original config button
    document.getElementById('btn-restore-my-cfg').addEventListener('click', restoreOriginalConfig);

    // Dashboard Active Switch Toggle
    document.getElementById('dash-active-switch').addEventListener('change', async (e) => {
        const enable = e.target.checked;
        const res = await window.pywebview.api.toggle_active_config(enable);
        if (res.success) {
            showToast(res.message);
            loadDashboardPreview();
        }
    });

    // Standalone Apply Sensitivity in 1 Click
    const btnApplySingleSens = document.getElementById('btn-apply-single-sens');
    if (btnApplySingleSens) {
        btnApplySingleSens.addEventListener('click', async () => {
            const inputSens = document.getElementById('input-single-sens');
            const val = parseFloat(inputSens.value);
            if (!val || isNaN(val) || val <= 0) {
                showToast('Введите корректное число чувствительности (например, 1.25)');
                return;
            }
            const res = await window.pywebview.api.apply_single_sensitivity(val);
            if (res.success) {
                showToast(res.message);
                document.getElementById('val-sens').innerText = val;
                inputSens.value = '';
            } else {
                showToast(`Ошибка: ${res.message}`);
            }
        });
    }

    // Search and Filters
    document.getElementById('search-players').addEventListener('input', () => loadProPlayers());
    document.getElementById('filter-team').addEventListener('change', () => loadProPlayers());
    
    document.getElementById('btn-sync-online').addEventListener('click', async () => {
        showToast('Синхронизация базы данных...');
        const res = await window.pywebview.api.sync_database();
        if (res.success) {
            showToast(`Синхронизировано ${res.count} игроков`);
            loadProPlayers();
        } else {
            showToast(`Ошибка: ${res.message}`);
        }
    });

    // Editor Buttons
    document.getElementById('btn-extract-live-settings').addEventListener('click', extractLiveSettings);
    document.getElementById('btn-save-current-cfg').addEventListener('click', saveCurrentConfig);
    document.getElementById('btn-save-as-profile').addEventListener('click', saveCustomProfile);
    document.getElementById('btn-create-manual-backup').addEventListener('click', createManualBackup);

    // Modal controls
    document.getElementById('btn-modal-close').addEventListener('click', () => {
        document.getElementById('modal-installer').classList.remove('active');
    });
    document.getElementById('btn-modal-cancel').addEventListener('click', () => {
        document.getElementById('modal-installer').classList.remove('active');
    });
    document.getElementById('btn-modal-apply').addEventListener('click', applyModularConfig);

    document.getElementById('btn-diff-close').addEventListener('click', () => {
        document.getElementById('modal-diff').classList.remove('active');
    });

    // Preview Modal buttons
    document.getElementById('btn-preview-close').addEventListener('click', () => {
        document.getElementById('modal-player-preview').classList.remove('active');
    });
    document.getElementById('btn-prev-cancel').addEventListener('click', () => {
        document.getElementById('modal-player-preview').classList.remove('active');
    });
    document.getElementById('btn-prev-compare-btn').addEventListener('click', () => {
        if (currentPreviewPlayerName) openQuickDiff(currentPreviewPlayerName);
    });
    document.getElementById('btn-prev-install-btn').addEventListener('click', () => {
        if (currentPreviewPlayerName) openModularInstaller(currentPreviewPlayerName);
    });

    // Custom Path
    document.getElementById('btn-apply-custom-path').addEventListener('click', async () => {
        const path = document.getElementById('input-custom-cs2-path').value;
        const res = await window.pywebview.api.set_custom_cs2_path(path);
        if (res.success) {
            showToast('Путь к CS2 обновлен');
            checkSystemStatus();
        } else {
            showToast(`Ошибка: ${res.message}`);
        }
    });
}
