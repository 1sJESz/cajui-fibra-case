import { LightningElement } from 'lwc';
import { ShowToastEvent } from 'lightning/platformShowToastEvent';
import DADOS from '@salesforce/resourceUrl/kbCajuiDados';
import INDICE from '@salesforce/resourceUrl/kbCajuiIndice';
import CLIENTES1 from '@salesforce/resourceUrl/kbCajuiClientes1';
import CLIENTES2 from '@salesforce/resourceUrl/kbCajuiClientes2';
import CLIENTES3 from '@salesforce/resourceUrl/kbCajuiClientes3';
import CLIENTES4 from '@salesforce/resourceUrl/kbCajuiClientes4';
import CLIENTES5 from '@salesforce/resourceUrl/kbCajuiClientes5';
import CLIENTES6 from '@salesforce/resourceUrl/kbCajuiClientes6';
import CLIENTES7 from '@salesforce/resourceUrl/kbCajuiClientes7';
import { carrega, acha, lista, linha, cliente as abreCliente } from 'c/kbCajuiCrm';
import PLANOS from 'c/kbCajuiPlanos';
import perguntar from '@salesforce/apex/KbCajuiController.perguntar';
import salvarMelhoria from '@salesforce/apex/KbCajuiController.salvarMelhoria';
import salvarAtendimento from '@salesforce/apex/KbCajuiController.salvarAtendimento';

const DESFECHO = {
    res: 'Resolvido', os: 'Visita técnica', l2: 'Passar para o L2', l3: 'Passar para a Ouvidoria (L3)',
    sup: 'Chamar o supervisor', venda: 'Venda', pend: 'Pendente, com retorno marcado', enc: 'Encerrar o atendimento', info: 'Faça isto e continue'
};
const QUEM = { sis: 'Olhe no sistema', cli: 'Pergunte ao cliente', voce: 'Confira você' };
const TIPOS = [
    'Falta um passo', 'Passo desnecessário', 'Informação errada', 'O sistema não ajuda',
    'Depende demais de outra equipe', 'Fala ruim para o cliente', 'Prazo que não se cumpre'
];
const VAZIAS = new Set('que com para uma nao meu minha esta isso como por dos das ele ela tem mais cliente quer foi sem quero'.split(' '));
const SEM_SISTEMA = 'sistema não abriu, seguida a contingência';
const ROTULOS = { nome: 'nome', valor: 'valor', venc: 'vencimento', end: 'endereço', plano: 'plano', prot: 'protocolo', bairro: 'bairro', cob: 'valor', dobro: 'valor em dobro', orig: 'origem', plano2: 'plano escolhido', valor1: 'valor do plano atual', valor2: 'valor do plano novo', dif: 'diferença' };
const USO_VAZIO = { de: '', para: '', pes: '', usos: [] };
const partido = (t) => { const j = t.indexOf(':'); return j > 0 && j < 48 ? { k: t, forte: t.slice(0, j + 1), t: t.slice(j + 1) } : { k: t, forte: '', t }; };
const CONDUTA = new Set(['KB-088', 'KB-089']);
const ENVIOS = ['SMS', 'WhatsApp', 'E-mail', 'Mesma conversa'];
const SUB_ITEM = { juros: 'Multa ou juros', extra: 'Serviço extra', propor: 'Dias a mais' };
const ARQUIVOS = [CLIENTES1, CLIENTES2, CLIENTES3, CLIENTES4, CLIENTES5, CLIENTES6, CLIENTES7];
const MOSTRA = 30;
const milhar = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const reais = (t) => Number(t.replace(/\./g, '').replace(',', '.'));
const emReais = (n) => n.toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const simples = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const linhas = (lista) => lista.map((t, i) => ({ k: i + t, t }));

export default class KbCajui extends LightningElement {
    dados;
    falhaDados;
    base = [];
    totalBase = 0;
    indiceCasos = {};
    encontrados = [];
    totalAchados = 0;
    buscando = false;
    abrindo = false;
    clienteAberto = null;
    etapa = 1;
    canal = '';
    clienteId = '';
    buscaCliente = '';
    grupo = '';
    busca = '';
    processoId = '';
    caminho = ['a'];
    respostas = [];
    pilha = [];
    feitos = [];
    vistos = {};
    chatAberto = false;
    conversa = [];
    duvida = '';
    ocupado = false;
    melhoriaAberta = false;
    tipoMelhoria = TIPOS[0];
    textoMelhoria = '';
    voltas = 0;
    contingencias = 0;
    inicio = Date.now();
    salvo = false;
    verFaturas = false;
    item = null;
    avisado = false;
    protocoloNovo = '';
    tab = {};
    uso = USO_VAZIO;
    faltaPlano = false;

    async connectedCallback() {
        try {
            const r = await fetch(DADOS);
            if (!r.ok) {
                throw new Error('código ' + r.status);
            }
            const dados = await r.json();
            this.base = dados.cli;
            this.dados = dados;
        } catch (e) {
            this.falhaDados = 'Não foi possível abrir a base de processos (' + e.message + ').';
            return;
        }
        this.buscaClientes();
        try {
            this.totalBase = await carrega(INDICE, ARQUIVOS);
            this.indiceCasos = Object.fromEntries(this.base.map((c) => [c.cod, acha(c.cod)]));
        } catch (e) {
            this.avisa('A base de clientes não abriu. Só os casos prontos estão disponíveis. ' + this.motivo(e), 'warning');
        }
        this.buscaClientes();
    }

