/**
 * System Monitor Web Dashboard
 * Real-time data fetching and Chart.js visualization
 */

// ═══════════════ CHART CONFIGURATION ═══════════════
const CHART_COLORS = {
    cyan: '#00e5ff',
    green: '#00ff88',
    magenta: '#ff00ff',
    yellow: '#ffea00',
    red: '#ff3366',
    orange: '#ff7043',
    purple: '#b388ff',
    dim: '#5a5a7a',
    grid: '#1e1e3a',
    bg: '#10101c',
};

const CHART_DEFAULTS = {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 400, easing: 'easeOutQuart' },
    plugins: {
        legend: { display: false },
        tooltip: {
            backgroundColor: '#0a0a18ee',
            titleColor: CHART_COLORS.cyan,
            bodyColor: '#e0e0ff',
            borderColor: CHART_COLORS.grid,
            borderWidth: 1,
            cornerRadius: 8,
            titleFont: { family: "'JetBrains Mono'" },
            bodyFont: { family: "'JetBrains Mono'", size: 11 },
        },
    },
    scales: {
        x: {
            display: false,
            grid: { display: false },
        },
        y: {
            min: 0, max: 100,
            grid: { color: CHART_COLORS.grid + '40', lineWidth: 0.5 },
            ticks: { color: CHART_COLORS.dim, font: { size: 10, family: "'JetBrains Mono'" } },
        },
    },
};

// ═══════════════ STATE ═══════════════
let cpuChart, memChart, netChart;
const cpuHistory = new Array(60).fill(0);
const memHistory = new Array(60).fill(0);
const netUpHistory = new Array(60).fill(0);
const netDownHistory = new Array(60).fill(0);
const labels = new Array(60).fill('');

// ═══════════════ INIT CHARTS ═══════════════
function initCharts() {
    // CPU Chart
    const cpuCtx = document.getElementById('cpu-chart').getContext('2d');
    const cpuGrad = cpuCtx.createLinearGradient(0, 0, 0, 160);
    cpuGrad.addColorStop(0, '#00e5ff30');
    cpuGrad.addColorStop(1, '#00e5ff00');

    cpuChart = new Chart(cpuCtx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                data: cpuHistory,
                borderColor: CHART_COLORS.cyan,
                backgroundColor: cpuGrad,
                fill: true,
                tension: 0.4,
                borderWidth: 2,
                pointRadius: 0,
                pointHitRadius: 10,
            }],
        },
        options: { ...CHART_DEFAULTS },
    });

    // Memory Chart
    const memCtx = document.getElementById('mem-chart').getContext('2d');
    const memGrad = memCtx.createLinearGradient(0, 0, 0, 120);
    memGrad.addColorStop(0, '#b388ff30');
    memGrad.addColorStop(1, '#b388ff00');

    memChart = new Chart(memCtx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                data: memHistory,
                borderColor: CHART_COLORS.purple,
                backgroundColor: memGrad,
                fill: true,
                tension: 0.4,
                borderWidth: 2,
                pointRadius: 0,
            }],
        },
        options: { ...CHART_DEFAULTS },
    });

    // Network Chart
    const netCtx = document.getElementById('net-chart').getContext('2d');
    netChart = new Chart(netCtx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Upload',
                    data: netUpHistory,
                    borderColor: CHART_COLORS.magenta,
                    backgroundColor: '#ff00ff10',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 1.5,
                    pointRadius: 0,
                },
                {
                    label: 'Download',
                    data: netDownHistory,
                    borderColor: CHART_COLORS.cyan,
                    backgroundColor: '#00e5ff10',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 1.5,
                    pointRadius: 0,
                },
            ],
        },
        options: {
            ...CHART_DEFAULTS,
            scales: {
                ...CHART_DEFAULTS.scales,
                y: {
                    ...CHART_DEFAULTS.scales.y,
                    min: undefined, max: undefined,
                    ticks: {
                        ...CHART_DEFAULTS.scales.y.ticks,
                        callback: v => formatBytes(v) + '/s',
                    },
                },
            },
        },
    });
}

