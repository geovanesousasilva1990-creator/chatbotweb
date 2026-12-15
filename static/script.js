function enviar() {
    const mensagem = document.getElementById("mensagem").value.trim();
    const botao = document.getElementById("enviar");
    
    if (mensagem === "" || botao.disabled) return;

    const texto = mensagem.toLowerCase();
    if (texto === "silencio" || texto === "silêncio" || texto === "quieto" || texto === "calado") {
        vozAtivada = false;
        const botaoSom = document.getElementById("som");
        if (botaoSom) {
            botaoSom.textContent = "🔇\nOff";
            botaoSom.title = "Ativar voz";
        }
        if ("speechSynthesis" in window) {
            window.speechSynthesis.cancel();
            finalizarFala();
            adicionarMensagem("Silêncio ativado. A voz foi desligada.", "bot");
        }
        document.getElementById("mensagem").value = "";
        return;
    }
    
    // Exibir mensagem do usuário
    adicionarMensagem(mensagem, "usuario");
    document.getElementById("mensagem").value = "";
    botao.disabled = true;
    mostrarDigitando();
    
    // Enviar para o servidor
    fetch("/chat", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ mensagem: mensagem })
    })
    .then(async response => {
        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
            throw new Error(data.erro || "O servidor não conseguiu processar a pergunta.");
        }
        return data;
    })
    .then(data => {
        removerDigitando();
        adicionarMensagem(data.resposta, "bot", mensagem, data.destaque);
    })
    .catch(error => {
        removerDigitando();
        adicionarMensagem("Não consegui responder agora. Verifique sua conexão e tente novamente.", "bot");
        console.error("Erro:", error);
    })
    .finally(() => {
        botao.disabled = false;
        document.getElementById("mensagem").focus();
    });
}

function abrirBiblioteca() {
    fetch("/devocionais")
        .then(response => response.json())
        .then(data => {
            const livrosPdf = data.devocionais.filter(item => item.link);
            adicionarMensagem("Biblioteca de PDFs: escolha um livro para abrir.", "bot");
            const conversa = document.getElementById("conversa");
            let categoriaAtual = "";
            livrosPdf.forEach(item => {
                if (item.categoria !== categoriaAtual) {
                    categoriaAtual = item.categoria;
                    const categoria = document.createElement("h3");
                    categoria.className = "categoria-biblioteca";
                    categoria.textContent = categoriaAtual;
                    conversa.appendChild(categoria);
                }
                const linha = document.createElement("div");
                linha.className = "item-biblioteca";
                const titulo = document.createElement("span");
                titulo.textContent = item.titulo;
                const ler = document.createElement("button");
                ler.type = "button";
                ler.textContent = item.link ? "Abrir PDF" : "Ler";
                ler.title = `Ler ${item.titulo}`;
                ler.onclick = () => {
                    if (item.link) {
                        window.open(item.link, "_blank", "noopener");
                        return;
                    }
                    adicionarMensagem(item.leitura, "bot");
                };
                linha.append(titulo, ler);
                conversa.appendChild(linha);
            });
            if (livrosPdf.length === 0) {
                adicionarMensagem("Nenhum livro em PDF está disponível no momento.", "bot");
            }
            conversa.scrollTop = conversa.scrollHeight;
        })
        .catch(() => adicionarMensagem("Não consegui abrir a biblioteca agora. Tente novamente.", "bot"));
}

function abrirHinos() {
    const conversa = document.getElementById("conversa");
    adicionarMensagem("Harpa Cristã — sugestões de hinos:", "bot");

    const hinos = [
        { nome: "Maranata", tema: "esperança" },
        { nome: "Jesus me Ama", tema: "amor de Deus" },
        { nome: "Sonda-me, Senhor", tema: "oração" },
        { nome: "Louvor ao Rei", tema: "adoração" },
        { nome: "Já Está no Coração", tema: "fé" }
    ];

    hinos.forEach(hino => {
        const linha = document.createElement("div");
        linha.className = "item-biblioteca";

        const titulo = document.createElement("span");
        titulo.textContent = `${hino.nome} (${hino.tema})`;

        const ler = document.createElement("button");
        ler.type = "button";
        ler.textContent = "Ouvir";
        ler.title = `Abrir ${hino.nome}`;
        ler.onclick = () => adicionarMensagem(`Harpa Cristã — ${hino.nome}\n\nTema: ${hino.tema}\n\nSugestão: use esse hino em adoração, louvor ou oração pessoal.`, "bot");

        linha.append(titulo, ler);
        conversa.appendChild(linha);
    });

    conversa.scrollTop = conversa.scrollHeight;
}

