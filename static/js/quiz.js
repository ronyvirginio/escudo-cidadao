const perguntas = [
    {
        canal: "📞 Ligação — Falsa Segurança Bancária",
        cenario: "[Ligação 1] 'Olá, aqui é da segurança do seu banco. Identificamos uma compra suspeita de R$ 4.500,00. Para cancelar, confirme sua senha ou instale nosso app de proteção.'",
        opcoes: [
            "A) Confirma a senha rapidamente.",
            "B) Instala o aplicativo recomendado.",
            "C) Mantém a calma, desliga e entra em contato com canais oficiais do seu banco.",
            "D) Realiza os comandos do atendente, como digitar certos scripts."
        ],
        correta: 2,
        feedbackCorreto: "✅ CORRETO! O banco nunca pede senha ou instalação de app por telefone.",
        feedbackIncorreto: "❌ ERRO CRÍTICO! Você deu acesso ao golpista."
    },
    {
        canal: "📞 Ligação — Clonagem de WhatsApp",
        cenario: "[Ligação 2] 'Boa tarde, falo do WhatsApp. Sua conta foi clonada. Para resolver, vou enviar um código de 6 dígitos por SMS. Me informe o código.'",
        opcoes: [
            "A) Informa o código para recuperar a conta.",
            "B) Pergunta o nome do atendente antes e em seguida envia o código.",
            "C) Pede pro atendente ligar de outro número.",
            "D) Desliga e não envia o código."
        ],
        correta: 3,
        feedbackCorreto: "✅ EXATO! Esse código é a chave de acesso. Nunca compartilhe.",
        feedbackIncorreto: "❌ FALHOU! Você acabou de entregar seu WhatsApp para o golpista."
    },
    {
        canal: "📞 Ligação — URA e Acesso Remoto",
        cenario: "[Ligação 3] Voz robótica: 'Compra aprovada de R$ 5.900,00. Digite 1 para confirmar ou 2 para cancelar com nossa central.' Ao digitar 2, um atendente pede para você instalar o aplicativo 'AnyDesk' no celular para que ele possa bloquear a fraude.",
        opcoes: [
            "A) Instala o aplicativo imediatamente, pois o cancelamento precisa ser rápido e a gravação parecia oficial.",
            "B) Pede o número de protocolo ao atendente para ter uma segurança formal e depois instala o app.",
            "C) Desliga a chamada imediatamente e entra em contato com a instituição responsável pelo cartão de crédito para verificar a validade.",
            "D) Recusa o aplicativo, mas aceita fazer um 'PIX de validação' que o atendente prometeu devolver em dobro."
        ],
        correta: 2,
        feedbackCorreto: "✅ PERFEITO! Esse é o golpe da Falsa Central. Bancos NUNCA pedem para instalar aplicativos de suporte remoto. Ligar para o número oficial é a melhor defesa.",
        feedbackIncorreto: "❌ ERRO CRÍTICO! O AnyDesk dá controle total do seu aparelho ao golpista. Ele vai acessar o banco e esvaziar sua conta enquanto você assiste a tela se mexer sozinha."
    },
    {
        canal: "💬 Mensagem — Falso Familiar",
        cenario: "[Situação 4] 'Mãe/Pai, sou eu. Meu celular quebrou, estou usando esse número provisório. Preciso de um PIX urgente para pagar o conserto.'",
        opcoes: [
            "A) Faz o PIX rapidamente.",
            "B) Pede para mandar um áudio.",
            "C) Não se desespera, não faz o PIX e busca entrar em contato direto com seu filho.",
            "D) Pede para ele mandar foto do celular quebrado."
        ],
        correta: 2,
        feedbackCorreto: "✅ MUITO BEM! Sempre confirme por chamada de vídeo ou ligando para o número antigo.",
        feedbackIncorreto: "❌ CUIDADO! Golpistas usam fotos roubadas e até áudios clonados. Ligue para o número antigo!"
    },
    {
        canal: "💬 WhatsApp — Link Malicioso (Controle do Celular)",
        cenario: "[Mensagem no WhatsApp] Você recebe uma mensagem urgente com um link encurtado: 'Saiu uma intimação/comprovante no seu nome! Clique aqui para visualizar o arquivo'. Ao abrir, o site pede para baixar um aplicativo fora da loja oficial (.APK) e ativar a permissão de 'Acessibilidade' do celular.",
        opcoes: [
            "A) Baixa o arquivo e ativa a permissão rapidamente para descobrir do que se trata.",
            "B) Clica no link para ver o documento, confiando que o celular vai bloquear se houver vírus.",
            "C) Não clica no link, nunca instala aplicativos fora da loja oficial (.APK) nem concede permissão de 'Acessibilidade', e bloqueia o remetente.",
            "D) Encaminha o link para um amigo abrir primeiro no celular dele para testar se é seguro."
        ],
        correta: 2,
        feedbackCorreto: "✅ EXCELENTE! Arquivos externos (.APK) combinados com permissão de 'Acessibilidade' instalam vírus de controle remoto (Trojans), permitindo que o golpista opere seu celular à distância e esvazie contas bancárias.",
        feedbackIncorreto: "❌ PERIGO EXTREMO! Esse link instala um malware que entrega o controle total do seu aparelho ao criminoso — ele consegue ler senhas, códigos SMS e fazer transações mesmo com a tela apagada."
    },
    {
        canal: "📹 Chamada de Vídeo — Falso Juiz",
        cenario: "[Chamada de Vídeo] Um homem de terno, com brasão da Justiça ao fundo, faz uma videochamada apresentando-se como 'Juiz' ou 'Diretor de Secretaria do Tribunal'. Ele cita dados reais de um processo seu, anuncia que um valor foi liberado e pede para você compartilhar a tela e fazer operações no aplicativo do seu banco para 'vincular o alvará'.",
        opcoes: [
            "A) Compartilha a tela e abre o banco, pois viu o rosto dele, o brasão oficial e ele sabia os dados do processo.",
            "B) Pede para ele mostrar a carteira funcional na câmera e, caso mostre, segue as instruções no aplicativo bancário.",
            "C) Encerra a videochamada na hora: juízes jamais ligam por vídeo para orientar operações em aplicativos bancários ou pedir compartilhamento de tela. Confirma tudo diretamente com seu advogado ou no fórum.",
            "D) Abre o banco sem compartilhar a tela, mas executa os comandos que ele ditar para não perder o prazo judicial."
        ],
        correta: 2,
        feedbackCorreto: "✅ PERFEITO! Golpistas usam cenários falsos, dados públicos de processos e até inteligência artificial (deepfake) para impor autoridade. Nenhum juiz ou tribunal liga por vídeo para mandar você mexer no app do banco.",
        feedbackIncorreto: "❌ CAIU NA ARMADILHA! O 'falso juiz' usa intimidação e o compartilhamento de tela para capturar seus dados, induzir você a contratar empréstimos ou realizar um PIX disfarçado de 'validação de alvará'."
    },
    {
        canal: "🎧 Central de Atendimento — Passo a Passo Guiado",
        cenario: "[Ligação da Falsa Central] Um suposto atendente diz que sua conta será bloqueada hoje se você não atualizar o 'módulo de segurança'. Ele começa a te guiar no celular passo a passo: 'Abra o app do banco, clique em Pagamentos, depois em PIX, digite esse código de protocolo no campo de valor e confirme com sua biometria'.",
        opcoes: [
            "A) Segue o passo a passo calmamente, pois o atendente usa termos técnicos e garantiu que é apenas um código de cancelamento.",
            "B) Faz o procedimento quase todo e só pergunta no final por que apareceu o nome de outra pessoa na tela.",
            "C) Interrompe e desliga imediatamente: o suposto 'código de protocolo' digitado na tela de PIX ou pagamento é, na verdade, uma transferência real. Nunca siga comandos 'clique aqui, clique ali' por telefone.",
            "D) Pede para o atendente mandar esse passo a passo escrito no WhatsApp para você fazer depois com calma."
        ],
        correta: 2,
        feedbackCorreto: "✅ MANDOU MUITO BEM! Essa é a Engenharia Social Guiada: o golpista te conduz com comandos rápidos ('clique aqui, clique ali') para que você mesmo aprove um PIX, pague um boleto ou contrate um empréstimo com sua própria biometria.",
        feedbackIncorreto: "❌ ERRO CRÍTICO! Nenhuma central legítima guia o cliente passo a passo dentro do app do banco para digitar 'códigos' em telas de pagamento ou PIX. Você acabou de autorizar a saída do seu próprio dinheiro!"
    }
];