// ═══════════════ UTILITY ═══════════════
function formatBytes(bytes) {
    if (bytes === 0) return '0 B';
    const units = ['B', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    const idx = Math.min(i, units.length - 1);
    return (bytes / Math.pow(1024, idx)).toFixed(1) + ' ' + units[idx];
}

function getUsageColor(pct) {
    if (pct < 50) return CHART_COLORS.green;
    if (pct < 80) return CHART_COLORS.yellow;
    return CHART_COLORS.red;
}

function getUsageClass(pct) {
    if (pct > 50) return 'cpu-high';
    if (pct > 10) return 'cpu-mid';
    return 'cpu-low';
}

// ═══════════════ DATA FETCH ═══════════════
async function fetchData() {
    try {
        const resp = await fetch('/api/all');
        if (!resp.ok) throw new Error('API error');
        const data = await resp.json();
        updateDashboard(data);
    } catch (err) {
        console.error('Fetch error:', err);
    }
}

// ═══════════════ UPDATE DASHBOARD ═══════════════
function updateDashboard(data) {
    updateHeader(data);
    updateCPU(data.cpu);
    updateMemory(data.memory);
    updateNetwork(data.network);
    updateDisk(data.disk);
    updateProcesses(data.processes);
    updateAlerts(data.alerts);
    updateExtras(data.extras);
    document.getElementById('last-update').textContent = 'Last update: ' + data.timestamp;
}

function updateExtras(extras) {
    if (!extras) return;

    // Docker
    const dockerEl = document.getElementById('docker-status');
    if (extras.docker && extras.docker.available) {
        dockerEl.style.display = 'inline-block';
        if (extras.docker.status === "Running") {
            dockerEl.textContent = `🐳 Docker: ${extras.docker.containers_running} running`;
            dockerEl.classList.add('accent');
        } else {
            dockerEl.textContent = `🐳 Docker: ${extras.docker.status}`;
            dockerEl.classList.remove('accent');
        }
    } else {
        dockerEl.style.display = 'none';
    }

    // Battery
    const batEl = document.getElementById('battery-status');
    if (extras.battery && extras.battery.available) {
        batEl.style.display = 'inline-block';
        const plugIcon = extras.battery.plugged_in ? '⚡' : '🔋';
        batEl.textContent = `${plugIcon} ${extras.battery.percent}% (${extras.battery.time_left})`;
        if (extras.battery.percent < 20 && !extras.battery.plugged_in) {
            batEl.style.color = 'var(--neon-red)';
            batEl.style.borderColor = '#ff336640';
        } else {
            batEl.style.color = '';
            batEl.style.borderColor = '';
        }
    } else {
        batEl.style.display = 'none';
    }

    // Temperature
    const tempEl = document.getElementById('temp-status');
    if (extras.temperature && extras.temperature.available && extras.temperature.data) {
        // Find highest temp
        let maxTemp = 0;
        for (const sensorList of Object.values(extras.temperature.data)) {
            for (const sensor of sensorList) {
                if (sensor.current > maxTemp) maxTemp = sensor.current;
            }
        }
        
        if (maxTemp > 0) {
            tempEl.style.display = 'inline-block';
            tempEl.textContent = `🌡️ ${maxTemp.toFixed(1)}°C`;
            if (maxTemp > 80) {
                tempEl.style.color = 'var(--neon-red)';
                tempEl.style.borderColor = '#ff336640';
            } else if (maxTemp > 65) {
                tempEl.style.color = 'var(--neon-yellow)';
                tempEl.style.borderColor = '#ffea0040';
            } else {
                tempEl.style.color = '';
                tempEl.style.borderColor = '';
            }
        }
    } else {
        tempEl.style.display = 'none';
    }
}

function updateHeader(data) {
    const sys = data.system;
    document.getElementById('hostname').textContent = sys.hostname;
    document.getElementById('os-info').textContent = sys.os + ' ' + sys.os_release;
    document.getElementById('uptime').textContent = 'Uptime: ' + sys.uptime;

    const now = new Date();
    document.getElementById('clock').textContent =
        '⏰ ' + now.toLocaleTimeString('en-US', { hour12: false });
}

function updateCPU(cpu) {
    const pct = cpu.overall;
    const el = document.getElementById('cpu-overall');
    el.textContent = pct.toFixed(1) + '%';
    el.style.color = getUsageColor(pct);

    // Update chart
    cpuHistory.push(pct);
    cpuHistory.shift();
    cpuChart.data.datasets[0].data = [...cpuHistory];
    cpuChart.update('none');

    // Per-core bars
    const coresEl = document.getElementById('cpu-cores');
    coresEl.innerHTML = '';
    cpu.per_core.forEach((val, i) => {
        const item = document.createElement('div');
        item.className = 'core-item';
        item.innerHTML = `
            <span class="core-label">C${i}</span>
            <div class="core-bar"><div class="core-bar-fill" style="width:${val}%;background:${getUsageColor(val)}"></div></div>
            <span class="core-pct" style="color:${getUsageColor(val)}">${val.toFixed(0)}%</span>
        `;
        coresEl.appendChild(item);
    });

    // Meta
    document.getElementById('cpu-freq').textContent =
        (cpu.frequency.current || '—') + ' MHz';
    const la = cpu.load_average;
    document.getElementById('load-avg').textContent =
        la['1min'] + ' / ' + la['5min'] + ' / ' + la['15min'];
    document.getElementById('cpu-cores-count').textContent =
        cpu.physical_cores + 'P / ' + cpu.core_count + 'L';
}

function updateMemory(mem) {
    const ram = mem.ram;
    const swap = mem.swap;

    document.getElementById('mem-overall').textContent = ram.percent.toFixed(1) + '%';
    document.getElementById('mem-bar').style.width = ram.percent + '%';

    if (ram.percent > 85) {
        document.getElementById('mem-bar').classList.add('danger');
    } else {
        document.getElementById('mem-bar').classList.remove('danger');
    }

    document.getElementById('mem-used').textContent = ram.used_fmt;
    document.getElementById('mem-available').textContent = ram.available_fmt;
    document.getElementById('mem-total').textContent = ram.total_fmt;

    // Swap
    document.getElementById('swap-bar').style.width = swap.percent + '%';
    document.getElementById('swap-pct').textContent = swap.percent.toFixed(1) + '%';
    document.getElementById('swap-detail').textContent = swap.used_fmt + ' / ' + swap.total_fmt;

    // Chart
    memHistory.push(ram.percent);
    memHistory.shift();
    memChart.data.datasets[0].data = [...memHistory];
    memChart.update('none');
}

function updateNetwork(net) {
    const stats = net.stats;
    document.getElementById('net-upload').textContent = stats.upload_speed_fmt;
    document.getElementById('net-download').textContent = stats.download_speed_fmt;
    document.getElementById('net-total-sent').textContent = stats.bytes_sent_fmt;
    document.getElementById('net-total-recv').textContent = stats.bytes_recv_fmt;

    // Chart
    netUpHistory.push(stats.upload_speed);
    netUpHistory.shift();
    netDownHistory.push(stats.download_speed);
    netDownHistory.shift();
    netChart.data.datasets[0].data = [...netUpHistory];
    netChart.data.datasets[1].data = [...netDownHistory];
    netChart.update('none');
}

function updateDisk(disk) {
    const container = document.getElementById('disk-partitions');
    container.innerHTML = '';

    (disk.partitions || []).slice(0, 4).forEach(part => {
        const item = document.createElement('div');
        item.className = 'disk-item';
        item.innerHTML = `
            <div class="disk-item-header">
                <span class="disk-mount">${part.mountpoint}</span>
                <span class="disk-detail">${part.used_fmt} / ${part.total_fmt}</span>
            </div>
            <div class="disk-bar-container">
                <div class="disk-bar-fill" style="width:${part.percent}%"></div>
            </div>
        `;
        container.appendChild(item);
    });

    const io = disk.io || {};
    document.getElementById('disk-read').textContent = io.read_speed_fmt || '—';
    document.getElementById('disk-write').textContent = io.write_speed_fmt || '—';
}

function updateProcesses(procData) {
    const procs = procData.list || [];
    const counts = procData.counts || {};
    document.getElementById('proc-counts').textContent =
        `Total: ${counts.total || 0} | Running: ${counts.running || 0}`;

    const tbody = document.getElementById('process-tbody');
    tbody.innerHTML = '';

    procs.forEach(p => {
        const tr = document.createElement('tr');
        const cpuClass = getUsageClass(p.cpu_percent);
        const memClass = getUsageClass(p.memory_percent);
        const statusClass = 'status-' + (p.status || 'unknown');

        tr.innerHTML = `
            <td>${p.pid}</td>
            <td>${p.name}</td>
            <td class="${cpuClass}">${p.cpu_percent.toFixed(1)}</td>
            <td class="${memClass}">${p.memory_percent.toFixed(1)}</td>
            <td class="${statusClass}">${p.status}</td>
            <td>${p.username}</td>
        `;
        tbody.appendChild(tr);
    });
}

function updateAlerts(alerts) {
    const bar = document.getElementById('alert-bar');
    const text = document.getElementById('alert-text');

    if (!alerts || alerts.length === 0) {
        bar.classList.add('hidden');
        return;
    }

    bar.classList.remove('hidden');
    text.textContent = alerts.map(a => a.message).join('  │  ');
}

// ═══════════════ CONTROLS ═══════════════
document.getElementById('proc-sort').addEventListener('change', () => fetchData());
document.getElementById('proc-filter').addEventListener('input', () => fetchData());

// ═══════════════ INIT & LOOP ═══════════════
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    fetchData();
    setInterval(fetchData, 1000);

    // Clock update
    setInterval(() => {
        const now = new Date();
        document.getElementById('clock').textContent =
            '⏰ ' + now.toLocaleTimeString('en-US', { hour12: false });
    }, 1000);
});
