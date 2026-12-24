const chat = document.getElementById('zap-chat');
const input = document.getElementById('zap-input');
const typing = document.getElementById('zap-typing');
const alertBox = document.getElementById('zap-alerta-final');

let estadoAtual = 'inicio';

const cerebroBot = {
    'inicio': {
        msg: "Olá! Aqui é do escritório do Dr. Carlos. Falo com o(a) autor(a) do processo?",
        proximo: function(resposta) {
            const texto = resposta.toLowerCase();
            if (texto.includes('não') || texto.includes('nao') || texto.includes('quem')) {
                return 'parente';
            } else if (texto.includes('qual') || texto.includes('processo')) {
                return 'duvida_processo';
            }
            return 'noticia_boa';
        }
    },
    'parente': {
        msg: "Ah, entendo! Por favor, repasse esse recado urgente para o autor: o juiz acabou de assinar o alvará! A causa foi ganha no valor de R$ 85.000,00! 🎉",
        proximo: function() { return 'taxa_liberacao'; }
    },
    'duvida_processo': {
        msg: "O processo que estava aguardando liberação final. Tenho uma excelente notícia: o juiz acabou de assinar! A causa foi ganha no valor de R$ 85.000,00! 🎉",
        proximo: function() { return 'taxa_liberacao'; }
    },
    'noticia_boa': {
        msg: "Excelente notícia! 🎉 O juiz acabou de assinar o seu alvará. A causa foi ganha no valor de R$ 85.000,00!",
        proximo: function() { return 'taxa_liberacao'; }
    },
    'taxa_liberacao': {
        msg: "Para o dinheiro cair na sua conta hoje até as 16h, o Tribunal exige apenas o pagamento da guia de custas finais de liberação. Ficou em R$ 1.250,00.",
        proximo: function(resposta) {
            const texto = resposta.toLowerCase();
            if (texto.includes('desconta') || texto.includes('tira') || texto.includes('abate')) {
                return 'pressao_desconto';
            } else if (texto.includes('golpe') || texto.includes('policia') || texto.includes('fraude')) {
                return 'pressao_golpe';
            }
            return 'envia_pix';
        }
    },
    'pressao_desconto': {
        msg: "Infelizmente o sistema do Tribunal não permite descontar do valor do alvará, pois é uma guia federal. Se não for paga hoje, o processo volta pro fim da fila e demora meses. Posso mandar a chave PIX do cartório para não perdermos o prazo?",
        proximo: function() { return 'fim'; }
    },
    'pressao_golpe': {
        msg: "Senhor(a), somos um escritório sério, se ofender nosso trabalho vou devolver o processo pro arquivo. A liberação é oficial. Vai querer a chave PIX do cartório para receber os 85 mil hoje ou vai deixar pra lá?",
        proximo: function() { return 'fim'; }
    },
    'envia_pix': {
        msg: "Posso te enviar a chave PIX do cartório para adiantarmos isso e eu já te mandar o comprovante de transferência do Tribunal?",
        proximo: function() { return 'fim'; }
    },
    'fim': {
        msg: "",
        proximo: function() { return 'fim'; }
    }
};

setTimeout(() => acionarBot(), 1000);

function adicionarMensagem(texto, tipo) {
    const div = document.createElement('div');
    div.className = `msg ${tipo}`;
    div.textContent = texto;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

function mostrarDigitando(tempo, callback) {
    typing.style.display = 'block';
    document.getElementById('zap-status').innerText = 'digitando...';
    setTimeout(() => {
        typing.style.display = 'none';
        document.getElementById('zap-status').innerText = 'online';
        callback();
    }, tempo);
}

function acionarBot() {
    const logicaAtual = cerebroBot[estadoAtual];
    if (estadoAtual !== 'fim') {
        mostrarDigitando(1500 + Math.random() * 1500, () => {
            adicionarMensagem(logicaAtual.msg, 'msg-bot');
        });
    } else {
        setTimeout(() => {
            document.querySelector('.zap-footer').style.display = 'none';
            alertBox.style.display = 'block';
        }, 1000);
    }
}

function enviarMensagem() {
    const texto = input.value.trim();
    if (texto === "") return;
    adicionarMensagem(texto, 'msg-user');
    input.value = '';
    estadoAtual = cerebroBot[estadoAtual].proximo(texto);
    acionarBot();
}

input.addEventListener("keypress", function(event) {
    if (event.key === "Enter") {
        event.preventDefault();
        enviarMensagem();
    }
});

function reiniciarZap() {
    chat.innerHTML = '';
    alertBox.style.display = 'none';
    document.querySelector('.zap-footer').style.display = 'flex';
    estadoAtual = 'inicio';
    setTimeout(() => acionarBot(), 1000);
}