let atual = 0;
let acertos = 0;
let pontos = 0;
let sequencia = 0;
let maiorSequencia = 0;

const etapaAtiva = document.getElementById("quiz-etapa-ativa");
const telaResultado = document.getElementById("quiz-resultado-final");
const canalBadge = document.getElementById("quiz-canal-badge");
const perguntaTexto = document.getElementById("pergunta-texto");
const botoesContainer = document.getElementById("botoes-opcoes");
const feedbackContainer = document.getElementById("feedback-container");
const btnProximo = document.getElementById("btn-proximo");
const progressoTexto = document.getElementById("quiz-progresso-texto");
const barraProgresso = document.getElementById("quiz-barra");
const xpDisplay = document.getElementById("quiz-xp");
const streakDisplay = document.getElementById("quiz-streak");

function atualizarPlacar() {
    xpDisplay.innerText = `⭐ ${pontos} XP`;
    streakDisplay.innerText = `🔥 Sequência: ${sequencia}`;
}

function carregarPergunta() {
    feedbackContainer.classList.add("d-none");
    btnProximo.classList.add("d-none");

    progressoTexto.innerText = `Situação ${atual + 1} de ${perguntas.length}`;
    barraProgresso.style.width = `${((atual + 1) / perguntas.length) * 100}%`;

    canalBadge.innerText = perguntas[atual].canal;
    perguntaTexto.innerText = perguntas[atual].cenario;
    botoesContainer.innerHTML = "";

    perguntas[atual].opcoes.forEach((opcao, index) => {
        const btn = document.createElement("button");
        btn.className = "btn quiz-option-btn";
        btn.innerText = opcao;
        btn.onclick = () => verificarResposta(index, btn);
        botoesContainer.appendChild(btn);
    });

    atualizarPlacar();
}

