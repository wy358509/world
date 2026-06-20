/**
 * 青溪镇API调用模块
 * 封装所有与后端的通信
 */

const API_BASE = '';

// API调用封装
async function apiCall(endpoint, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    const mergedOptions = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, mergedOptions);
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || 'API调用失败');
        }
        
        return data.data;
    } catch (error) {
        console.error(`API调用失败 [${endpoint}]:`, error);
        throw error;
    }
}

// ========== 状态API ==========

/**
 * 获取游戏状态
 * @returns {Object} { time, year, month, day, hour, season, weather, time_period }
 */
async function getGameStatus() {
    return apiCall('/api/status');
}

// ========== 世界概览API ==========

/**
 * 获取世界概览
 * @returns {Object} { world_name, locations, characters, factions, stats }
 */
async function getWorldOverview() {
    return apiCall('/api/world/overview');
}

// ========== 人物API ==========

/**
 * 获取所有人物列表
 * @returns {Array} 人物数组
 */
async function getCharacters() {
    return apiCall('/api/characters');
}

/**
 * 获取人物详情
 * @param {string} characterId - 人物ID
 * @returns {Object} 人物详细信息
 */
async function getCharacterDetail(characterId) {
    return apiCall(`/api/characters/${characterId}`);
}

/**
 * 获取人物背包
 * @param {string} characterId - 人物ID
 * @returns {Array} 背包物品数组
 */
async function getCharacterInventory(characterId) {
    return apiCall(`/api/inventory/${characterId}`);
}

// ========== 商店API ==========

/**
 * 获取商店列表
 * @returns {Array} 商店数组
 */
async function getShops() {
    return apiCall('/api/shops');
}

/**
 * 获取丹药列表
 * @returns {Array} 丹药数组
 */
async function getPills() {
    return apiCall('/api/pills');
}

// ========== 时间API ==========

/**
 * 推进时间
 * @param {number} hours - 小时数
 * @returns {Object} 新时间信息
 */
async function advanceTime(hours = 1) {
    return apiCall('/api/time/advance', {
        method: 'POST',
        body: JSON.stringify({ hours }),
    });
}

/**
 * 设置时间
 * @param {number} year - 年份
 * @param {number} month - 月份
 * @param {number} day - 日期
 * @param {number} hour - 小时
 * @returns {Object} 设置后的时间信息
 */
async function setTime(year, month, day, hour = 8) {
    return apiCall('/api/time/set', {
        method: 'POST',
        body: JSON.stringify({ year, month, day, hour }),
    });
}

// ========== 推演API ==========

/**
 * 自动推演一年
 * @returns {Object} 推演结果
 */
async function simulateYear() {
    return apiCall('/api/simulation/advance_year');
}

// ========== 事件API ==========

/**
 * 获取当前时刻的事件
 * @returns {Array} 事件数组
 */
async function getCurrentEvents() {
    return apiCall('/api/events/current');
}

// ========== 职业API ==========

/**
 * 获取职业列表
 * @returns {Array} 职业数组
 */
async function getProfessions() {
    return apiCall('/api/professions');
}

// ========== 地点API ==========

/**
 * 获取地点列表
 * @returns {Array} 地点数组
 */
async function getLocations() {
    return apiCall('/api/locations');
}

// 导出所有API函数
window.api = {
    getGameStatus,
    getWorldOverview,
    getCharacters,
    getCharacterDetail,
    getCharacterInventory,
    getShops,
    getPills,
    advanceTime,
    setTime,
    simulateYear,
    getCurrentEvents,
    getProfessions,
    getLocations,
};
