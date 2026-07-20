const API_BASE = 'http://localhost:8000/api';

let currentFile = null;
let selectedStyle = null;
let selectedFilter = null;

document.addEventListener('DOMContentLoaded', () => {
    initDragAndDrop();
    initTabs();
    initStyleCards();
    initFilterCards();
});

function initDragAndDrop() {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(event => {
        dropZone.addEventListener(event, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(event => {
        dropZone.addEventListener(event, highlight, false);
    });

    ['dragleave', 'drop'].forEach(event => {
        dropZone.addEventListener(event, unhighlight, false);
    });

    function highlight(e) {
        dropZone.classList.add('dragover');
    }

    function unhighlight(e) {
        dropZone.classList.remove('dragover');
    }

    dropZone.addEventListener('drop', handleDrop, false);
    fileInput.addEventListener('change', handleFileSelect, false);
}

function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

function handleFile(file) {
    if (!file.type.startsWith('image/')) {
        alert('Lütfen bir resim dosyası seçin');
        return;
    }

    currentFile = file;

    const reader = new FileReader();
    reader.onload = (e) => {
        document.getElementById('previewImage').src = e.target.result;
        document.getElementById('dropZone').style.display = 'none';
        document.getElementById('previewSection').style.display = 'block';
        document.getElementById('toolsSection').style.display = 'block';
    };
    reader.readAsDataURL(file);
}

function resetUpload() {
    currentFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('dropZone').style.display = 'block';
    document.getElementById('previewSection').style.display = 'none';
    document.getElementById('toolsSection').style.display = 'none';
    document.getElementById('resultSection').style.display = 'none';
}

function initTabs() {
    const tabs = document.querySelectorAll('.tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');

            document.querySelectorAll('.tab-content').forEach(content => {
                content.classList.remove('active');
            });

            const tabId = tab.dataset.tab + 'Tab';
            document.getElementById(tabId).classList.add('active');
        });
    });
}

function initStyleCards() {
    const cards = document.querySelectorAll('.style-card');
    cards.forEach(card => {
        card.addEventListener('click', () => {
            cards.forEach(c => c.classList.remove('selected'));
            card.classList.add('selected');
            selectedStyle = card.dataset.style;
            applyEdit('apply-style');
        });
    });
}

function initFilterCards() {
    const cards = document.querySelectorAll('.filter-card');
    cards.forEach(card => {
        card.addEventListener('click', () => {
            cards.forEach(c => c.classList.remove('selected'));
            card.classList.add('selected');
            selectedFilter = card.dataset.filter;
            applyEdit('apply-filter');
        });
    });
}

function showLoading() {
    document.getElementById('loadingOverlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingOverlay').style.display = 'none';
}

async function applyEdit(endpoint) {
    if (!currentFile) {
        alert('Lütfen önce bir fotoğraf yükleyin');
        return;
    }

    showLoading();

    try {
        const formData = new FormData();
        formData.append('file', currentFile);

        let url = `${API_BASE}/${endpoint}`;

        if (endpoint === 'apply-style' && selectedStyle) {
            url += `?style=${selectedStyle}`;
        } else if (endpoint === 'apply-filter' && selectedFilter) {
            url += `?filter_type=${selectedFilter}`;
        }

        const response = await fetch(url, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Bir hata oluştu');
        }

        if (data.image_base64) {
            document.getElementById('resultImage').src = `data:image/png;base64,${data.image_base64}`;
            document.getElementById('resultSection').style.display = 'block';
            document.getElementById('resultSection').scrollIntoView({ behavior: 'smooth' });
        }
    } catch (error) {
        alert('Hata: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function removeObject() {
    const objectName = document.getElementById('objectToRemove').value.trim();
    if (!objectName) {
        alert('Lütfen kaldırılacak nesneyi yazın');
        return;
    }

    if (!currentFile) {
        alert('Lütfen önce bir fotoğraf yükleyin');
        return;
    }

    showLoading();

    try {
        const formData = new FormData();
        formData.append('file', currentFile);

        const response = await fetch(`${API_BASE}/remove-object?object_name=${encodeURIComponent(objectName)}`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Bir hata oluştu');
        }

        if (data.image_base64) {
            document.getElementById('resultImage').src = `data:image/png;base64,${data.image_base64}`;
            document.getElementById('resultSection').style.display = 'block';
            document.getElementById('resultSection').scrollIntoView({ behavior: 'smooth' });
        }
    } catch (error) {
        alert('Hata: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function addObject() {
    const objectDesc = document.getElementById('objectToAdd').value.trim();
    if (!objectDesc) {
        alert('Lütfen eklenecek nesneyi yazın');
        return;
    }

    if (!currentFile) {
        alert('Lütfen önce bir fotoğraf yükleyin');
        return;
    }

    showLoading();

    try {
        const formData = new FormData();
        formData.append('file', currentFile);

        const response = await fetch(`${API_BASE}/add-object?object_description=${encodeURIComponent(objectDesc)}`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Bir hata oluştu');
        }

        if (data.image_base64) {
            document.getElementById('resultImage').src = `data:image/png;base64,${data.image_base64}`;
            document.getElementById('resultSection').style.display = 'block';
            document.getElementById('resultSection').scrollIntoView({ behavior: 'smooth' });
        }
    } catch (error) {
        alert('Hata: ' + error.message);
    } finally {
        hideLoading();
    }
}

function downloadResult() {
    const img = document.getElementById('resultImage');
    const link = document.createElement('a');
    link.href = img.src;
    link.download = 'mamovay_edited_' + Date.now() + '.png';
    link.click();
}

function startNewEdit() {
    resetUpload();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}