    renderedCallback() {
        this.template.querySelectorAll('[data-campo]').forEach((t) => {
            const valor = this[t.dataset.campo] || '';
            if (t.value !== valor) {
                t.value = valor;
            }
        });
    }

    // etapas
    get pronto() { return !!this.dados; }
    get etapa1() { return this.etapa === 1; }
    get etapa2() { return this.etapa === 2; }
    get etapa3() { return this.etapa === 3; }
    get etapa4() { return this.etapa === 4; }
    get mostraFicha() { return this.etapa > 2; }
    get classeGrade() { return this.mostraFicha ? 'grade' : ''; }
    get etapas() {
        const valores = [this.canal, this.cliente ? this.cliente.nome : 'Sem cadastro', this.nomeGrupo, ''];
        return ['Canal', 'Cliente', 'Assunto', 'Passo a passo'].map((nome, i) => ({
            n: i + 1, nome, valor: this.etapa > i + 1 ? valores[i] : '', travada: i + 1 >= this.etapa,
            classe: 'etapa' + (this.etapa === i + 1 ? ' atual' : this.etapa > i + 1 ? ' pronta' : '')
        }));
    }
    get canais() {
        const nomes = { 'Público': 'Reclame Aqui e redes', 'Órgãos': 'Órgão regulador' };
        return Object.entries(this.dados.canais).map(([id, c]) => ({ id, nome: nomes[id] || id, nota: c.d }));
    }
    get saudacao() {
        const c = this.dados.canais[this.canal];
        return linhas(this.poe(this.etapa === 3 && this.cliente?.prot ? c.abc : c.ab).split(' / '));
    }
    get cliente() { return this.clienteAberto?.id === this.clienteId ? this.clienteAberto : this.base.find((c) => c.id === this.clienteId); }
    // sem busca: os casos prontos. Com busca: casos prontos primeiro, depois a base inteira
    buscaClientes() {
        const t = simples(this.buscaCliente.trim()), n = t.replace(/\D/g, '');
        const casos = this.base.filter((c) => !t || simples(c.nome + ' ' + c.cod).includes(t) || (n.length > 2 && !/[a-z]/.test(t) && (c.tel + c.cpf).replace(/\D/g, '').includes(n)));
        const cartao = (id, c, nota) => ({ id, nome: c.nome, tel: c.tel, nota });
        const itens = casos.map((c) => cartao(c.id, c, 'Caso pronto · ' + c.bairro));
        this.totalAchados = itens.length;
        if (t.length > 2 && this.totalBase) {
            const prontos = new Set(casos.map((c) => this.indiceCasos[c.cod]));
            const daBase = lista(this.buscaCliente).filter((i) => !prontos.has(i));
            this.totalAchados += daBase.length;
            daBase.slice(0, Math.max(0, MOSTRA - itens.length)).forEach((i) => {
                const c = linha(i);
                itens.push(cartao('b' + i, c, `${c.cod} · ${c.bairroN}, ${c.cidade}${c.sit === 'Ativo' ? '' : ' · ' + c.sit}`));
            });
        }
        this.encontrados = itens;
        this.buscando = false;
    }
    trocaCliente(e) {
        this.buscaCliente = e.target.value;
        this.buscando = true;
        clearTimeout(this.espera);
        // eslint-disable-next-line @lwc/lwc/no-async-operation
        this.espera = setTimeout(() => this.buscaClientes(), 250);
    }
    get resultado() {
        const t = this.buscaCliente.trim();
        if (!t) {
            return 'Casos prontos para treinar. Para atender qualquer outro cliente, use a busca.';
        }
        if (this.buscando) {
            return 'Buscando...';
        }
        if (t.length < 3) {
            return 'Escreva pelo menos 3 letras ou números.';
        }
        if (!this.totalAchados) {
            return 'Nenhum cliente encontrado. Confira o que foi digitado.';
        }
        return this.totalAchados > this.encontrados.length
            ? `Mostrando ${this.encontrados.length} de ${milhar(this.totalAchados)}. Escreva mais do nome, ou use CPF, telefone ou código.`
            : `${this.totalAchados} encontrado${this.totalAchados > 1 ? 's' : ''}.`;
    }
    get origem() {
        return this.totalBase
            ? `Busca na base completa da Cajuí: ${milhar(this.totalBase)} clientes, entre ativos, suspensos e cancelados. Todos são fictícios.`
            : 'Abrindo a base completa de clientes...';
    }
    get ficha() {
        const c = this.cliente;
        if (!c) {
            return { nome: 'Sem cadastro', nota: 'Protocolo ' + this.protocolo + '. As falas ficam com espaços para você completar.', linhas: [] };
        }
        const l = [
            ['Telefone', 'Cadastro', c.tel], ['CPF', 'Cadastro', c.cpf], ['Endereço', 'Cadastro', c.end], ['Cidade', 'Cadastro', c.bairro],
            ['Plano', 'Cadastro', c.plano], ['Cliente desde', 'Cadastro', c.desde], ['Caixinha', 'Cadastro', c.mod]
        ];
        if (c.venc || c.sit) {
            l.push(['Contrato', 'Cadastro', { bloqueado: 'Bloqueado', nao: 'Cancelado' }[c.d.contrato] || 'Ativo']);
        }
        if (c.venc) {
            l.push(['Fatura', 'Financeiro', `R$ ${c.valor}, venceu em ${c.venc}, ${c.d.emdia === 'nao' ? 'em aberto' : 'paga'}`]);
        }
        return { nome: c.nome, nota: c.cod + ' · protocolo ' + this.protocolo, linhas: l.filter((x) => x[2]).map(([k, o, v]) => ({ k, o, v })) };
    }
    // protocolo: o do contato do cliente ou um novo, gerado ao abrir o atendimento
    get protocolo() { return this.cliente?.prot || this.protocoloNovo; }
    geraProtocolo() {
        const d = new Date(), p = (n) => String(n).padStart(2, '0');
        this.protocoloNovo = `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}${String(Math.floor(Math.random() * 1e6)).padStart(6, '0')}`;
    }

