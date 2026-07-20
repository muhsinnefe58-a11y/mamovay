const API_BASE = window.location.origin + '/api';

let currentFile = null;

document.addEventListener('DOMContentLoaded', () => {
    initDragAndDrop();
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
        document.getElementById('promptSection').style.display = 'block';
        document.getElementById('promptInput').focus();
    };
    reader.readAsDataURL(file);
}

function resetUpload() {
    currentFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('dropZone').style.display = 'block';
    document.getElementById('previewSection').style.display = 'none';
    document.getElementById('promptSection').style.display = 'none';
    document.getElementById('resultSection').style.display = 'none';
}

function setPrompt(text) {
    document.getElementById('promptInput').value = text;
    document.getElementById('promptInput').focus();
}

function showLoading() {
    document.getElementById('loadingOverlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingOverlay').style.display = 'none';
}

async function generateImage() {
    const prompt = document.getElementById('promptInput').value.trim();

    if (!prompt) {
        alert('Lütfen ne yapmamı istediğinizi yazın');
        return;
    }

    if (!currentFile) {
        alert('Lütfen önce bir fotoğraf yükleyin');
        return;
    }

    showLoading();
    document.getElementById('sendBtn').disabled = true;

    try {
        const formData = new FormData();
        formData.append('file', currentFile);
        formData.append('prompt', prompt);

        const response = await fetch(`${API_BASE}/generate`, {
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
        document.getElementById('sendBtn').disabled = false;
    }
}

function downloadResult() {
    const img = document.getElementById('resultImage');
    const link = document.createElement('a');
    link.href = img.src;
    link.download = 'mamovay_' + Date.now() + '.png';
    link.click();
}

function startNewEdit() {
    resetUpload();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

document.getElementById('promptInput').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        generateImage();
    }
});
