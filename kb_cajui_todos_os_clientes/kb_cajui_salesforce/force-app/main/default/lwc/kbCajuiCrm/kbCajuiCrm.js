// Lê a base completa de clientes da Cajuí, compactada nos arquivos estáticos kbCajuiIndice e kbCajuiClientes1 a 7.
// O índice traz nome, código, telefone e CPF de todos. A ficha inteira vem do arquivo da parte do cliente.
// Dados sintéticos. Desenvolvido por 1sJESz

const B36 = (x) => parseInt(x, 36),
    p2 = (x) => String(x).padStart(2, '0');
const D26 = Date.UTC(2026, 0, 1),
    D21 = Date.UTC(2021, 0, 1),
    DIA = 864e5,
    FIM = 333;
const br = (d) => {
    const x = new Date(D26 + d * DIA);
    return p2(x.getUTCDate()) + '/' + p2(x.getUTCMonth() + 1) + '/' + x.getUTCFullYear();
};
const deIso = (s) => Math.round((Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) - D26) / DIA),
    real = (v) => Number(v).toFixed(2).replace('.', ','),
    iso = (s) => (s ? s.split('-').reverse().join('/') : '');
const sem = (s) =>
    s
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .toLowerCase();
const VCHIP = [0, 29.9, 39.9, 49.9, 79.9];
let X = null,
    W = 22,
    urls = [];