    // faturas: "mês#vencimento e pagamento#total#tipo=item=valor=ok=origem", separadas por ||
    get faturas() {
        return (this.cliente?.fat || '').split('||').filter(Boolean).map((f) => {
            const [mes, situacao, total, ...itens] = f.split('#');
            return {
                mes, situacao, total, itens: itens.map((x, i) => {
                    const [tipo, nome, valor, ok, origem] = x.split('='), k = mes + '|' + i;
                    return { k, tipo, nome, valor, ok: ok === 'ok', origem, mes, situacao, classe: 'cobranca' + (this.item?.k === k ? ' marcada' : '') };
                })
            };
        });
    }
    get temFaturas() { return this.faturas.length > 0; }
    get rotuloFaturas() { return this.verFaturas ? 'Fechar faturas' : this.faturas.length === 1 ? 'Ver a fatura' : 'Ver as ' + this.faturas.length + ' faturas'; }
    get investiga() { return this.temFaturas && this.no.s?.k === 'itens'; }
    alternaFaturas() { this.verFaturas = !this.verFaturas; }
    escolheItem(e) {
        const k = e.currentTarget.dataset.item;
        this.item = this.faturas.flatMap((f) => f.itens).find((x) => x.k === k);
        this.vistos = { ...this.vistos, [this.chave]: this.valorVisto('itens') };
    }

    // comparador de planos: a escolha vale até trocar de cliente ou recomeçar
    get planoAtual() { const c = this.cliente; return c && this.dado('contrato') !== 'nao' && PLANOS.acha(c.plano) ? c.plano : this.uso.de; }
    get comparador() {
        const modo = this.no.m;
        if (!modo) {
            return null;
        }
        const u = this.uso, novo = modo === 'novo', de = novo ? '' : this.planoAtual, a = PLANOS.acha(de), mod = this.cliente?.mod || '';
        const indicado = PLANOS.indica(u), opcoes = PLANOS.opcoes(modo, de), b = PLANOS.acha(u.para), escolhido = b && opcoes.includes(b);
        const bt = (tipo, v, texto, on) => ({ k: tipo + v, tipo, v, texto, on: String(on), classe: 'uso' + (on ? ' ligado' : '') });
        const cartao = (p, atual) => ({
            k: p.n, n: p.n, atual, valor: 'R$ ' + PLANOS.rs(p.v), envia: `Envia até ${PLANOS.up(p)} Mega`, quem: p.q, on: String(u.para === p.n),
            rotulo: atual ? 'Plano de hoje' : p === indicado ? 'Indicado para esta casa' : { mais: 'Disponível para upgrade', menos: 'Mais em conta', novo: 'Disponível' }[modo],
            dif: !atual && a ? `${p.v > a.v ? 'mais' : 'menos'} R$ ${PLANOS.rs(Math.abs(p.v - a.v))} por mês` : '',
            troca: !atual && PLANOS.troca(p, mod), classe: 'plano' + (atual ? ' hoje' : '') + (u.para === p.n ? ' escolhido' : '')
        });
        const c = escolhido && !novo ? PLANOS.compara(de, b.n, mod) : null;
        return {
            pessoas: PLANOS.PESSOAS.map((x) => bt('pes', x, x, u.pes === x)), usos: PLANOS.USOS.map((x) => bt('uso', x.k, x.n, u.usos.includes(x.k))),
            deHoje: !novo && de === u.de ? PLANOS.LISTA.map((p) => bt('de', p.n, p.n, u.de === p.n)) : null,
            pronto: novo || !!a, parecer: PLANOS.parecer(modo, de, u, mod), cartoes: [...(novo || !a ? [] : [cartao(a, true)]), ...opcoes.map((p) => cartao(p, false))],
            semOpcao: opcoes.length ? '' : modo === 'mais' ? 'Esse já é o maior plano da Cajuí. Se está lento, a causa é outra: volte e siga por "A internet está ruim".' : 'Esse já é o plano mais em conta. Não existe menor para oferecer.',
            muda: c && { titulo: `De ${de} para ${b.n}: o que muda`, colunas: [
                { k: 'mais', n: 'Melhora', classe: 'coluna melhora', l: c.mais.map(partido) }, { k: 'menos', n: 'Piora ou custa', classe: 'coluna piora', l: c.menos.map(partido) },
                { k: 'igual', n: 'Não muda', classe: 'coluna', l: c.igual.map(partido) }] },
            argumento: escolhido ? linhas(PLANOS.fala(modo, de, b.n, u, mod)) : null,
            duvidas: escolhido ? PLANOS.duvidas(modo, de, b.n, u).map(([q, x]) => ({ k: q, q: '"' + q + '"', r: x })) : []
        };
    }
    get indicadaPeloUso() {
        const a = PLANOS.acha(this.planoAtual), i = PLANOS.indica(this.uso);
        if (this.no.m === 'mais' && a && !this.uso.para && ((i && i.m <= a.m) || a.m === 1500)) {
            return 'O plano atual já atende';
        }
        return this.no.m === 'menos' && a?.m === 500 ? 'Já está no menor' : null;
    }
    marcaUso(e) {
        const { tipo, v } = e.currentTarget.dataset, u = { ...this.uso };
        if (tipo === 'uso') {
            u.usos = u.usos.includes(v) ? u.usos.filter((x) => x !== v) : [...u.usos, v];
        } else {
            u[tipo] = u[tipo] === v ? '' : v;
        }
        if (tipo === 'de') {
            u.para = '';
        }
        this.uso = u;
        this.faltaPlano = false;
        const i = PLANOS.indica(u);
        const texto = [u.pes, ...u.usos.map((k) => PLANOS.USOS.find((x) => x.k === k).n), i ? 'indicado: ' + i.n : '', u.para ? 'escolhido: ' + u.para : ''].filter(Boolean).join(', ');
        this.vistos = { ...this.vistos, [this.chave]: texto };
    }

