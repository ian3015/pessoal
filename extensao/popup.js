const btnVideo = document.getElementById('btn-video');
const btnAudio = document.getElementById('btn-audio');
const status = document.getElementById('status');
const loader = document.getElementById('loader');

const processDownload = async (mode) => {
    // Bloqueia botões e mostra animação
    btnVideo.disabled = true;
    btnAudio.disabled = true;
    loader.style.display = "block";
    status.innerText = "Trabalhando nisso...";

    try {
        // Captura a aba atual do YouTube
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

        const response = await fetch('http://localhost:5000/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: tab.url, mode: mode })
        });

        const data = await response.json();

        if (response.ok) {
            status.style.color = "green";
            status.innerText = "✅ " + data.mensagem;
        } else {
            throw new Error(data.detalhes || "Erro desconhecido");
        }
    } catch (error) {
        status.style.color = "red";
        status.innerText = "❌ Falha: Servidor Offline?";
        console.error(error);
    } finally {
        // Libera a interface após 3 segundos
        setTimeout(() => {
            btnVideo.disabled = false;
            btnAudio.disabled = false;
            loader.style.display = "none";
            status.style.color = "#666";
            status.innerText = "Pronto para outro!";
        }, 3000);
    }
};

btnVideo.addEventListener('click', () => processDownload('video'));
btnAudio.addEventListener('click', () => processDownload('audio'));