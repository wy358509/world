/**
 * 青溪镇仙侠世界模拟器 - 主应用
 * 处理UI交互和数据展示
 */

// 全局状态
const appState = {
    currentView: 'overview',
    characters: [],
    locations: [],
    professions: [],
    currentCharacterId: null,
    autoRefreshInterval: null,
};

// ========== 初始化 ==========

document.addEventListener('DOMContentLoaded', async () => {
    try {
        // 初始化应用
        await initApp();
        
        // 设置事件监听
        setupEventListeners();
        
        // 开始自动刷新
        startAutoRefresh();
        
    } catch (error) {
        console.error('初始化失败:', error);
        showToast('初始化失败: ' + error.message, 'error');
    }
});

async function initApp() {
    showLoading(true);
    
    try {
        // 加载初始数据
        await Promise.all([
            refreshGameStatus(),
            refreshWorldData(),
        ]);
        
        // 渲染初始视图
        renderCurrentView();
        
    } finally {
        showLoading(false);
    }
}

function setupEventListeners() {
    // 导航菜单
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            const view = item.dataset.view;
            if (view) {
                switchView(view);
            }
        });
    });
    
    // 快捷操作按钮
    document.getElementById('btn-advance-day')?.addEventListener('click', () => handleAdvanceTime(24));
    document.getElementById('btn-advance-month')?.addEventListener('click', () => handleAdvanceTime(24 * 30));
    document.getElementById('btn-simulate-year')?.addEventListener('click', handleSimulateYear);
    document.getElementById('btn-refresh')?.addEventListener('click', refreshAllData);
    
    // 模态框关闭
    document.querySelectorAll('.modal-overlay').forEach(overlay => {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                closeModal(overlay.id);
            }
        });
    });
    
    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.addEventListener('click', () => {
            const modal = btn.closest('.modal-overlay');
            if (modal) {
                closeModal(modal.id);
            }
        });
    });
}

// ========== 数据刷新 ==========

async function refreshGameStatus() {
    try {
        const status = await api.getGameStatus();
        updateTimeDisplay(status);
    } catch (error) {
        console.error('刷新游戏状态失败:', error);
    }
}

async function refreshWorldData() {
    try {
        const [characters, locations, professions] = await Promise.all([
            api.getCharacters(),
            api.getLocations(),
            api.getProfessions(),
        ]);
        
        appState.characters = characters;
        appState.locations = locations;
        appState.professions = professions;
        
        updateStats();
    } catch (error) {
        console.error('刷新世界数据失败:', error);
    }
}

