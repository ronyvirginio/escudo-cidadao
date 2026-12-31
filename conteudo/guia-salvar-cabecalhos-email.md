Title: Guia Prático: como salvar cabeçalhos de e-mail (.eml), sua importância e protocolos envolvidos
Description: Aprenda a baixar o e-mail original com todos os cabeçalhos técnicos para preservar provas em investigações, identificar falsificações (spoofing) e entender os protocolos SMTP, SPF, DKIM e DMARC.
Category: Guia Prático
Date: 2026-12-30
ReadTime: 6 min

## Por que o cabeçalho do e-mail é tão importante?

Um print da tela ou o encaminhamento comum de um e-mail **perde os dados técnicos originais**. Qualquer pessoa mal-intencionada pode forjar o campo "De:" (*From*) para fazer uma mensagem parecer enviada por um banco, tribunal ou órgão público.

O **cabeçalho completo** (também chamado de *email header* ou fonte original) funciona como a "ficha de rastreamento" da mensagem: ele registra o caminho real percorrido pelos servidores na internet, o **endereço IP de origem**, a **data e hora exatas com fuso horário** e o resultado das verificações criptográficas de autenticidade. Em investigações de crimes digitais e na preservação da cadeia de custódia, o arquivo original (geralmente em formato **`.eml`**) é a principal prova técnica para distinguir um e-mail legítimo de uma fraude.

## Os principais protocolos e campos envolvidos

Ao abrir um cabeçalho técnico, alguns padrões e protocolos ajudam a validar se o remetente é verdadeiro ou forjado:

* **SMTP (*Simple Mail Transfer Protocol*):** É o protocolo responsável por enviar e rotear o e-mail de um servidor para outro. Cada servidor por onde a mensagem passa adiciona uma linha **`Received:`** no topo do cabeçalho, criando a rota da entrega (lida de **baixo para cima** — o último bloco `Received:` geralmente aponta para o servidor/IP mais próximo da origem real).
* **SPF (*Sender Policy Framework*):** Verifica se o **IP do servidor** que enviou a mensagem tem autorização oficial do domínio remetente (listada no DNS). Um resultado `spf=fail` ou `spf=softfail` indica que o servidor não estava autorizado a enviar e-mails em nome daquela empresa.
* **DKIM (*DomainKeys Identified Mail*):** Funciona como uma **assinatura digital criptográfica** inserida no cabeçalho. Ela garante que o conteúdo e os anexos não foram alterados no caminho e confirma o domínio responsável pelo envio (`dkim=pass` ou `dkim=fail`).
* **DMARC (*Domain-based Message Authentication, Reporting & Conformance*):** Reúne as checagens de SPF e DKIM e define o que o provedor deve fazer quando um e-mail falha na autenticação (liberar, mandar para spam ou rejeitar).
* **Message-ID e Return-Path:** O `Message-ID` é o identificador único da mensagem gerado pelo servidor de saída, enquanto o `Return-Path` mostra o endereço real de retorno de erros — frequentemente diferente do nome exibido na caixa de entrada em tentativas de phishing.

> **Nota técnica:** Em provedores modernos (como Gmail e Outlook), o IP que aparece nos cabeçalhos costuma ser o do servidor de envio da plataforma — e não necessariamente o IP residencial de quem escreveu a mensagem —, mas ainda assim é essencial para rastreamento e requisição formal de logs ao provedor.

## Como salvar o e-mail original com cabeçalhos (passo a passo)

Faça o procedimento **pelo computador (navegador)** sempre que possível, pois aplicativos de celular costumam ocultar os cabeçalhos completos.

### No Gmail
1. Abra o e-mail suspeito.
2. No canto superior direito da mensagem (ao lado do botão *Responder*), clique nos **três pontos (`⋮`)**.
3. Clique em **"Mostrar original"**.
4. Na nova aba, você verá o resumo de **SPF, DKIM e DMARC** e o texto completo do cabeçalho.
5. Clique em **"Fazer download do original"** para salvar o arquivo **`.eml`** completo no computador (ou em *"Copiar para a área de transferência"* para colar em um arquivo `.txt`).

### No Outlook (Web / Outlook.com)
1. Abra o e-mail suspeito.
2. No canto superior direito da mensagem, clique nos **três pontos (`...`)**.
3. Vá em **Exibir → Exibir origem da mensagem** (em algumas versões: *Ver detalhes da mensagem*).
4. Selecione todo o texto exibido, copie e salve em um arquivo de texto (`.txt`). No Outlook para computador, você também pode ir em **Arquivo → Salvar como** e escolher o formato **`.msg`** ou **`.eml`**.

### No Yahoo Mail e Webmails (Roundcube / Thunderbird)
* **Yahoo Mail:** Abra a mensagem, clique nos **três pontos (`...`) → Ver mensagem bruta**, copie todo o conteúdo e salve em `.txt`.
* **Thunderbird:** Abra o e-mail, pressione **`Ctrl + U`** para ver o código-fonte completo ou vá em **Arquivo → Salvar como → Arquivo** (salva direto em **`.eml`**).

## O que fazer depois de salvar o arquivo

* **Não altere nem reencaminhe como texto simples:** Guarde o arquivo `.eml` original intacto (você pode compactá-lo em `.zip` para envio seguro).
* **Analise o IP de origem:** Se encontrar um IP público suspeito na linha `Received:` mais antiga, você pode checar o provedor (ISP), país e se trata de VPN/datacenter usando o nosso [Analisador de Endereço IP](/ferramentas/ip).
* **Em caso de prejuízo financeiro:** Junte o arquivo `.eml` aos comprovantes e siga o [Protocolo de Emergência](/fui-vitima).