const partes = {};
// situação padrão quando a base não tem o dado
const D0 = {
    itens: 'plano',
    juros: 'sim',
    extra: 'sim',
    propor: 'sim',
    pagitem: 'nao',
    dif: 'igual',
    contrato: 'nao',
    queda: 'nao',
    area: 'dentro',
    prev: 'sem',
    prevv: 'nao',
    manut: 'nao',
    ont: 'online',
    sinal: 'ok',
    sessao: 'sim',
    quedas: 'nada',
    regiao: 'nao',
    os30: 'nao',
    os3: 'nao',
    vx: 'nao',
    tec: 'livre',
    ausente: 'nao',
    inst: 'nao',
    chipst: 'nao',
    chipsusp: 'nao',
    chipac: 'nao',
    fatura: 'nao',
    pag: 'nao',
    aviso: 'nao',
    conf: 'nao',
    contest: 'nao',
    etapa: 'avisado',
    credito: 'nao',
    dup: 'nao',
    emdia: 'sim',
    neg: 'devida',
    devol: 'nao',
    cobertura: 'sim',
    cad: 'doc',
    ontgiga: 'sim',
    entrega: 'sim',
    nmp: 'livre',
    agenda: 'sim',
    fid: 'nao',
    pausa: 'nao',
    prot: 'sem'
};
// 1. leitura
const cod = (i) => 'CLI' + String(B36(X.idx.substr(i * W, 4))).padStart(6, '0');
const sub = (i, a, n) => X.idx.substr(i * W + a, n);
function cpf(n) {
    const b = (n * 5915587277 + 318264097) % 1e9,
        d = String(b).padStart(9, '0');
    let r = 0,
        s = 0;
    for (let i = 0; i < 9; i++) {
        r += d[i] * (10 - i);
        s += d[i] * (11 - i);
    }
    r = ((r * 10) % 11) % 10;
    s = (((s + r * 2) * 10) % 11) % 10;
    return `${d.slice(0, 3)}.${d.slice(3, 6)}.${d.slice(6)}-${(r + 1) % 10}${(s + 1) % 10}`;
}
export function linha(i) {
    const L = X.L,
        ci = L.cid[B36(sub(i, 12, 1))].split('|'),
        pl = L.pla[B36(sub(i, 13, 1))].split('|'),
        f = String((i * 7368787 + 1234567) % 1e7).padStart(7, '0'),
        pri = L.pri[B36(sub(i, 4, 2))],
        s2 = L.so2[B36(sub(i, 10, 2))];
    return {
        i,
        cod: cod(i),
        nome: [pri, L.mei[B36(sub(i, 6, 2))], L.so1[B36(sub(i, 8, 2))], s2].join(' '),
        p: pri,
        cidade: ci[0],
        uf: ci[1],
        plano: pl[0],
        vplano: +pl[1],
        mod: L.ont[B36(sub(i, 14, 1))],
        sit: L.sit[B36(sub(i, 15, 1))],
        hum: W > 21 ? +sub(i, 21, 1) : 0,
        bairroN: L.bai[B36(sub(i, 16, 2))],
        ativ: B36(sub(i, 18, 3)) - Math.round((D26 - D21) / DIA),
        cpf: cpf(i),
        tel: `(${L.ddd[ci[0]]}) 90${f.slice(0, 3)}-${f.slice(3)}`,
        email: sem(pri) + '.' + sem(s2) + (i + 1) + '@example.com'
    };
}
const fatia = (s, n) => {
    const o = [];
    for (let i = 0; i < s.length; i += n) o.push(s.substr(i, n));
    return o;
};
function ficha(i, txt) {
    const c = linha(i),
        L = X.L,
        [f, first, F, C, O, V, Q] = txt.split('~'),
        [nasc, end, cep, venc, forma, fid, nmp, canc, mcanc, inst] = f.split('|');
    Object.assign(c, {
        nasc: iso(nasc),
        end,
        cep,
        dvenc: +venc,
        forma: L.for[B36(forma)],
        fid: deIso(fid),
        nmp,
        canc: canc ? deIso(canc) : null,
        mcanc,
        inst
    });
    c.fat = fatia(F, 6).map((x, j) => {
        const m = B36(x[0]),
            y = m < 2 ? 2025 : 2026,
            mm = m < 2 ? m + 11 : m - 1,
            due = Math.round((Date.UTC(y, mm - 1, c.dvenc) - D26) / DIA),
            o = B36(x.substr(1, 2)),
            g = B36(x[4]);
        return {
            id: 'FT' + String(+first + j).padStart(7, '0'),
            mes: p2(mm) + '/' + y,
            due,
            pago: o === 1295 ? null : due + o - 20,
            forma: L.for[B36(x[3])],
            dup: !!(g & 1),
            neg: !!(g & 2),
            des: !!(g & 4),
            chip: VCHIP[B36(x[5])],
            valor: c.vplano + VCHIP[B36(x[5])]
        };
    });
    c.at = fatia(C, 29)
        .map((x) => {
            const d = B36(x.substr(0, 2)),
                h = B36(x.substr(2, 3)),
                s = L.sub[B36(x.substr(6, 2))].split('|'),
                g = B36(x[21]),
                os = B36(x.substr(22, 4)),
                dt = new Date(D26 + d * DIA);
            return {
                id: 'AT' + String(B36(x.substr(13, 4))).padStart(7, '0'),
                d,
                h,
                hora: p2(Math.floor(h / 60)) + ':' + p2(h % 60),
                canal: L.can[B36(x[5])],
                setor: s[0],
                motivo: s[1],
                sub: s[2],
                tab: L.tab[B36(x[8])],
                nivel: L.niv[B36(x[9])],
                ag: L.age[B36(x.substr(10, 2))],
                csat: B36(x[12]),
                prot: `${dt.getUTCFullYear()}${p2(dt.getUTCMonth() + 1)}${p2(dt.getUTCDate())}${String(B36(x.substr(17, 4))).padStart(6, '0')}`,
                massa: !!(g & 1),
                fcr: !!(g & 2),
                ret: !!(g & 4),
                r24: !!(g & 8),
                ativo: !!(g & 16) && /ativo/.test(s[2]),
                os: os ? 'OS' + String(os).padStart(6, '0') : '',
                tma: B36(x.substr(26, 3))
            };
        })
        .sort((a, b) => b.d - a.d || b.h - a.h);
    c.os = fatia(O, 16)
        .map((x) => {
            const g = B36(x[15]),
                q = B36(x.substr(9, 2));
            return {
                id: 'OS' + String(B36(x.substr(0, 4))).padStart(6, '0'),
                tipo: L.ost[B36(x[4])],
                ab: B36(x.substr(5, 2)),
                ag: B36(x.substr(7, 2)),
                ex: q === 1295 ? null : q,
                res: L.osr[B36(x[11])],
                causa: L.osc[B36(x[12])],
                tec: L.tec[B36(x.substr(13, 2))],
                prazo: !!(g & 1),
                rein: !!(g & 2)
            };
        })
        .sort((a, b) => b.ab - a.ab);
    c.chip = null;
    if (V) {
        const [id, dv, cv, pm, vm, ac, da, dc, mo] = V.split(',');
        c.chip = {
            id,
            dv: deIso(dv),
            canal: cv,
            plano: pm,
            valor: +vm,
            aceite: ac,
            ativ: da ? deIso(da) : null,
            cont: dc ? deIso(dc) : null,
            motivo: mo
        };
    }
    c.nps = Q.split(';')
        .filter(Boolean)
        .map((x) => {
            const [d, n, m] = x.split(',');
            return { d: deIso(d), n: +n, m };
        });
    itens(c);
    return c;
}
// 1b. o que compõe cada fatura. Plano e chip vêm da base; multa e juros, do atraso real da fatura anterior;
// crédito, da queda de rede ligada ao contato; dias a mais, da data de instalação. Serviço extra é sorteado com semente fixa
const MULTA = 0.02,
    JUROS = 0.01,
    EMISSAO = 12,
    EXTRA = [
        ['Antivírus Cajuí, 3 aparelhos', 9.9],
        ['Clube de livros e cursos', 6.9]
    ],
    VIA = ['Telefone', 'WhatsApp', 'Técnico na instalação', 'Site'];
const sr = (n, k) => {
        let x = Math.imul(n ^ Math.imul(k + 1, 0x9e3779b1), 0x85ebca6b);
        x ^= x >>> 13;
        x = Math.imul(x, 0xc2b2ae35);
        x ^= x >>> 16;
        return (x >>> 0) / 4294967296;
    },
    cent = (v) => Math.round(v * 100) / 100;