async function refreshAllData() {
    showLoading(true);
    try {
        await Promise.all([
            refreshGameStatus(),
            refreshWorldData(),
        ]);
        renderCurrentView();
        showToast('数据已刷新', 'success');
    } catch (error) {
        showToast('刷新失败: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

function startAutoRefresh() {
    // 每10秒刷新一次数据
    if (appState.autoRefreshInterval) {
        clearInterval(appState.autoRefreshInterval);
    }
    appState.autoRefreshInterval = setInterval(async () => {
        await refreshGameStatus();
    }, 10000);
}

// ========== 视图切换 ==========

function switchView(viewName) {
    // 更新导航状态
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.toggle('active', item.dataset.view === viewName);
    });
    
    appState.currentView = viewName;
    renderCurrentView();
}

function renderCurrentView() {
    const contentArea = document.getElementById('content-area');
    if (!contentArea) return;
    
    switch (appState.currentView) {
        case 'overview':
            contentArea.innerHTML = renderOverview();
            break;
        case 'characters':
            contentArea.innerHTML = renderCharactersView();
            setupCharacterCards();
            break;
        case 'events':
            contentArea.innerHTML = renderEventsView();
            loadCurrentEvents();
            break;
        case 'locations':
            contentArea.innerHTML = renderLocationsView();
            break;
        case 'professions':
            contentArea.innerHTML = renderProfessionsView();
            break;
        case 'shops':
            contentArea.innerHTML = renderShopsView();
            setupShopsView();
            break;
        default:
            contentArea.innerHTML = renderOverview();
    }
}

// ========== 渲染函数 ==========

function renderOverview() {
    return `
        <div class="content-panel">
            <div class="panel-header">
                <span>🏛️ 世界概览</span>
            </div>
            <div class="panel-content">
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-icon">👥</div>
                        <div class="stat-value">${appState.characters.length}</div>
                        <div class="stat-label">镇民</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">📍</div>
                        <div class="stat-value">${appState.locations.length}</div>
                        <div class="stat-label">地点</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">⚔️</div>
                        <div class="stat-value">${appState.professions.length}</div>
                        <div class="stat-label">职业</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">🔥</div>
                        <div class="stat-value">${appState.characters.filter(c => c.cultivation !== '凡人').length}</div>
                        <div class="stat-label">修士</div>
                    </div>
                </div>
                
                <h3 class="mb-md text-gold">📍 地点分布</h3>
                <div class="character-grid">
                    ${appState.locations.map(loc => `
                        <div class="character-card" onclick="showLocationDetail('${loc.id}')">
                            <div class="character-header">
                                <span class="character-name">${loc.name}</span>
                                <span class="event-category category-season">${loc.type}</span>
                            </div>
                            <div class="character-info">
                                <div class="info-item">
                                    <span class="info-label">描述</span>
                                    <span class="info-value">${loc.description || '暂无描述'}</span>
                                </div>
                                <div class="info-item">
                                    <span class="info-label">人数</span>
                                    <span class="info-value">${loc.character_count}人</span>
                                </div>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
        </div>
    `;
}

function renderCharactersView() {
    return `
        <div class="content-panel">
            <div class="panel-header">
                <span>👥 人物列表</span>
                <span class="text-secondary">共 ${appState.characters.length} 人</span>
            </div>
            <div class="panel-content">
                <div class="character-grid">
                    ${appState.characters.map(char => renderCharacterCard(char)).join('')}
                </div>
            </div>
        </div>
    `;
}

function renderCharacterCard(char) {
    const cultivationClass = getCultivationClass(char.cultivation);
    return `
        <div class="character-card" onclick="showCharacterDetail('${char.id}')">
            <div class="character-header">
                <span class="character-name">${char.name}</span>
                <span class="character-cultivation ${cultivationClass}">${char.cultivation}</span>
            </div>
            <div class="character-info">
                <div class="info-item">
                    <span class="info-label">年龄</span>
                    <span class="info-value">${char.age}岁</span>
                </div>
                <div class="info-item">
                    <span class="info-label">性别</span>
                    <span class="info-value">${char.gender || '未知'}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">职业</span>
                    <span class="info-value">${char.occupation || '无'}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">地点</span>
                    <span class="info-value">${char.location}</span>
                </div>
            </div>
            ${char.cultivation !== '凡人' ? `
                <div class="character-progress">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${char.cultivation_progress}%"></div>
                    </div>
                    <div class="progress-label">
                        <span>修炼进度</span>
                        <span>${char.cultivation_progress}%</span>
                    </div>
                </div>
            ` : ''}
        </div>
    `;
}

function renderEventsView() {
    return `
        <div class="content-panel">
            <div class="panel-header">
                <span>⚡ 当前事件</span>
                <button class="action-btn secondary" onclick="loadCurrentEvents()">
                    🔄 刷新
                </button>
            </div>
            <div class="panel-content">
                <div id="events-container" class="event-feed">
                    <div class="loading">加载中</div>
                </div>
            </div>
        </div>
    `;
}

function renderLocationsView() {
    return `
        <div class="content-panel">
            <div class="panel-header">
                <span>📍 地点详情</span>
            </div>
            <div class="panel-content">
                <div class="tabs">
                    ${appState.locations.map((loc, idx) => `
                        <div class="tab-item ${idx === 0 ? 'active' : ''}" 
                             onclick="switchLocationTab('${loc.id}', this)">
                            ${loc.name}
                        </div>
                    `).join('')}
                </div>
                <div id="location-content">
                    ${appState.locations[0] ? renderLocationContent(appState.locations[0]) : ''}
                </div>
            </div>
        </div>
    `;
}

function renderLocationContent(location) {
    const characters = appState.characters.filter(c => c.location_id === location.id);
    return `
        <div class="mb-lg">
            <p class="text-secondary">${location.description || '暂无描述'}</p>
        </div>
        <h4 class="mb-md text-gold">在场人物 (${characters.length})</h4>
        ${characters.length > 0 ? `
            <div class="character-grid">
                ${characters.map(char => renderCharacterCard(char)).join('')}
            </div>
        ` : '<p class="text-muted">暂无人物</p>'}
    `;
}

function renderProfessionsView() {
    const categories = {};
    appState.professions.forEach(prof => {
        if (!categories[prof.category]) {
            categories[prof.category] = [];
        }
        categories[prof.category].push(prof);
    });
    
    return `
        <div class="content-panel">
            <div class="panel-header">
                <span>⚔️ 职业列表</span>
            </div>
            <div class="panel-content">
                ${Object.entries(categories).map(([category, professions]) => `
                    <h3 class="mb-md text-gold">${category}</h3>
                    <div class="character-grid mb-lg">
                        ${professions.map(prof => `
                            <div class="character-card">
                                <div class="character-header">
                                    <span class="character-name">${prof.name}</span>
                                    <span class="text-secondary">${prof.character_count}人</span>
                                </div>
                                <div class="character-info">
                                    <div class="info-item">
                                        <span class="info-label">工作时间</span>
                                        <span class="info-value">${prof.work_hours}</span>
                                    </div>
                                    <div class="info-item">
                                        <span class="info-label">月收入</span>
                                        <span class="info-value">${prof.monthly_income}</span>
                                    </div>
                                </div>
                                <p class="text-secondary mt-md" style="font-size: 0.85rem;">
                                    ${prof.description}
                                </p>
                                ${prof.characters.length > 0 ? `
                                    <div class="mt-md">
                                        <span class="text-secondary">从业者：</span>
                                        ${prof.characters.map(c => `<span class="text-gold">${c.name}</span>`).join('、')}
                                    </div>
                                ` : ''}
                            </div>
                        `).join('')}
                    </div>
                `).join('')}
            </div>
        </div>
    `;
}

async function renderShopsView() {
    let shops = [];
    try {
        shops = await api.getShops();
    } catch (error) {
        console.error('加载商店失败:', error);
    }
    
    return `
        <div class="content-panel">
            <div class="panel-header">
                <span>🏪 商店列表</span>
            </div>
            <div class="panel-content">
                ${shops.length > 0 ? `
                    <div class="character-grid">
                        ${shops.map(shop => `
                            <div class="character-card">
                                <div class="character-header">
                                    <span class="character-name">${shop.name}</span>
                                    <span class="event-category category-fortune">${shop.shop_type}</span>
                                </div>
                                <p class="text-secondary">${shop.description || '暂无描述'}</p>
                            </div>
                        `).join('')}
                    </div>
                ` : '<p class="text-muted">暂无商店数据</p>'}
            </div>
        </div>
    `;
}

// ========== 时间控制 ==========

async function handleAdvanceTime(hours) {
    try {
        showLoading(true);
        await api.advanceTime(hours);
        await refreshAllData();
        showToast(`时间已推进 ${hours} 小时`, 'success');
    } catch (error) {
        showToast('推进时间失败: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

async function handleSimulateYear() {
    const btn = document.getElementById('btn-simulate-year');
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span class="loading">推演中</span>';
    }
    
    try {
        showLoading(true);
        const result = await api.simulateYear();
        
        // 显示推演结果
        let message = `推演完成！共 ${Object.values(result.months).reduce((sum, m) => 
            sum + Object.values(m.days).reduce((s, d) => s + d.length, 0), 0)} 个事件`;
        
        if (result.deaths && result.deaths.length > 0) {
            message += `\n逝世: ${result.deaths.map(d => d.character).join('、')}`;
        }
        
        showToast(message, 'success');
        await refreshAllData();
        
    } catch (error) {
        showToast('推演失败: ' + error.message, 'error');
    } finally {
        showLoading(false);
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '📅 推演一年';
        }
    }
}

// ========== 事件加载 ==========

async function loadCurrentEvents() {
    const container = document.getElementById('events-container');
    if (!container) return;
    
    container.innerHTML = '<div class="loading">加载中</div>';
    
    try {
        const events = await api.getCurrentEvents();
        
        if (events.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">✨</div>
                    <p>当前时刻暂无特别事件</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = events.map(event => `
            <div class="event-item">
                <div class="event-header">
                    <span class="event-category ${getCategoryClass(event.category)}">${event.category}</span>
                    <span class="event-time">${event.game_time}</span>
                </div>
                <div class="event-title">${event.title}</div>
                <div class="event-description">${event.description}</div>
            </div>
        `).join('');
        
    } catch (error) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">❌</div>
                <p>加载事件失败: ${error.message}</p>
            </div>
        `;
    }
}