    // tabulação
    get folhas() {
        return Object.entries(this.dados.tabu.arvore).flatMap(([setor, motivos]) => Object.entries(motivos).flatMap(([motivo, l]) => l.map((sub) => ({ sub, id: `${setor} > ${motivo} > ${sub}` }))));
    }
    get motivoSugerido() {
        const acha = (sub) => this.folhas.find((f) => f.sub === sub)?.id;
        if (!this.foraDaConduta && this.pilha.length) {
            return acha(this.acha(this.pilha[0].id).sub) || '';
        }
        return (this.processoId === 'KB-025' && acha(SUB_ITEM[this.item?.tipo] || 'Origem não encontrada')) || acha(this.processo.sub) || '';
    }
    get tabulado() {
        return { tipo: this.tab.tipo || '', motivo: this.tab.motivo || this.motivoSugerido, desfecho: this.tab.desfecho || this.no.tab || '', envio: this.tab.envio || '' };
    }
    get camposTabulacao() {
        const t = this.tabulado, tabu = this.dados.tabu;
        const campo = (k, rotulo, lista, vazio) => ({
            k, rotulo, opcoes: [...(t[k] && !vazio ? [] : [{ value: '', label: 'Escolha', sel: !t[k] }]), ...lista.map((x) => ({ value: x, label: x, sel: x === t[k] }))]
        });
        return [
            campo('tipo', 'Tipo de contato', tabu.tipo, true), campo('motivo', 'Motivo e submotivo', this.folhas.map((f) => f.id)),
            campo('desfecho', 'Tabulação', tabu.desfecho), campo('envio', `Protocolo ${this.protocolo} enviado por`, ENVIOS, true)
        ];
    }
    get dicaTabulacao() { return `O motivo e a tabulação já vêm sugeridos pelo caminho. Confira. Neste caso, o tipo mais comum é ${this.processo.tc.toLowerCase()}.`; }
    tabula(e) { this.tab = { ...this.tab, [e.target.dataset.tab]: e.target.value }; }

    get semGrupo() { return !this.grupo; }
    get nomeGrupo() { return this.dados.gr.find((g) => g.k === this.grupo)?.n || ''; }
    get tituloAssunto() { return this.grupo ? this.nomeGrupo : 'O que o cliente quer resolver?'; }
    get sugerido() { return this.cliente && this.acha(this.cliente.kb); }
    get grupos() { return this.grupo || this.busca.trim() ? [] : this.dados.gr; }
    get achados() {
        if (this.grupo) {
            return this.dados.kb.filter((a) => a.g === this.grupo);
        }
        return this.busca.trim() ? this.procura(this.busca).slice(0, 6) : [];
    }
    get nadaAchado() { return !!this.busca.trim() && !this.grupo && !this.achados.length; }