function itens(c) {
    const i = c.i;
    c.extra = null;
    if (sr(i, 950) < 0.08) {
        const e = EXTRA[sr(i, 951) < 0.6 ? 0 : 1],
            a = c.ativ + 1,
            z = Math.min(FIM - 20, c.canc ?? FIM);
        if (z > a)
            c.extra = {
                nome: e[0],
                valor: e[1],
                desde: Math.max(a, Math.round(z - (z - a) * sr(i, 952) * 0.9)),
                via: VIA[Math.floor(sr(i, 953) * 4)],
                aceite: sr(i, 954) < 0.85
            };
    }
    c.fat.forEach((f, j) => {
        f.itens = [{ t: 'plano', n: 'Internet ' + c.plano, v: c.vplano }];
        if (f.chip) f.itens.push({ t: 'chip', n: 'Chip ' + (c.chip ? c.chip.plano : 'Cajuí Móvel'), v: f.chip });
        if (c.extra && f.due - EMISSAO >= c.extra.desde) f.itens.push({ t: 'extra', n: c.extra.nome, v: c.extra.valor });
        f.base = cent(f.itens.reduce((x, y) => x + y.v, 0));
        const dias = f.due - c.ativ - 30;
        if (!j && dias > 0 && dias <= 30)
            f.itens.push({ t: 'propor', n: `Dias a mais na primeira fatura (${dias})`, v: cent((c.vplano / 30) * dias), dias });
    });
    const poe = (d, o) => {
        const f = c.fat.find((x) => x.due - EMISSAO >= d);
        if (f) f.itens.push(o);
    };
    c.fat.forEach((f) => {
        if (f.pago === null) return;
        const a = f.pago - f.due,
            erro = a <= 0 && sr(+f.id.slice(2), 955) < 0.004,
            d = erro ? 3 : a;
        if (d <= 0) return;
        const q = { de: f.id, dias: d, erro };
        poe(f.pago, { t: 'encargo', n: `Multa de 2% da fatura de ${f.mes}`, v: cent(f.base * MULTA), ...q });
        const u = cent(((f.base * JUROS) / 30) * d);
        if (u >= 0.01) poe(f.pago, { t: 'encargo', n: `Juros de ${d} dia${d > 1 ? 's' : ''} da fatura de ${f.mes}`, v: u, ...q });
    });
    const jafoi = new Set();
    c.at.forEach((a) => {
        if (!a.massa) return;
        const m = a.d * 1440 + a.h,
            e = X.ev.find((e) => {
                const [x, y] = hms(e[3]),
                    [z, w] = hms(e[4]);
                return e[1] === c.cidade && x * 1440 + y <= m && m <= z * 1440 + w;
            });
        if (!e || jafoi.has(e[0])) return;
        jafoi.add(e[0]);
        const [x, y] = hms(e[3]),
            [z, w] = hms(e[4]),
            h = (z * 1440 + w - x * 1440 - y) / 60,
            v = cent((c.vplano / 720) * h);
        if (v > 0) poe(z, { t: 'credito', n: `Desconto pela queda de ${br(x)}`, v: -v, ev: e[0], h });
    });
    c.fat.forEach((f) => (f.valor = cent(f.itens.reduce((x, y) => x + y.v, 0))));
}
// de onde veio cada item, em uma frase. ok: true certo, false errado
export function origem(c, f, it) {
    if (it.t === 'plano') return { ok: true, x: `Mensalidade do contrato CT${c.cod.slice(3)}, ativo desde ${br(c.ativ)}.` };
    if (it.t === 'chip') {
        const v = c.chip;
        return v
            ? {
                  ok: v.aceite === 'S',
                  x: `Venda ${v.id}, de ${br(v.dv)}, por ${v.canal}. ${v.aceite === 'S' ? 'Tem aceite gravado.' : 'Sem aceite gravado.'}`
              }
            : { ok: false, x: 'Nenhuma venda de chip encontrada.' };
    }
    if (it.t === 'extra')
        return {
            ok: c.extra.aceite,
            x: `Incluído em ${br(c.extra.desde)}, por ${c.extra.via}. ${c.extra.aceite ? 'Tem aceite do cliente.' : 'Sem aceite do cliente.'}`
        };
    if (it.t === 'encargo') {
        const a = c.fat.find((x) => x.id === it.de);
        return it.erro
            ? { ok: false, x: `A fatura ${a.id} venceu em ${br(a.due)} e foi paga em ${br(a.pago)}, no prazo. A baixa do banco só entrou depois.` }
            : {
                  ok: true,
                  x: `A fatura ${a.id} venceu em ${br(a.due)} e foi paga em ${br(a.pago)}, com ${it.dias} dia${it.dias > 1 ? 's' : ''} de atraso.`
              };
    }
    if (it.t === 'propor')
        return { ok: true, x: `Instalação em ${br(c.ativ)} e primeiro vencimento em ${br(f.due)}. São ${it.dias} dias além de um mês.` };
    return { ok: true, x: `Evento ${it.ev}: ${it.h.toFixed(1).replace('.', ',')} horas sem internet. O desconto é automático.` };
}
const lin = (f) => f.itens.map((x) => `${x.n}: ${x.v < 0 ? '-' : ''}R$ ${real(Math.abs(x.v))}`).join('. ');
// põe em foco a cobrança que o cliente não reconhece
function foca(k, f, it) {
    const c = k,
        T = k.caso ? k.caso.d : FIM,
        o = origem(c, f, it),
        nada = (q, x) => {
            k.d[q] = 'nao';
            k.t[q] = x;
        };
    k.item = { f, it, o };
    k.cob = real(it.v);
    k.dobro = real(it.v * 2);
    k.orig = it.n;
    k.d.itens = { plano: 'plano', chip: 'chip', extra: 'extra', encargo: 'juros', propor: 'propor', credito: 'plano' }[it.t];
    k.t.itens = `${it.n}, R$ ${real(it.v)}, na fatura ${f.id} (${f.mes}). ${o.x}`;
    nada('juros', 'Nenhuma multa ou juros nesta cobrança.');
    nada('extra', 'Nenhum serviço extra nesta cobrança.');
    nada('propor', 'Nenhum dia a mais nesta cobrança.');
    const q = { encargo: 'juros', extra: 'extra', propor: 'propor' }[it.t];
    if (q) {
        k.d[q] = o.ok ? 'sim' : 'nao';
        k.t[q] = o.x;
    }
    const pg = f.pago !== null && f.pago <= T && !(k.faturaAberta && k.faturaAberta.id === f.id);
    k.d.pagitem = pg ? 'sim' : 'nao';
    k.t.pagitem = pg ? `Fatura ${f.id} paga em ${br(f.pago)}, por ${f.forma}.` : `Fatura ${f.id} ainda não foi paga.`;
    return k;
}
// cada arquivo guarda X.T clientes, um por linha. Só é baixado quando alguém daquela parte é aberto
async function baixa(url) {
    const r = await fetch(url);
    if (!r.ok) {
        throw new Error('código ' + r.status);
    }
    return r;
}
export async function carrega(indice, arquivos) {
    X = await (await baixa(indice + '/idx.json')).json();
    W = X.idx.length / X.n;
    urls = arquivos;
    return X.n;
}
export async function abre(i) {
    const h = Math.floor(i / X.T);
    if (!partes[h]) {
        partes[h] = baixa(urls[Math.floor(h / POR_ARQUIVO)] + '/p' + p2(h) + '.txt')
            .then((r) => r.text())
            .then((t) => t.split('\n'));
    }
    try {
        return ficha(i, (await partes[h])[i % X.T]);
    } catch (e) {
        delete partes[h];
        throw e;
    }
}
export const acha = (c) => {
    for (let i = 0; i < X.n; i++) if (cod(i) === c) return i;
    return -1;
};
export function lista(t, f = {}) {
    const q = sem(t.trim()),
        n = q.replace(/\D/g, ''),
        w = q.split(/\s+/).filter(Boolean),
        letra = /[a-z]/.test(q.replace(/^cli\d*$/, '')),
        L = X.L,
        o = [];
    const cid = f.cidade ? String(L.cid.findIndex((x) => x.split('|')[0] === f.cidade).toString(36)) : '',
        pl = f.plano ? L.pla.findIndex((x) => x.split('|')[0] === f.plano).toString(36) : '',
        si = f.sit ? L.sit.indexOf(f.sit).toString(36) : '';
    for (let i = 0; i < X.n; i++) {
        const k = i * W,
            I = X.idx;
        if (
            (f.hum && I[k + 21] !== f.hum) ||
            (cid && I[k + 12] !== cid) ||
            (pl && I[k + 13] !== pl) ||
            (si && I[k + 15] !== si) ||
            (f.fora && L.sit[B36(I[k + 15])] === 'Cancelado')
        )
            continue;
        if (letra) {
            const nm = N(i);
            if (!w.every((x) => nm.includes(' ' + x))) continue;
        } else if (n) {
            if (n.length < 3) continue;
            if (
                !cod(i).includes(n) &&
                !cpf(i).replace(/\D/g, '').startsWith(n) &&
                !(L.ddd[L.cid[B36(I[k + 12])].split('|')[0]] + '90' + String((i * 7368787 + 1234567) % 1e7).padStart(7, '0')).includes(n)
            )
                continue;
        }
        o.push(i);
    }
    return o;
}
let NL;
const N = (i) => {
    NL = NL || Object.fromEntries(['pri', 'mei', 'so1', 'so2'].map((k) => [k, X.L[k].map((x) => ' ' + sem(x))]));
    return NL.pri[B36(sub(i, 4, 2))] + NL.mei[B36(sub(i, 6, 2))] + NL.so1[B36(sub(i, 8, 2))] + NL.so2[B36(sub(i, 10, 2))];
};
// 2. do histórico para a KB. Tudo é visto na data e hora do contato
const S2K = {
    'Sem sinal após queda de energia': ['KB-018', 'Faltou luz aqui. A energia voltou, mas a internet não.'],
    'Trocar senha do Wi-Fi': ['KB-070', 'Queria trocar a senha do meu Wi-Fi.'],
    'Velocidade abaixo do contratado': ['KB-012', 'A internet está bem mais lenta do que eu contratei.'],
    'Configurar roteador': ['KB-077', 'Comprei um roteador e não consigo configurar.'],
    'Wi-Fi fraco em alguns cômodos': ['KB-013', 'No quarto o Wi-Fi quase não pega.'],
    'Roteador não liga': ['KB-018', 'A caixinha apagou e não liga mais.'],
    'Dispositivo não conecta': ['KB-071', 'Só a minha TV não conecta na internet.'],
    'Cabo ou fibra rompida': ['KB-016', 'Acho que o cabo da rua arrebentou, fiquei sem internet.'],
    'ONT com luz vermelha (LOS)': ['KB-010', 'Minha internet parou e a caixinha está com uma luz vermelha.'],
    'Oscilação à noite': ['KB-012', 'De noite a internet fica muito lenta.'],
    'Queda geral na região': ['KB-010', 'Estou sem internet, e os vizinhos também.'],
    'Contato ativo de renovação': ['KB-043', '(Ligação feita pela Cajuí para renovar a fidelidade)'],
    '2ª via da fatura': ['KB-020', 'Preciso da segunda via da fatura.'],
    'Cliente novo': ['KB-030', 'Quero contratar a internet de vocês.'],
    'Desbloqueio por 3 dias': ['KB-022', 'Cortaram a minha internet. Atrasei a conta, dá para liberar?'],
    'Parcelar fatura atrasada': ['KB-023', 'Estou com a conta atrasada. Dá para dividir?'],
    'Código PIX/boleto': ['KB-086', 'Me manda o código para pagar, por favor?'],
    'Pagou e continua bloqueado': ['KB-021', 'Já paguei a fatura e continuo sem internet.'],
    'Aumentar velocidade': ['KB-032', 'Quero uma internet mais rápida.'],
    'Pagamento em duplicidade': ['KB-029', 'Paguei a mesma fatura duas vezes.'],
    'Segunda negociação': ['KB-023', 'Não consegui pagar o combinado. Dá para negociar de novo?'],
    'Fatura não chegou': ['KB-020', 'A minha fatura não chegou este mês.'],
    'Mudança de cidade': ['KB-040', 'Vou mudar de cidade e preciso cancelar.'],
    'Problemas técnicos recorrentes': ['KB-040', 'A internet dá problema toda hora. Quero cancelar.'],
    'Pediu desconto ou plano menor': ['KB-041', 'Está pesado para mim. Tem um plano mais barato?'],
    'Insatisfação com o serviço': ['KB-040', 'Não estou satisfeito com o serviço. Quero cancelar.'],
    'Mudança na mesma cidade': ['KB-042', 'Vou mudar de casa e quero levar a internet.'],
    'Preço/concorrência': ['KB-040', 'Achei mais barato em outra empresa. Quero cancelar.'],
    'Reagendar visita (técnico não encontrou cliente)': ['KB-075', 'Disseram que o técnico veio, mas eu estava em casa.'],
    'Problema voltou após visita': ['KB-015', 'O técnico veio e o problema voltou.'],
    'Contato ativo de vendas': ['KB-033', '(Ligação feita pela Cajuí para oferecer o chip)'],
    'Cliente pediu informação': ['KB-031', 'Vi que vocês têm chip. Como funciona?'],
    'Chip não chegou ou não funciona': ['KB-038', 'O chip que eu pedi ainda não chegou.'],
    'Disseram que era grátis': ['KB-024', 'Me disseram que o chip era grátis, e veio cobrança.'],
    'Não informaram o valor': ['KB-024', 'Ninguém me falou o valor desse chip.'],
    'Não reconhece a contratação': ['KB-024', 'Veio cobrança de um chip que eu nunca pedi.']
};
S2K['Insatisfação com o serviço'][1] = 'O serviço de vocês não está bom. Quero cancelar.';
const POR_ARQUIVO = 6;
const CAN = {
    Voz: 'Telefone',
    WhatsApp: 'WhatsApp',
    'Chat (site e app)': 'Chat',
    'E-mail': 'E-mail',
    'Reclame Aqui': 'Público',
    Anatel: 'Órgãos',
    'consumidor.gov.br': 'Público',
    Procon: 'Órgãos'
};
const hms = (s) => [deIso(s), +s.slice(11, 13) * 60 + +s.slice(14, 16)];
export function caso(c, at) {
    const T = at ? at.d : FIM,
        H = at ? at.h : 1439,
        s = at ? at.sub : '',
        d = { ...D0, emdia: 'sim', contrato: 'ativo' },
        t = {},
        base = (k, v, x) => {
            d[k] = v;
            t[k] = x;
        };
    const f = c.fat.filter((x) => x.due <= T),
        pend = /Desbloqueio|negocia|Parcelar/i.test(s),
        aberta = (x) => x.pago === null || x.pago > T || (pend && x.pago === T),
        ab = f.filter((x) => x.due < T && aberta(x)),
        u = f.at(-1),
        alvo = ab[0] || u,
        L = ab[0] ? T - ab[0].due : 0,
        pagou = s === 'Pagou e continua bloqueado';
    const fora = c.ativ > T || (c.canc !== null && c.canc <= T && !/Cancelamento/.test(at ? at.motivo : '')),
        bloq = pagou || s === 'Desbloqueio por 3 dias' || L >= 16;
    if (fora)
        base(
            'contrato',
            'nao',
            c.ativ > T ? 'Nenhum contrato nesta data. O cadastro só foi ativado em ' + br(c.ativ) + '.' : 'Contrato cancelado em ' + br(c.canc) + '.'
        );
    else if (bloq)
        base(
            'contrato',
            'bloqueado',
            L >= 16
                ? 'Contrato suspenso desde ' + br(ab[0].due + 16) + ', no 16º dia de atraso.'
                : pagou
                  ? 'Contrato ainda suspenso, à espera da baixa do pagamento.'
                  : 'Contrato suspenso. A base não tem fatura com 16 dias de atraso nesta data.'
        );
    else base('contrato', 'ativo', `Contrato ativo. Endereço: ${c.end}, ${c.bairroN}. Plano: ${c.plano}.`);
    if (u) base('fatura', 'sim', `Fatura ${u.id}, de R$ ${real(u.valor)}. Vencimento: ${br(u.due)}.`);
    else base('fatura', 'nao', 'Nenhuma fatura vencida até esta data.');
    const pg = f.filter((x) => x.pago !== null && x.pago <= T && !ab.includes(x)).at(-1);
    if (pagou)
        base(
            'pag',
            'sim',
            pg
                ? `Pagamento da fatura ${pg.id} em ${br(pg.pago)}, por ${pg.forma}. Contrato ainda bloqueado.`
                : 'Cliente informa pagamento. A base não tem a fatura desta data.'
        );
    else if (ab.length || !pg)
        base('pag', 'nao', ab[0] ? `Nenhum pagamento da fatura ${ab[0].id}, vencida em ${br(ab[0].due)}.` : 'Nenhum pagamento localizado.');
    else base('pag', 'sim', `Última fatura paga em ${br(pg.pago)}, por ${pg.forma}.`);
    base(
        'emdia',
        ab.length ? 'nao' : 'sim',
        ab.length
            ? `${ab.length} fatura${ab.length > 1 ? 's' : ''} em aberto. A mais antiga venceu em ${br(ab[0].due)}.`
            : 'Nenhuma fatura vencida em aberto.'
    );
    if (ab.length) {
        d.aviso = L >= 16 ? 'sim' : 'nao';
        t.aviso = '';
        d.etapa = bloq ? 'suspenso' : 'avisado';
        if (bloq && L >= 16) base('etapa', 'suspenso', 'Suspenso desde ' + br(ab[0].due + 16) + '.');
        const dj = c.at.find((x) => x.sub === 'Desbloqueio por 3 dias' && x !== at && (x.d < T || (x.d === T && x.h < H)) && x.d >= ab[0].due);
        base('conf', dj ? 'sim' : 'nao', dj ? 'Já usado nesta fatura, em ' + br(dj.d) + '.' : 'Ainda não usado nesta fatura.');
    }
    if (bloq && !ab.length) d.etapa = 'suspenso';
    const dp = f.filter((x) => x.dup && T - x.due < 75).at(-1);
    base('dup', dp ? 'sim' : 'nao', dp ? `Dois pagamentos da fatura ${dp.id}, de R$ ${real(dp.valor)}.` : 'Nenhum pagamento em dobro registrado.');
    const ch = c.chip && c.chip.dv <= T ? c.chip : null;
    if (ch) {
        const at2 = ch.ativ !== null && ch.ativ <= T;
        base('chipst', at2 ? 'sim' : 'nao', at2 ? `Linha ativa desde ${br(ch.ativ)}. ${ch.plano}.` : `Vendido em ${br(ch.dv)} e ainda não ativado.`);
        const ct = ch.cont !== null && ch.cont <= T;
        base('contest', ct ? 'sim' : 'nao', ct ? 'Contestação do chip aberta em ' + br(ch.cont) + '.' : 'Nenhuma contestação aberta.');
        base(
            'chipsusp',
            ct ? 'sim' : 'nao',
            ct ? 'Cobrança do chip suspensa desde ' + br(ch.cont) + '.' : `Cobrança do chip: R$ ${real(ch.valor)} por mês.`
        );
        base(
            'chipac',
            ch.aceite === 'S' ? 'sim' : 'nao',
            ch.aceite === 'S'
                ? `Aceite registrado na venda ${ch.id}, de ${br(ch.dv)}. Ouça antes de responder.`
                : `Venda ${ch.id}, de ${br(ch.dv)}, sem aceite gravado.`
        );
        base(
            'entrega',
            T - ch.dv > 7 ? 'nao' : 'sim',
            at2 ? 'Chip já ativado.' : T - ch.dv > 7 ? 'Atrasado. Vendido em ' + br(ch.dv) + '.' : 'No prazo. Vendido em ' + br(ch.dv) + '.'
        );
    } else {
        base('chipac', 'nao', 'Nenhuma venda de chip para este cliente até esta data.');
        base('chipst', 'nao', 'Nenhum chip neste cadastro.');
    }
    const rp = c.os.filter((x) => x.tipo === 'Reparo' && x.ex !== null && x.ex <= T - (at ? 0 : 0) && x.ab <= T),
        r30 = rp.filter((x) => T - x.ex <= 30),
        r60 = rp.filter((x) => T - x.ex <= 60);
    base(
        'os30',
        r30.length ? 'sim' : 'nao',
        r30.length
            ? `Visita em ${br(r30[0].ex)} (${r30[0].id}). ${r30[0].res}${r30[0].causa ? ': ' + r30[0].causa : ''}.`
            : 'Nenhuma visita de reparo nos últimos 30 dias.'
    );
    base('os3', r60.length > 2 ? 'sim' : 'nao', `${r60.length} visita${r60.length === 1 ? '' : 's'} de reparo em 60 dias.`);
    const uo = c.os.find((x) => x.ab <= T && (x.ex === null || x.ex <= T));
    if (uo && uo.tipo !== 'Instalação')
        base('ausente', uo.res === 'Cliente ausente' ? 'sim' : 'nao', `${uo.id}, de ${br(uo.ab)}: ${uo.res || 'sem baixa'}.`);
    const io = c.os.find((x) => x.tipo === 'Instalação');
    if (io)
        base(
            'inst',
            io.ex !== null && io.ex <= T ? 'sim' : 'nao',
            io.ex !== null && io.ex <= T ? `Instalação concluída em ${br(io.ex)} (${io.id}).` : `Instalação marcada para ${br(io.ag)} (${io.id}).`
        );
    else if (c.ativ <= T) base('inst', 'sim', 'Instalação concluída em ' + br(c.ativ) + '.');
    base('vx', /VX-200/.test(c.mod) ? 'sim' : 'nao', 'Modelo: ' + c.mod + '.');
    base('ontgiga', /N1/.test(c.mod) ? 'nao' : 'sim', `Modelo ${c.mod}.`);
    base('fid', c.fid > T ? 'sim' : 'nao', c.fid > T ? 'Fidelidade até ' + br(c.fid) + '.' : 'Fidelidade encerrada em ' + br(c.fid) + '.');
    base('nmp', c.nmp === 'S' ? 'bloqueado' : 'livre', c.nmp === 'S' ? 'Número cadastrado no Não Me Perturbe.' : 'Número livre para contato.');
    const an = c.at.find((x) => (x.d < T || (x.d === T && x.h < H)) && x !== at && !x.ativo);
    if (an) {
        const es = an.tab === 'Escalonado para L2',
            v = es ? (T - an.d > 1 ? 'vencido' : 'dentro') : 'sem';
        base('prot', v, `Protocolo ${an.prot}, de ${br(an.d)}: ${an.sub}. ${an.tab}.${es ? ' Prazo do L2: 1 dia útil.' : ''}`);
    }
    // rede: eventos reais da base na cidade do cliente, na hora do contato
    const agora = T * 1440 + H,
        ev = X.ev.find((e) => {
            const [a, b] = hms(e[3]),
                [x, y] = hms(e[4]);
            return e[1] === c.cidade && a * 1440 + b <= agora && agora <= x * 1440 + y;
        }),
        dentro = at && (at.massa || s === 'Queda geral na região');
    if (ev && (dentro || !at || /Sem conexão/.test(at.motivo))) {
        base(
            'queda',
            'sim',
            `${ev[0]} aberto em ${br(hms(ev[3])[0])}, às ${ev[3].slice(11, 16)}: ${ev[2]}. ${ev[5]} clientes afetados em ${c.cidade}.`
        );
        base('area', dentro ? 'dentro' : 'fora', dentro ? 'O contato foi ligado a este evento.' : 'O cliente não está na lista deste evento.');
        base('prev', 'com', `Previsão registrada: ${br(hms(ev[4])[0])}, às ${ev[4].slice(11, 16)}.`);
    } else
        base(
            'queda',
            s === 'Queda geral na região' ? 'sim' : 'nao',
            s === 'Queda geral na região'
                ? `Contato registrado como queda geral em ${c.cidade}.`
                : `Nenhum evento aberto em ${c.cidade} nesta data. Painel atualizado há 26 minutos.`
        );
    // sinal da caixinha: não existe na base, segue o motivo do contato
    const cx = /LOS|fibra rompida|Queda geral|Problema voltou/.test(s) ? 'los' : /não liga|queda de energia/.test(s) ? 'energia' : 'online';
    d.ont = cx;
    if (cx === 'los') d.sinal = 'fraco';
    if (cx !== 'online' || bloq) d.sessao = 'nao';
    if (s === 'Oscilação à noite') d.regiao = 'sim';
    if (/Problema voltou|recorrentes/.test(s)) d.quedas = 'sinal';
    const k = S2K[s] || ['', ''];
    if (!t.aviso) delete t.aviso;
    const fs = c.fat.filter((x) => x.due <= T + EMISSAO),
        R = {
            ...c,
            id: c.cod,
            bairro: c.bairroN + ', ' + c.cidade,
            desde: br(c.ativ),
            valor: alvo ? real(alvo.valor) : real(c.vplano),
            venc: alvo ? br(alvo.due) : '',
            plano: c.plano,
            prot: at ? at.prot : '20261130' + String(100000 + Math.floor(sr(c.i, 960) * 899999)),
            relato: k[1],
            kb: k[0],
            canal: at ? CAN[at.canal] : '',
            caso: at || null,
            quando: at ? br(T) + ', ' + at.hora : br(FIM),
            faturaAberta: ab[0] || null,
            bloq,
            fs,
            d,
            t
        };
    if (fs.length) {
        const ult = [...fs].reverse(),
            ach = ult
                .slice(0, 3)
                .flatMap((f) => f.itens.map((it) => [f, it]))
                .find(([, it]) => it.t !== 'plano' && it.t !== 'credito') || [ult[0], ult[0].itens[0]];
        foca(R, ...ach);
        delete R.item;
        delete R.cob;
        delete R.dobro;
        delete R.orig;
        t.itens =
            `Fatura ${ult[0].id} (${ult[0].mes}). ${lin(ult[0])}. Total: R$ ${real(ult[0].valor)}.` +
            (ach[0] !== ult[0] ? ` Na de ${ach[0].mes}: ${ach[1].n}, R$ ${real(ach[1].v)}.` : '');
        const [a, b] = ult,
            df = b ? cent(a.valor - b.valor) : 0,
            novo = b ? a.itens.filter((x) => x.v > 0 && x.t !== 'plano' && !b.itens.some((y) => y.n === x.n)) : [],
            sumiu = b ? b.itens.filter((x) => x.t !== 'plano' && !a.itens.some((y) => y.n === x.n)) : [];
        base(
            'dif',
            !b || (!df && !novo.length)
                ? 'igual'
                : df <= 0
                  ? 'igual'
                  : novo.some((x) => x.t === 'chip')
                    ? 'chip'
                    : novo.some((x) => x.t === 'extra')
                      ? 'extra'
                      : novo.length
                        ? 'multa'
                        : 'credito',
            !b
                ? `Só existe uma fatura: ${lin(a)}.`
                : `${b.mes}: R$ ${real(b.valor)}. ${a.mes}: R$ ${real(a.valor)}.${novo.length ? ' Entrou: ' + novo.map((x) => x.n + ', R$ ' + real(x.v)).join('; ') + '.' : ''}${sumiu.length ? ' Saiu: ' + sumiu.map((x) => x.n).join('; ') + '.' : ''}`
        );
    }
    return R;
}