// ========== 详情弹窗 ==========

async function showCharacterDetail(characterId) {
    try {
        const char = await api.getCharacterDetail(characterId);
        const inventory = await api.getCharacterInventory(characterId);
        
        const modal = document.getElementById('character-modal');
        if (!modal) return;
        
        document.getElementById('modal-character-title').textContent = char.name;
        document.getElementById('modal-character-content').innerHTML = `
            <div class="stats-grid mb-lg">
                <div class="stat-card">
                    <div class="stat-label">年龄</div>
                    <div class="stat-value">${char.age}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">寿命</div>
                    <div class="stat-value">${char.lifespan}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">灵石</div>
                    <div class="stat-value">${char.money}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">职业等级</div>
                    <div class="stat-value">${char.profession_level_name}</div>
                </div>
            </div>
            
            <div class="mb-lg">
                <h4 class="text-gold mb-md">📊 详细信息</h4>
                <table class="data-table">
                    <tr>
                        <td><strong>修为境界</strong></td>
                        <td class="text-gold">${char.cultivation}</td>
                    </tr>
                    <tr>
                        <td><strong>修炼进度</strong></td>
                        <td>${char.cultivation_progress}%</td>
                    </tr>
                    <tr>
                        <td><strong>灵根</strong></td>
                        <td>${char.spirit_root}</td>
                    </tr>
                    <tr>
                        <td><strong>职业</strong></td>
                        <td>${char.occupation || '无'}</td>
                    </tr>
                    <tr>
                        <td><strong>性格</strong></td>
                        <td>${char.personality || '未知'}</td>
                    </tr>
                    <tr>
                        <td><strong>势力</strong></td>
                        <td>${char.faction}</td>
                    </tr>
                    <tr>
                        <td><strong>当前位置</strong></td>
                        <td>${char.location}</td>
                    </tr>
                </table>
            </div>
            
            ${char.breakthrough_items && char.breakthrough_items.length > 0 ? `
                <div class="mb-lg">
                    <h4 class="text-gold mb-md">💎 突破物品</h4>
                    <div class="flex gap-sm">
                        ${char.breakthrough_items.map(item => `
                            <span class="event-category category-breakthrough">${item}</span>
                        `).join('')}
                    </div>
                </div>
            ` : ''}
            
            ${inventory.length > 0 ? `
                <div class="mb-lg">
                    <h4 class="text-gold mb-md">🎒 背包物品</h4>
                    <div class="flex gap-sm" style="flex-wrap: wrap;">
                        ${inventory.map(item => `
                            <span class="event-category category-fortune">${item.item_name} x${item.quantity}</span>
                        `).join('')}
                    </div>
                </div>
            ` : ''}
            
            ${char.description ? `
                <div class="mb-lg">
                    <h4 class="text-gold mb-md">📝 描述</h4>
                    <p class="text-secondary">${char.description}</p>
                </div>
            ` : ''}
        `;
        
        openModal('character-modal');
        
    } catch (error) {
        showToast('加载人物详情失败: ' + error.message, 'error');
    }
}

