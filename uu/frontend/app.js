let clusterChart, varianceChart;
const AUTHOR_COLORS = ['#6366f1', '#ec4899', '#10b981', '#f59e0b', '#8b5cf6', '#06b6d4'];

document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');

    dropZone.addEventListener('click', () => fileInput.click());
    
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = 'var(--primary)';
        dropZone.style.background = 'rgba(99, 102, 241, 0.1)';
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.style.borderColor = 'var(--border)';
        dropZone.style.background = 'transparent';
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        const files = e.dataTransfer.files;
        if (files.length) handleFileUpload(files[0]);
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) handleFileUpload(e.target.files[0]);
    });
});

async function handleFileUpload(file) {
    if (!file.name.endsWith('.pdf')) {
        alert('Please upload a PDF file.');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    // UI Feedback
    document.getElementById('drop-zone').classList.add('hidden');
    document.getElementById('loading').classList.remove('hidden');

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error('Analysis failed');

        const data = await response.json();
        renderResults(data);
    } catch (error) {
        alert('Error: ' + error.message);
        resetUI();
    }
}

function renderResults(data) {
    document.getElementById('upload-section').classList.add('hidden');
    document.getElementById('results-section').classList.remove('hidden');

    // Score & Metrics
    const score = data.stitched_score;
    document.getElementById('stitch-score').textContent = score + '%';
    document.getElementById('score-circle').style.background = `conic-gradient(var(--primary) ${score}%, transparent 0%)`;
    
    let label = "Likely single author";
    if (score > 20) label = "Mild suspicion";
    if (score > 50) label = "Strong suspicion";
    if (score > 80) label = "Highly stitched";
    document.getElementById('score-label').textContent = label;

    document.getElementById('author-count').textContent = data.estimated_authors;
    document.getElementById('total-paras').textContent = data.paragraphs.length;
    document.getElementById('suspicious-count').textContent = data.suspicious.length;

    // Heatmap
    const grid = document.getElementById('heatmap-grid');
    grid.innerHTML = '';
    const suspIds = new Set(data.suspicious.map(s => s.id));
    
    data.paragraphs.forEach(p => {
        const block = document.createElement('div');
        const authorIndex = p.author.charCodeAt(0) - 65;
        block.className = 'para-block';
        if (suspIds.has(p.id)) block.classList.add('suspicious');
        block.style.backgroundColor = AUTHOR_COLORS[authorIndex % AUTHOR_COLORS.length];
        block.onclick = () => showParagraph(p, data.suspicious.find(s => s.id === p.id));
        grid.appendChild(block);
    });

    // Legend
    const legend = document.getElementById('heatmap-legend');
    legend.innerHTML = '';
    for (let i = 0; i < data.estimated_authors; i++) {
        const item = document.createElement('div');
        item.className = 'legend-item';
        item.innerHTML = `<span class="dot" style="background: ${AUTHOR_COLORS[i % AUTHOR_COLORS.length]}"></span> Author ${String.fromCharCode(65+i)}`;
        legend.appendChild(item);
    }

    // Charts
    initCharts(data);

    // Forensic List
    const forensicList = document.getElementById('suspicious-list');
    forensicList.innerHTML = '';
    data.suspicious.forEach(s => {
        const item = document.createElement('div');
        item.className = 'forensic-item';
        item.innerHTML = `
            <div class="forensic-info">
                <strong>Paragraph ${s.id}</strong>
                <p>${s.reason}</p>
            </div>
        `;
        forensicList.appendChild(item);
    });

    // Sources
    const sourceGrid = document.getElementById('source-grid');
    sourceGrid.innerHTML = '';
    data.sources.forEach(s => {
        s.matches.forEach(m => {
            const card = document.createElement('div');
            card.className = 'source-item';
            card.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <h4>${m.title}</h4>
                    <span class="sim-badge">${m.similarity}% Match</span>
                </div>
                <p class="subtitle">Source: ${m.source} | Para ID: ${s.paragraph_id}</p>
                <p style="font-size: 0.85rem; margin-top: 0.5rem;">"${m.snippet}"</p>
            `;
            sourceGrid.appendChild(card);
        });
    });
}

function initCharts(data) {
    const ctx1 = document.getElementById('clusterChart').getContext('2d');
    const counts = {};
    data.paragraphs.forEach(p => counts[p.author] = (counts[p.author] || 0) + 1);

    if (clusterChart) clusterChart.destroy();
    clusterChart = new Chart(ctx1, {
        type: 'doughnut',
        data: {
            labels: Object.keys(counts).map(a => 'Author ' + a),
            datasets: [{
                data: Object.values(counts),
                backgroundColor: AUTHOR_COLORS,
                borderWidth: 0
            }]
        },
        options: {
            plugins: { legend: { position: 'bottom', labels: { color: '#94a3b8' } } }
        }
    });

    const ctx2 = document.getElementById('varianceChart').getContext('2d');
    // Simplified style variance: transition frequency over "time" (paragraphs)
    const varianceData = data.paragraphs.map((p, i) => {
        return { x: i + 1, y: p.author.charCodeAt(0) - 65 };
    });

    if (varianceChart) varianceChart.destroy();
    varianceChart = new Chart(ctx2, {
        type: 'line',
        data: {
            datasets: [{
                label: 'Author Cluster Shift',
                data: varianceData,
                borderColor: 'var(--primary)',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                fill: true,
                stepped: true
            }]
        },
        options: {
            scales: {
                y: { display: false },
                x: { ticks: { color: '#94a3b8' } }
            },
            plugins: { legend: { display: false } }
        }
    });
}

function showParagraph(p, suspicion) {
    document.getElementById('modal-title').textContent = `Paragraph ${p.id} Details`;
    document.getElementById('modal-text').textContent = p.text;
    document.getElementById('modal-author').textContent = `Assigned Author: ${p.author}`;
    document.getElementById('modal-reason').textContent = suspicion ? `Flag: ${suspicion.reason}` : 'No flags';
    document.getElementById('modal-reason').style.color = suspicion ? 'var(--accent-red)' : 'var(--accent-green)';
    document.getElementById('paragraph-modal').classList.remove('hidden');
}

function closeModal() {
    document.getElementById('paragraph-modal').classList.add('hidden');
}

function resetUI() {
    document.getElementById('results-section').classList.add('hidden');
    document.getElementById('upload-section').classList.remove('hidden');
    document.getElementById('drop-zone').classList.remove('hidden');
    document.getElementById('loading').classList.add('hidden');
}