const TIPO_ITEM = { plano: 'plano', chip: 'chip', extra: 'extra', encargo: 'juros', propor: 'propor', credito: 'credito' };
// faturas no formato da tela: "mês#situação#total#tipo=item=valor=ok=origem", separadas por ||
function textoFaturas(c) {
    return [...c.fs]
        .reverse()
        .map((f) => {
            const aberta = f.pago === null || f.pago > FIM || (c.faturaAberta && c.faturaAberta.id === f.id);
            return [
                f.mes,
                'vence ' + br(f.due) + ', ' + (aberta ? (f.due < FIM ? 'em aberto' : 'a vencer') : 'paga em ' + br(f.pago)),
                real(f.valor),
                ...f.itens.map((x) => {
                    const q = origem(c, f, x);
                    return [TIPO_ITEM[x.t], x.n, (x.v < 0 ? '-' : '') + real(Math.abs(x.v)), q.ok ? 'ok' : 'erro', q.x].join('=');
                })
            ].join('#');
        })
        .join('||');
}
// cliente pronto para a tela da KB, visto no último dia da base
export async function cliente(i) {
    const c = caso(await abre(i), null);
    return {
        id: 'b' + i,
        cod: c.cod,
        nome: c.nome,
        p: c.p,
        cpf: c.cpf,
        tel: c.tel,
        end: c.end + ', ' + c.bairroN,
        bairro: c.bairro,
        plano: c.plano,
        valor: c.valor,
        venc: c.venc,
        prot: '',
        desde: c.desde,
        mod: c.mod,
        sit: c.sit,
        relato: '',
        kb: '',
        fat: textoFaturas(c),
        d: c.d,
        t: c.t
    };
}