function showLocationDetail(locationId) {
    switchView('locations');
    const tab = document.querySelector(`.tab-item[onclick*="'${locationId}'"]`);
    if (tab) {
        tab.click();
    }
}

function switchLocationTab(locationId, element) {
    document.querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
    element.classList.add('active');
    
    const location = appState.locations.find(l => l.id === locationId);
    if (location) {
        document.getElementById('location-content').innerHTML = renderLocationContent(location);
        setupCharacterCards();
    }
}

// ========== UI工具函数 ==========

function updateTimeDisplay(status) {
    const timeDisplay = document.getElementById('time-display');
    if (!timeDisplay) return;
    
    timeDisplay.innerHTML = `
        <div class="time-info">
            <div class="time-year">${status.year}年</div>
            <div class="time-date">${status.month}月${status.day}日</div>
        </div>
        <div class="time-info">
            <div class="time-date">${status.time_period}</div>
            <div class="season-badge season-${status.season}">${status.season}季</div>
        </div>
    `;
}

function updateStats() {
    const charCountEl = document.getElementById('stat-characters');
    const locCountEl = document.getElementById('stat-locations');
    const cultivatorCountEl = document.getElementById('stat-cultivators');
    
    if (charCountEl) charCountEl.textContent = appState.characters.length;
    if (locCountEl) locCountEl.textContent = appState.locations.length;
    if (cultivatorCountEl) cultivatorCountEl.textContent = 
        appState.characters.filter(c => c.cultivation !== '凡人').length;
}