    // passo atual
    get processo() { return this.acha(this.processoId); }
    get no() { return this.processo.nos[this.caminho[this.caminho.length - 1]]; }
    get chave() { return this.processoId + '.' + this.caminho[this.caminho.length - 1]; }
    get ehPergunta() { return !!this.no.p; }
    get titulo() { return this.no.p || this.no.t; }
    get selo() { return this.ehPergunta ? QUEM[this.no.q] : DESFECHO[this.no.r]; }
    get classeSelo() { return 'selo ' + (this.no.q || this.no.r); }
    get desfecho() { return DESFECHO[this.no.r]; }
    get podeConcluir() { return !this.ehPergunta && this.no.r !== 'info'; }
    get mostraFaca() { return !this.ehPergunta; }
    get foraDaConduta() { return !CONDUTA.has(this.processoId); }
    get retomavel() { return this.no.r === 'info' && this.processoId === 'KB-088' && this.pilha.length > 0; }
    get voltaAPergunta() { return !this.retomavel && this.no.r === 'info' && !this.no.seg && this.caminho.length > 1; }
    get seguinte() { const p = this.no.seg && this.acha(this.no.seg); return p ? { id: p.id, rotulo: 'Continuar: ' + p.titulo } : null; }
    get rotuloConcluir() { return this.salvo ? 'Atendimento registrado' : 'Concluir e registrar'; }
    get concluirTravado() { return this.salvo || this.ocupado; }
    get perguntaResposta() { return this.no.q === 'cli' ? 'O que o cliente respondeu?' : 'O que você encontrou?'; }
    get escrito() { return this.canal === 'WhatsApp' || this.canal === 'Chat'; }
    get fala() {
        const t = (this.escrito && this.no.w) || this.no.f || '';
        return t ? linhas(this.poe(t.replace(/^Oi, \{nome\}! (?=.)/, '')).split(' / ')) : [];
    }
    get temFala() { return this.fala.length > 0; }
    get rotuloFala() {
        if (this.ehPergunta) {
            return this.no.q === 'sis' ? 'Diga enquanto olha' : 'Pergunte assim';
        }
        return this.escrito ? 'Diga, uma mensagem por vez' : 'Diga, com as suas palavras';
    }
    get clienteFaz() { return linhas((this.no.c || []).map((x) => this.poe(x))); }
    get temCliente() { return this.clienteFaz.length > 0; }
    get objecoes() { return (this.no.e || []).map(([q, r]) => ({ k: q, q: '"' + q + '"', r: this.poe(r) })); }
    get temObjecao() { return this.objecoes.length > 0; }
    get mostraEmail() { return this.canal === 'E-mail' && this.podeConcluir && this.temFala; }
    get email() {
        return [
            `Assunto: ${this.processo.titulo}, protocolo ${this.poe('{prot}')}`, `Olá, ${this.poe('{nome}')}!`, ...this.fala.map((x) => x.t),
            this.temCliente ? 'O que você precisa fazer:\n' + this.clienteFaz.map((x) => x.t).join('\n') : '',
            this.poe(this.dados.canais['E-mail'].fe), '[seu nome]\nCajuí Fibra'
        ].filter(Boolean).join('\n\n');
    }
    get opcoesPasso() {
        const indicada = this.no.m ? this.indicadaPeloUso : this.verificacao?.indicada;
        return (this.no.o || []).map(([texto], i) => ({ texto, i, nota: texto === indicada ? (this.no.m ? 'Pelo uso, é esta' : 'Pelo sistema, é esta') : this.no.m && !i ? this.uso.para : '', classe: 'op' + (texto === indicada ? ' indicada' : '') }));
    }
    get itens() {
        return (this.no.a || []).map((x, i) => ({ k: this.chave + i, texto: this.titulos(this.poe(x)), i, feito: !!this.feitos[i] }));
    }
    get verificacao() {
        const s = this.no.s;
        if (!s) {
            return null;
        }
        const c = this.dados.sis[s.k];
        const visto = this.vistos[this.chave];
        const fora = visto === SEM_SISTEMA;
        return {
            rotulo: 'Ver ' + c.n.toLowerCase() + ' no sistema',
            sistema: c.s,
            texto: fora ? 'Sem o sistema, faça assim: ' + c.c : visto,
            indicada: visto && !fora ? s.m[this.dado(s.k)] : null
        };
    }
    get dica() { return this.titulos(this.no.v || (this.no.s ? this.dados.sis[this.no.s.k].y : '')); }
    get historia() {
        const lista = [];
        const junta = (kb, caminho, respostas) => respostas.forEach((resposta, i) => {
            const k = kb + '.' + caminho[i];
            lista.push({ k: lista.length + k, pergunta: this.acha(kb).nos[caminho[i]].p, resposta, visto: this.vistos[k] });
        });
        this.pilha.forEach((p) => junta(p.id, p.caminho, p.resposta ? [...p.respostas, p.resposta] : p.respostas));
        junta(this.processoId, this.caminho, this.respostas);
        return lista;
    }
    get temHistoria() { return this.historia.length > 0; }
    get atalhos() {
        if (!this.etapa4) {
            return ['Qual processo eu uso neste caso?', 'Como começo a conversa?'];
        }
        return this.ehPergunta
            ? ['Por que este passo?', 'Me dá outro jeito de falar', 'O cliente não sabe responder', 'Qual opção eu marco?']
            : ['O que faço primeiro?', 'Me dá outro jeito de falar', 'O cliente não aceitou', 'Quando posso encerrar?'];
    }
    get mensagens() {
        return this.conversa.map((m, i) => ({ ...m, chave: 'm' + i, classe: m.quem === 'Atendente' ? 'msg eu' : 'msg' }));
    }
    get conversaVazia() { return !this.conversa.length; }
    get tipos() { return TIPOS.map((x) => ({ label: x, value: x, sel: x === this.tipoMelhoria })); }