function gerarSermao() {
    const tema = window.prompt("Qual tema do sermão você deseja?", "fé");
    if (!tema || !tema.trim()) return;

    const botao = document.getElementById("sermao");
    if (botao) botao.disabled = true;
    mostrarDigitando();

    fetch("/sermao", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tema: tema.trim() })
    })
    .then(async response => {
        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
            throw new Error(data.erro || "Não foi possível gerar o sermão.");
        }
        return data;
    })
    .then(data => {
        removerDigitando();
        adicionarMensagem(data.sermao, "bot", `gerar sermão sobre ${tema.trim()}`);
    })
    .catch(error => {
        removerDigitando();
        adicionarMensagem("Não consegui gerar o sermão agora. Tente novamente mais tarde.", "bot");
        console.error("Erro ao gerar sermão:", error);
    })
    .finally(() => {
        if (botao) botao.disabled = false;
        document.getElementById("mensagem").focus();
    });
}

function mostrarDigitando() {
    const conversa = document.getElementById("conversa");
    const div = document.createElement("div");
    div.id = "digitando";
    div.className = "mensagem bot";
    div.setAttribute("aria-label", "O chatbot está digitando");
    div.innerHTML = '<span class="texto digitando"><i></i><i></i><i></i></span>';
    conversa.appendChild(div);
    conversa.scrollTop = conversa.scrollHeight;
}

function removerDigitando() {
    const indicador = document.getElementById("digitando");
    if (indicador) indicador.remove();
}

function adicionarMensagem(texto, tipo, pergunta = "", destaque = null) {
    const conversa = document.getElementById("conversa");
    
    const div = document.createElement("div");
    div.className = "mensagem " + tipo;
    
    const span = document.createElement("span");
    span.className = "texto";
    if (destaque && destaque.referencia && destaque.texto) {
        const titulo = document.createElement("strong");
        titulo.className = "referencia-biblica";
        titulo.textContent = destaque.referencia;

        const versiculo = document.createElement("span");
        versiculo.className = "texto-versiculo";
        versiculo.textContent = `“${destaque.texto}”`;

        span.classList.add("texto-com-versiculo");
        span.append(titulo, versiculo);
    } else {
        span.textContent = texto;
    }
    
    div.appendChild(span);

    if (tipo === "bot") {
        const ouvir = document.createElement("button");
        ouvir.className = "ouvir";
        ouvir.type = "button";
        ouvir.textContent = "Ouvir";
        ouvir.title = "Ouvir resposta";
        ouvir.onclick = () => alternarVoz(texto, ouvir);
        div.appendChild(ouvir);

        if (pergunta) {
            const feedback = document.createElement("button");
            feedback.className = "feedback";
            feedback.type = "button";
            feedback.textContent = "Ajudou";
            feedback.onclick = () => registrarFeedback(pergunta, feedback);
            div.appendChild(feedback);
        }

        setTimeout(() => {
            if (vozAtivada && "speechSynthesis" in window && !botaoFalando) {
                const resposta = texto;
                alternarVoz(resposta, ouvir);
            }
        }, 300);
    }

    conversa.appendChild(div);
    
    // Scroll para o final
    conversa.scrollTop = conversa.scrollHeight;
}

let botaoFalando = null;
let filaDeFala = [];
let indiceDaFala = 0;
let vozAtivada = true;

function alternarSom() {
    vozAtivada = !vozAtivada;
    const botaoSom = document.getElementById("som");
    if (!botaoSom) return;

    botaoSom.textContent = vozAtivada ? "🔊\nA" : "🔇\nOff";
    botaoSom.title = vozAtivada ? "Desativar voz" : "Ativar voz";

    if (!vozAtivada && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
        finalizarFala();
    }
}