function setupCharacterCards() {
    // 重新绑定人物卡片点击事件
    document.querySelectorAll('.character-card').forEach(card => {
        const onclick = card.getAttribute('onclick');
        if (onclick && onclick.includes('showCharacterDetail')) {
            // 已经是正确的绑定
        }
    });
}

function setupShopsView() {
    // 商店视图初始化
}

function getCultivationClass(cultivation) {
    if (cultivation.includes('化神')) return 'cultivation-transcend';
    if (cultivation.includes('元婴')) return 'cultivation-yuan';
    if (cultivation.includes('金丹')) return 'cultivation-golden';
    if (cultivation.includes('筑基')) return 'cultivation-foundation';
    if (cultivation.includes('炼气')) return 'cultivation-qi';
    return 'cultivation-mortal';
}

function getCategoryClass(category) {
    const map = {
        '季节': 'category-season',
        '人物死亡': 'category-death',
        '修为突破': 'category-breakthrough',
        '机缘事件': 'category-fortune',
        '职业晋级': 'category-profession',
    };
    return map[category] || 'category-season';
}

function showLoading(show) {
    const loadingEl = document.getElementById('global-loading');
    if (loadingEl) {
        loadingEl.style.display = show ? 'flex' : 'none';
    }
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        padding: 12px 24px;
        background: ${type === 'success' ? 'var(--success)' : type === 'error' ? 'var(--danger)' : 'var(--info)'};
        color: white;
        border-radius: 4px;
        box-shadow: var(--shadow-lg);
        z-index: 9999;
        animation: slideIn 0.3s ease;
    `;
    toast.textContent = message;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    .flex { display: flex; }
    .gap-sm { gap: 0.5rem; }
`;
document.head.appendChild(style);

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
    }
}

// 导出应用状态
window.app = {
    state: appState,
    switchView,
    refreshAllData,
    showCharacterDetail,
    showLocationDetail,
};