    // apoio
    acha(id) { return this.dados.kb.find((a) => a.id === id); }
    dado(k) {
        if (k === 'ontgiga' && this.uso.para && this.cliente) {
            return PLANOS.troca(PLANOS.acha(this.uso.para), this.cliente.mod) ? 'nao' : 'sim';
        }
        const it = this.item;
        if (it && k === 'itens') {
            return it.tipo;
        }
        if (it && k === 'pagitem') {
            return it.situacao.includes('paga em') ? 'sim' : 'nao';
        }
        if (it && k in SUB_ITEM) {
            return it.tipo === k && it.ok ? 'sim' : 'nao';
        }
        return this.cliente ? this.cliente.d[k] : k === 'contrato' ? 'nao' : this.dados.base[k];
    }
    poe(t) {
        const c = this.cliente;
        return t.replace(/\{(\w+)\}/g, (m, k) => {
            const it = this.item;
            const doItem = it && { cob: it.valor, dobro: emReais(reais(it.valor) * 2), orig: it.nome }[k];
            const v = k === 'prot' ? this.protocolo : doItem || this.doPlano(k) || (c && (k === 'nome' ? c.p : c[k]));
            return v && v !== '0,00' && v !== 'Nenhum' ? v : '[' + (ROTULOS[k] || k) + ']';
        });
    }
    doPlano(k) {
        const a = PLANOS.acha(this.planoAtual), b = PLANOS.acha(this.uso.para);
        return {
            plano: !this.cliente && a?.n, plano2: b?.n, valor1: a && PLANOS.rs(a.v), valor2: b && PLANOS.rs(b.v), dif: a && b && PLANOS.rs(Math.abs(b.v - a.v))
        }[k];
    }
    titulos(t) {
        const pre = { na: 'em ', da: 'de ', pela: 'por ', a: '' };
        return t.replace(/(?:\b(na|da|pela|a) )?(KB-\d+)/g, (m, p, id) => {
            const a = this.acha(id);
            return a ? (p ? pre[p] : '') + '"' + a.titulo + '"' : m;
        }).replace(/"([^"]+)"(?:[,:]? \(?"?)\1"?\)?/g, '"$1"');
    }
    valorVisto(k) {
        if (k === 'ontgiga' && this.uso.para && this.cliente) {
            return `Modelo ${this.cliente.mod}: ${this.dado(k) === 'sim' ? 'aguenta' : 'não entrega'} o plano de ${this.uso.para}.`;
        }
        const it = this.item;
        if (it && k === 'itens') {
            return `${it.nome}, R$ ${it.valor}, na fatura de ${it.mes}. ${it.origem}`;
        }
        if (it && it.tipo === k) {
            return it.origem;
        }
        if (it && k === 'pagitem') {
            return `Fatura de ${it.mes}: ${it.situacao}.`;
        }
        return this.cliente?.t?.[k] || this.poe(this.dados.sis[k].v[this.dado(k)]);
    }
    procura(texto) {
        const termos = [...new Set(simples(texto).split(/[^a-z0-9]+/).filter((x) => x.length > 2 && !VAZIAS.has(x)))];
        const nota = (a) => {
            const titulo = simples(a.titulo), chaves = simples(a.chaves + ' ' + a.quando), resto = simples(JSON.stringify(a.nos));
            return termos.reduce((s, x) => {
                const y = x.length > 5 ? x.slice(0, -2) : x;
                return s + (titulo.includes(y) ? 5 : 0) + (chaves.includes(y) ? 4 : 0) + (resto.includes(y) ? 1 : 0);
            }, 0);
        };
        return this.dados.kb.map((a) => [a, nota(a)]).filter((x) => x[1] > 1).sort((x, y) => y[1] - x[1]).map((x) => x[0]);
    }

    // navegação
    troca(e) { this[e.target.dataset.campo] = e.target.value; }
    vaiEtapa(e) { this.etapa = Number(e.currentTarget.dataset.et); this.grupo = ''; }
    escolheCanal(e) { this.canal = e.currentTarget.dataset.canal; this.etapa = 2; }
    async escolheCliente(e) {
        const id = e.currentTarget.dataset.id;
        if (this.abrindo) {
            return;
        }
        if (/^b\d+$/.test(id) && this.clienteAberto?.id !== id) {
            this.abrindo = true;
            try {
                this.clienteAberto = await abreCliente(Number(id.slice(1)));
            } catch (erro) {
                this.avisa('O cadastro deste cliente não abriu. Tente de novo. ' + this.motivo(erro), 'error');
                return;
            } finally {
                this.abrindo = false;
            }
        }
        if (id !== this.clienteId) {
            this.vistos = {};
            this.conversa = [];
        }
        this.clienteId = id;
        this.item = null;
        this.uso = USO_VAZIO;
        this.verFaturas = false;
        this.geraProtocolo();
        this.grupo = this.canal === 'Público' || this.canal === 'Órgãos' ? 'recl' : '';
        this.busca = '';
        this.etapa = 3;
    }
    escolheGrupo(e) { this.grupo = e.currentTarget.dataset.g; }
    todosGrupos() { this.grupo = ''; }
    abreProcesso(e) {
        this.avisado = false;
        this.item = null;
        this.uso = USO_VAZIO;
        this.tab = {};
        this.pilha = [];
        this.vistos = {};
        this.inicio = Date.now();
        this.voltas = 0;
        this.contingencias = 0;
        this.mostra(e.currentTarget.dataset.id);
    }
    mostra(id) {
        this.processoId = id;
        this.grupo = this.processo.g;
        this.caminho = ['a'];
        this.respostas = [];
        this.feitos = [];
        this.salvo = false;
        this.etapa = 4;
    }
    segue(id, resposta) {
        this.pilha = [...this.pilha, { id: this.processoId, caminho: this.caminho, respostas: this.respostas, resposta }];
        this.mostra(id);
    }
    abreConduta(e) { this.segue(e.currentTarget.dataset.id, ''); }
    retoma() {
        const p = this.pilha[this.pilha.length - 1];
        this.pilha = this.pilha.slice(0, -1);
        this.avisado = true;
        this.processoId = p.id;
        this.grupo = this.processo.g;
        this.caminho = p.caminho;
        this.respostas = p.respostas;
        this.feitos = [];
    }
    segueProcesso() { this.segue(this.no.seg, ''); }
    responde(e) {
        const n = Number(e.currentTarget.dataset.i), [texto, destino] = this.no.o[n];
        if (this.no.m && n === 0 && !this.uso.para) {
            this.faltaPlano = true;
            return;
        }
        this.faltaPlano = false;
        if (this.acha(destino)) {
            this.segue(destino, texto);
            return;
        }
        this.respostas = [...this.respostas, texto];
        this.caminho = [...this.caminho, destino];
        this.feitos = [];
        this.salvo = false;
    }
    volta() {
        this.voltas += 1;
        this.feitos = [];
        this.salvo = false;
        if (this.caminho.length > 1) {
            this.caminho = this.caminho.slice(0, -1);
            this.respostas = this.respostas.slice(0, -1);
        } else if (this.pilha.length) {
            const p = this.pilha[this.pilha.length - 1];
            this.pilha = this.pilha.slice(0, -1);
            this.processoId = p.id;
            this.grupo = this.processo.g;
            this.caminho = p.caminho;
            this.respostas = p.respostas;
        } else {
            this.etapa = 3;
        }
    }
    recomeca() {
        this.uso = USO_VAZIO;
        const primeiro = this.pilha.length ? this.pilha[0].id : this.processoId;
        this.pilha = [];
        this.vistos = {};
        this.voltas += 1;
        this.mostra(primeiro);
    }
    novo() {
        this.etapa = 1;
        this.canal = '';
        this.clienteId = '';
        this.buscaCliente = '';
        this.buscaClientes();
        this.busca = '';
        this.grupo = '';
        this.pilha = [];
        this.vistos = {};
        this.conversa = [];
        this.salvo = false;
    }
    marca(e) {
        const f = [...this.feitos];
        f[Number(e.target.dataset.i)] = e.target.checked;
        this.feitos = f;
    }
    verifica() { this.vistos = { ...this.vistos, [this.chave]: this.valorVisto(this.no.s.k) }; }
    semSistema() { this.vistos = { ...this.vistos, [this.chave]: SEM_SISTEMA }; this.contingencias += 1; }
    async copia(e) {
        const textos = {
            argumento: () => this.comparador.argumento.map((x) => x.t).join(this.escrito ? '\n' : ' '),
            fala: () => this.fala.map((x) => x.t).join(this.escrito ? '\n' : ' '),
            cliente: () => this.clienteFaz.map((x) => x.t).join('\n'),
            email: () => this.email
        };
        const texto = textos[e.currentTarget.dataset.copia]();
        try {
            await navigator.clipboard.writeText(texto);
            this.avisa('Copiado.', 'success');
        } catch (erro) {
            this.avisa('O navegador não deixou copiar. Selecione o texto e copie.', 'warning');
        }
    }

    // registro
    get registro() {
        const a = this.processo, c = this.cliente;
        return [
            `[${a.id}] ${a.titulo}`, `Cliente: ${c ? c.nome + ', ' + c.cod : 'sem cadastro'}`, `Protocolo: ${this.protocolo}`, `Canal: ${this.canal}`,
            this.item ? `Cobrança analisada: ${this.item.nome}, R$ ${this.item.valor}, fatura de ${this.item.mes}` : '',
            this.uso.para ? `Plano escolhido: ${this.uso.para}, R$ ${this.doPlano('valor2')}${this.planoAtual ? ' (atual: ' + this.planoAtual + ')' : ''}` : '', 'Verificado:',
            ...this.historia.map((t) => `- ${t.pergunta} ${t.resposta}${t.visto ? ' (' + t.visto + ')' : ''}`),
            this.avisado ? 'Aviso de respeito: dado, e o cliente retomou a conversa' : '',
            `Conduta: ${this.no.t || ''}`,
            ...this.itens.filter((x) => x.feito).map((x) => '- ' + x.texto),
            this.no.z ? 'Prazo: ' + this.no.z : '', `Tipo de contato: ${this.tabulado.tipo}`, `Motivo: ${this.tabulado.motivo}`,
            `Desfecho: ${this.tabulado.desfecho}`, `Protocolo enviado por: ${this.tabulado.envio}`
        ].filter(Boolean).join('\n');
    }
    async conclui() {
        const falta = this.itens.filter((x) => !x.feito).length;
        if (falta) {
            this.avisa('Falta marcar ' + falta + (falta > 1 ? ' itens' : ' item') + ' em "Faça".', 'warning');
            return;
        }
        const t = this.tabulado;
        const vazio = !t.tipo ? 'Escolha o tipo de contato.' : !t.motivo ? 'Escolha o motivo.' : !t.desfecho ? 'Escolha a tabulação.' : !t.envio ? 'Envie o protocolo ao cliente e diga por onde.' : '';
        if (vazio) {
            this.avisa(vazio, 'warning');
            return;
        }
        this.ocupado = true;
        try {
            await salvarAtendimento({ atendimento: {
                sobjectType: 'Atendimento_KB__c', Processo__c: this.processo.id + ' ' + this.processo.titulo, Canal__c: this.canal,
                Desfecho__c: this.desfecho, Tabulacao__c: t.desfecho, Tipo_contato__c: t.tipo, Motivo__c: t.motivo,
                Protocolo__c: this.protocolo, Protocolo_enviado__c: t.envio, Cliente__c: this.cliente ? `${this.cliente.nome}, ${this.cliente.cod}` : 'Sem cadastro', Duracao_seg__c: Math.round((Date.now() - this.inicio) / 1000),
                Passos__c: this.historia.length + 1, Voltas__c: this.voltas, Contingencias__c: this.contingencias, Registro__c: this.registro
            } });
            this.salvo = true;
            this.avisa('Atendimento registrado.', 'success');
        } catch (e) {
            this.avisa(this.motivo(e), 'error');
        } finally {
            this.ocupado = false;
        }
    }

    // ajuda com IA
    alternaChat() { this.chatAberto = !this.chatAberto; }
    resumo(a) {
        const nos = Object.values(a.nos).map((n) => n.p
            ? `Pergunta: ${n.p} ${n.v || ''}${n.s ? ` [consultar ${this.dados.sis[n.s.k].s}. Sem sistema: ${this.dados.sis[n.s.k].c}]` : ''} ${n.o.map(([t, d]) => t + ' -> ' + (this.acha(d) ? 'seguir ' + d : a.nos[d].p || a.nos[d].t)).join('; ')}`
            : `Conduta: ${n.t}: ${n.a.join('; ')}${n.c ? ' Cliente faz: ' + n.c.join('; ') : ''}${n.z ? ' Prazo: ' + n.z : ''}${n.tab ? ' Tabular: ' + n.tab : ''}${n.seg ? ' Seguir ' + n.seg : ''}`);
        return `${a.id} ${a.titulo} (${a.setor}, ${a.nivel}). Usar quando: ${a.quando}. Falha crítica: ${a.critica}. Concluir só quando: ${a.fim}.\n${nos.join('\n')}`;
    }
    contexto(duvida) {
        const c = this.cliente;
        const outros = this.procura(duvida + ' ' + (!this.etapa4 && c ? c.relato : '')).filter((a) => !this.etapa4 || a.id !== this.processoId).slice(0, 3);
        const passo = this.etapa4 ? [
            'PROCESSO ABERTO:\n' + this.resumo(this.processo),
            ...(this.processo.g === 'plano' ? [PLANOS.ia('', this.planoAtual, this.uso.para, this.uso, this.cliente?.mod)] : []),
            'PASSO ATUAL: ' + this.titulo + (this.ehPergunta ? ' Opções: ' + this.no.o.map((x) => x[0]).join(' | ') : ' Itens: ' + this.no.a.join('; ')),
            'Fala sugerida: ' + (this.fala.map((x) => x.t).join(' ') || 'nenhuma'),
            'Verificação deste passo: ' + (this.vistos[this.chave] || (this.no.s ? 'ainda não feita' : 'não há')),
            'JÁ RESPONDIDO: ' + (this.historia.map((t) => t.pergunta + ' ' + t.resposta).join(' / ') || 'nada')
        ] : ['O atendente ainda não abriu um processo.'];
        return [
            ...passo,
            'CANAL: ' + (this.canal ? this.canal + '. ' + this.dados.canais[this.canal].j : 'não escolhido'),
            c ? `CLIENTE FICTÍCIO: ${c.p}, ${c.bairro}, plano ${c.plano}. Relato: ${c.relato}` : 'CLIENTE: sem cadastro',
            'OUTROS PROCESSOS PROVÁVEIS:\n' + ([...outros, ...[...CONDUTA].filter((id) => !(this.etapa4 && id === this.processoId) && !outros.some((a) => a.id === id)).map((id) => this.acha(id))].map((a) => this.resumo(a)).join('\n\n') || 'nenhum'),
            'LISTA DE PROCESSOS: ' + this.dados.kb.map((a) => a.id + ' ' + a.titulo).join('; ')
        ].join('\n\n');
    }
    usaAtalho(e) { this.pergunta(e.currentTarget.dataset.texto); }
    enviaDuvida() { this.pergunta(this.duvida); }
    async pergunta(texto) {
        const duvida = (texto || '').trim();
        if (!duvida || this.ocupado) {
            return;
        }
        this.ocupado = true;
        const historico = this.conversa.slice(-6).map((m) => m.quem + ': ' + m.texto).join('\n');
        this.conversa = [...this.conversa, { quem: 'Atendente', texto: duvida }];
        this.duvida = '';
        let resposta;
        try {
            resposta = await perguntar({ contexto: this.contexto(duvida), historico, duvida });
        } catch (e) {
            resposta = this.motivo(e) + (this.etapa4 && this.temFala ? ' Enquanto isso, diga: ' + this.fala.map((x) => x.t).join(' ') : ' Enquanto isso, siga a tela.');
        }
        this.conversa = [...this.conversa, { quem: 'Caju', texto: this.titulos(resposta) }];
        this.ocupado = false;
    }

    // melhorias
    abreMelhoria() { this.melhoriaAberta = true; }
    fechaMelhoria() { this.melhoriaAberta = false; }
    trocaTipo(e) { this.tipoMelhoria = e.target.value; }
    async enviaMelhoria() {
        if (!this.textoMelhoria.trim()) {
            this.avisa('Conte o que acontece neste passo.', 'warning');
            return;
        }
        this.ocupado = true;
        try {
            await salvarMelhoria({ melhoria: {
                sobjectType: 'Melhoria_KB__c', Processo__c: this.processo.id + ' ' + this.processo.titulo, Passo__c: this.titulo,
                Tipo__c: this.tipoMelhoria, Canal__c: this.canal, Descricao__c: this.textoMelhoria
            } });
            this.textoMelhoria = '';
            this.melhoriaAberta = false;
            this.avisa('Melhoria enviada para a Qualidade.', 'success');
        } catch (e) {
            this.avisa(this.motivo(e), 'error');
        } finally {
            this.ocupado = false;
        }
    }

    motivo(e) { return e?.body?.message || e?.message || 'Algo deu errado. Tente de novo.'; }
    avisa(message, variant) { this.dispatchEvent(new ShowToastEvent({ title: 'KB Cajuí', message, variant })); }
}