function textoParaVoz(texto) {
    return texto
        .replace(/[📖🎤🙏✝️💪📚💝]/g, "")
        .replace(/[*_`#>]/g, "")
        .replace(/\b(1|2|3)\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])/g, "$1 ")
        .replace(/\bJoão\s+(\d+)/gi, "João capítulo $1")
        .replace(/\bSalmos\s+(\d+)/gi, "Salmos capítulo $1")
        .replace(/\b(\d+):(\d+)\b/g, "capítulo $1 versículo $2")
        .replace(/\([^)]*\)/g, "")
        .replace(/\s+/g, " ")
        .trim();
}

function vozBrasileira() {
    const vozes = window.speechSynthesis.getVoices();

    const vozesBrasileiras = vozes.filter(voz =>
        voz.lang.toLowerCase().startsWith("pt-br") || voz.lang.toLowerCase().startsWith("pt")
    );

    const padroesFemininos = [
        "zira", "samantha", "sofia", "sophia", "julia", "júlia", "maria",
        "female", "feminina", "mulher", "victoria", "vitoria", "clara",
        "fernanda", "helena", "alice", "beatriz", "marina", "natalia", "natália",
        "gabriela", "ana", "patricia", "patrícia", "renata", "isabela", "camila"
    ];

    const vozesFemininas = vozesBrasileiras.filter(voz => {
        const nome = voz.name.toLowerCase();
        return padroesFemininos.some(padrao => nome.includes(padrao));
    });

    const vozExata = vozesFemininas.find(voz => {
        const nome = voz.name.toLowerCase();
        return nome.includes("zira")
            || nome.includes("samantha")
            || nome.includes("sofia")
            || nome.includes("julia")
            || nome.includes("female")
            || nome.includes("feminina")
            || nome.includes("maria");
    });

    if (vozExata) return vozExata;

    const preferidas = [
        "Microsoft Zira",
        "Zira",
        "Microsoft Samantha",
        "Samantha",
        "Microsoft Sofia",
        "Sofia",
        "Microsoft Júlia",
        "Júlia",
        "Microsoft Maria",
        "Maria",
        "Microsoft Helena",
        "Helena",
        "Microsoft Clara",
        "Clara"
    ];

    const vozPreferida = vozesFemininas.find(voz => {
        const nome = voz.name.toLowerCase();
        return preferidas.some(p => nome.includes(p.toLowerCase()));
    });

    if (vozPreferida) return vozPreferida;

    const vozGenericaFeminina = vozes.find(voz => {
        const nome = voz.name.toLowerCase();
        return /female|feminina|woman|mulher/i.test(nome) || /zira|samantha|sofia|julia|maria/i.test(nome);
    });

    return vozGenericaFeminina || vozesFemininas[0] || vozesBrasileiras[0] || vozes[0] || null;
}

function atualizarBotaoDeFala(botao, falando) {
    botao.textContent = falando ? "Parar" : "Ouvir";
    botao.classList.toggle("falando", falando);
}

function finalizarFala() {
    if (botaoFalando) atualizarBotaoDeFala(botaoFalando, false);
    botaoFalando = null;
    filaDeFala = [];
    indiceDaFala = 0;
}

function falarProximoTrecho(voz, botao) {
    if (indiceDaFala >= filaDeFala.length || botaoFalando !== botao) {
        finalizarFala();
        return;
    }

    const trecho = filaDeFala[indiceDaFala];
    const fala = new SpeechSynthesisUtterance(trecho);
    fala.lang = "pt-BR";
    fala.rate = 0.62;
    fala.pitch = 0.9;
    fala.volume = 1;
    fala.voice = voz || null;

    if (trecho.length > 140) {
        fala.rate = 0.58;
        fala.pitch = 0.88;
    }

    fala.onend = () => {
        indiceDaFala += 1;
        if (indiceDaFala < filaDeFala.length) {
            const pausa = setTimeout(() => {
                falarProximoTrecho(voz, botao);
            }, 420);
            if (botaoFalando !== botao) {
                clearTimeout(pausa);
            }
            return;
        }
        finalizarFala();
    };
    fala.onerror = finalizarFala;
    window.speechSynthesis.speak(fala);
}

function alternarVoz(texto, botao) {
    if (!("speechSynthesis" in window)) return;

    if (botaoFalando === botao) {
        window.speechSynthesis.cancel();
        finalizarFala();
        return;
    }

    window.speechSynthesis.cancel();
    if (botaoFalando) {
        atualizarBotaoDeFala(botaoFalando, false);
    }

    const textoLimpo = textoParaVoz(texto);
    filaDeFala = textoLimpo.match(/[^.!?]+[.!?]+|[^.!?]+$/g) || [textoLimpo];
    filaDeFala = filaDeFala.map(trecho => trecho.trim()).filter(Boolean);
    indiceDaFala = 0;
    botaoFalando = botao;
    atualizarBotaoDeFala(botao, true);

    const iniciar = () => falarProximoTrecho(vozBrasileira(), botao);
    if (window.speechSynthesis.getVoices().length) {
        iniciar();
    } else {
        window.speechSynthesis.onvoiceschanged = iniciar;
    }
}

function ouvirPergunta() {
    const Reconhecimento = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Reconhecimento) {
        adicionarMensagem("Seu navegador não oferece reconhecimento de voz. Você ainda pode digitar sua pergunta.", "bot");
        return;
    }

    const reconhecimento = new Reconhecimento();
    reconhecimento.lang = "pt-BR";
    reconhecimento.interimResults = false;
    reconhecimento.maxAlternatives = 1;
    reconhecimento.onresult = evento => {
        document.getElementById("mensagem").value = evento.results[0][0].transcript;
        enviar();
    };
    reconhecimento.onerror = () => {
        adicionarMensagem("Não consegui ouvir. Verifique a permissão do microfone e tente novamente.", "bot");
    };
    reconhecimento.start();
}

function registrarFeedback(pergunta, botao) {
    fetch("/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pergunta: pergunta })
    })
    .then(async response => {
        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
            throw new Error(data.erro || "Não foi possível registrar o feedback.");
        }
        return data;
    })
    .then(data => {
        botao.textContent = data.ok ? "Aprendido" : "Obrigado";
        botao.disabled = true;
    })
    .catch(error => console.error("Erro no feedback:", error));
}

// Permitir enviar com Enter
document.addEventListener("DOMContentLoaded", function() {
    const input = document.getElementById("mensagem");
    if ("speechSynthesis" in window) {
        window.speechSynthesis.getVoices();
        window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
    }
    input.addEventListener("keypress", function(event) {
        if (event.key === "Enter") {
            enviar();
        }
    });
});