function verificarResposta(index, botaoClicado) {
    const indiceCorreto = perguntas[atual].correta;
    const acertou = index === indiceCorreto;

    feedbackContainer.classList.remove("d-none", "alert", "alert-success", "alert-danger");

    if (acertou) {
        acertos++;
        sequencia++;
        if (sequencia > maiorSequencia) maiorSequencia = sequencia;

        const bonus = sequencia >= 2 ? 25 : 0;
        const ganho = 100 + bonus;
        pontos += ganho;

        botaoClicado.classList.add("border-success", "bg-success", "bg-opacity-25");
        feedbackContainer.classList.add("alert", "alert-success");
        feedbackContainer.innerHTML = `
            <strong>${perguntas[atual].feedbackCorreto}</strong>
            <div class="small mt-2 opacity-75">⭐ +${ganho} XP ${bonus > 0 ? "(inclui +25 XP de bônus de sequência!)" : ""}</div>
        `;
    } else {
        sequencia = 0;
        botaoClicado.classList.add("border-danger", "bg-danger", "bg-opacity-25");
        botoesContainer.children[indiceCorreto].classList.add("border-success");

        feedbackContainer.classList.add("alert", "alert-danger");
        feedbackContainer.innerHTML = `<strong>${perguntas[atual].feedbackIncorreto}</strong>`;
    }

    atualizarPlacar();

    Array.from(botoesContainer.children).forEach(btn => btn.disabled = true);

    if (atual < perguntas.length - 1) {
        btnProximo.innerText = "Próxima Situação ➔";
    } else {
        btnProximo.innerText = "🏆 Ver Meu Resultado Final";
    }
    btnProximo.classList.remove("d-none");
}

function avancarQuiz() {
    if (atual < perguntas.length - 1) {
        atual++;
        carregarPergunta();
    } else {
        mostrarResultadoFinal();
    }
}

function mostrarResultadoFinal() {
    etapaAtiva.classList.add("d-none");
    telaResultado.classList.remove("d-none");

    barraProgresso.style.width = "100%";
    barraProgresso.classList.remove("bg-info");
    barraProgresso.classList.add("bg-success");
    progressoTexto.innerText = "Treinamento Concluído";

    document.getElementById("res-acertos").innerText = `${acertos}/${perguntas.length}`;
    document.getElementById("res-xp").innerText = pontos;
    document.getElementById("res-sequencia").innerText = maiorSequencia;

    const icone = document.getElementById("resultado-icone");
    const patente = document.getElementById("resultado-patente");
    const titulo = document.getElementById("resultado-titulo");
    const mensagem = document.getElementById("resultado-mensagem");

    if (acertos === perguntas.length) {
        icone.innerText = "🏆";
        patente.innerText = "ESCUDO BLINDADO — NÍVEL MÁXIMO";
        titulo.innerText = "Defesa Impecável contra Engenharia Social!";
        mensagem.innerText = "Você neutralizou todas as 7 tentativas de golpe sem cair na pressão psicológica. Compartilhe o Escudo Digital Cidadão com amigos e familiares para ajudá-los a se proteger também.";
    } else if (acertos >= 5) {
        icone.innerText = "🛡️";
        patente.innerText = "SENTINELA DIGITAL";
        titulo.innerText = "Ótimo Reflexo Preventivo!";
        mensagem.innerText = "Você escapou da maioria das armadilhas, mas ainda houve pontos de atenção. Vale refazer o treinamento e baixar a cartilha gratuita para fechar qualquer brecha.";
    } else if (acertos >= 3) {
        icone.innerText = "⚠️";
        patente.innerText = "ALERTA AMARELO";
        titulo.innerText = "Atenção Redobrada Necessária";
        mensagem.innerText = "Os criminosos exploram urgência, medo e figuras de autoridade para confundir até pessoas atentas. Revise as orientações, baixe nossa cartilha e teste novamente até gabaritar.";
    } else {
        icone.innerText = "🚨";
        patente.innerText = "RISCO CRÍTICO";
        titulo.innerText = "Você Precisa Reforçar sua Blindagem";
        mensagem.innerText = "Que bom que esse teste aconteceu em um ambiente seguro! Os golpes simulados aqui são os mais aplicados hoje no Brasil. Baixe nossa cartilha gratuita e refaça o simulador agora mesmo.";
    }
}

function reiniciarQuiz() {
    atual = 0;
    acertos = 0;
    pontos = 0;
    sequencia = 0;
    maiorSequencia = 0;

    telaResultado.classList.add("d-none");
    etapaAtiva.classList.remove("d-none");
    barraProgresso.classList.remove("bg-success");
    barraProgresso.classList.add("bg-info");

    carregarPergunta();
}

function irParaCartilha() {
    const tabCartilha = document.getElementById("cartilha-tab");
    if (tabCartilha) {
        tabCartilha.click();
        window.scrollTo({ top: 0, behavior: "smooth" });
    }
}

carregarPergunta();
