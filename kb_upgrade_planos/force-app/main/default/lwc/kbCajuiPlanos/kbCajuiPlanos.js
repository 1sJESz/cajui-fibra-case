/* eslint-disable */
// Planos de fibra da Cajuí: preços da tabela planos.csv. Envio (upload) = metade do download, premissa do projeto.
// Contas: velocidade no cabo limitada a 940 Mega por aparelho com porta comum de 1 Gb.
const PLN = (() => {
const LISTA=[
{n:'500 Mega',m:500,v:79.9,q:'1 a 2 pessoas, com filmes, redes sociais e vídeo'},
{n:'700 Mega',m:700,v:89.9,q:'3 a 4 pessoas usando ao mesmo tempo'},
{n:'1 Giga',m:1000,v:99.9,q:'Casa cheia, várias TVs em 4K, jogos e trabalho juntos'},
{n:'1,5 Giga',m:1500,v:119.9,q:'Vários computadores no cabo, com muito arquivo pesado'}];
const PESSOAS=['1 a 2 pessoas','3 a 4 pessoas','5 ou mais pessoas'];
const USOS=[
{k:'tv',n:'2 ou mais TVs em 4K ao mesmo tempo',d:'TVs em 4K ligadas ao mesmo tempo'},
{k:'job',n:'Trabalho ou aula por vídeo todo dia',d:'trabalho ou aula por vídeo'},
{k:'env',n:'Envia arquivo pesado ou faz live',d:'envio de arquivo pesado ou live'},
{k:'jogo',n:'Baixa jogos e arquivos grandes',d:'download de jogos e arquivos grandes'},
{k:'mil',n:'Mais de 15 aparelhos conectados',d:'mais de 15 aparelhos conectados'},
{k:'cabo',n:'Vários computadores no cabo, usando pesado',d:'vários computadores no cabo'}];
const rs=v=>v.toFixed(2).replace('.',','),up=p=>p.m/2,acha=n=>LISTA.find(p=>p.n===n)||null;
const tempo=(gb,m)=>{const s=gb*8000/m,k=Math.round(s/60);return k<1?Math.round(s)+' segundos':k+(k>1?' minutos':' minuto')};
const tvs=p=>Math.floor(p.m/25),junta=l=>l.length<2?l.join(''):l.slice(0,-1).join(', ')+' e '+l.at(-1);
// uma regra só: o menor plano que atende. Cada sinal de uso pesado soma 1. Videochamada não soma: gasta perto de 5 Mega
function indica(u){if(!u||!u.pes)return null;const s=u.usos||[],n=PESSOAS.indexOf(u.pes)+s.filter(x=>x!=='cabo'&&x!=='job').length;return LISTA[s.includes('cabo')&&n>2?3:n>1?2:n]}
function opcoes(modo,de){const a=acha(de);return LISTA.filter(p=>modo==='novo'||!a||(modo==='mais'?p.m>a.m:p.m<a.m))}
const velho=mod=>/N1/.test(mod||''),troca=(p,mod)=>velho(mod)&&p.m>=1000;
function compara(de,para,mod){const a=acha(de),b=acha(para);if(!a||!b||a===b)return null;
 const sobe=b.m>a.m,d=Math.abs(b.v-a.v),cb=p=>Math.min(p.m,940),mais=[],menos=[];
 const vel=[`Baixar: de ${a.n} para ${b.n}. Um jogo de 50 GB no cabo ${cb(a)===cb(b)?'continua em '+tempo(50,cb(a))+' em um aparelho só':(sobe?'cai':'sobe')+' de '+tempo(50,cb(a))+' para '+tempo(50,cb(b))}.`,
  `Enviar: de ${up(a)} para ${up(b)} Mega. Mandar 20 GB de vídeo passa de ${tempo(20,up(a))} para ${tempo(20,up(b))}.`,
  `Folga: ${sobe?'cabe mais gente':'cabe menos gente'} usando junto. Na conta de 25 Mega por TV em 4K, vai de ${tvs(a)} para ${tvs(b)} TVs.`];
 (sobe?mais:menos).push(...vel);
 if(sobe){menos.push(`A mensalidade sobe R$ ${rs(d)}: de R$ ${rs(a.v)} para R$ ${rs(b.v)}. No ano, são R$ ${rs(d*12)} a mais.`);
  if(troca(b,mod))menos.push('A caixinha precisa ser trocada: tem visita, alguém em casa e alguns minutos sem internet.');
  if(b.m>1000)menos.push('Para passar de 940 Mega em um aparelho só, ele precisa de porta de 2,5 Gb. A maioria não tem.')}
 else mais.push(`A mensalidade cai R$ ${rs(d)}: de R$ ${rs(a.v)} para R$ ${rs(b.v)}. No ano, são R$ ${rs(d*12)} a menos.`);
 menos.push('A próxima fatura vem com dias dos dois planos, por isso o valor muda só nesse mês.');
 const igual=['O alcance do Wi-Fi: quarto que não pega continua sem pegar.','Queda e defeito: plano nenhum conserta. Isso é com o suporte.',
  'O tempo de resposta no jogo (ping): depende mais da rota e do Wi-Fi do que do plano.','A fidelidade: não recomeça. Se ainda falta prazo, ele continua contando.'];
 if(sobe&&!troca(b,mod))igual.push('A caixinha: a atual serve, sem visita.');
 return{mais,menos,igual,sobe,dif:rs(d),ano:rs(d*12)}}
function motivos(u){const s=(u&&u.usos||[]).map(k=>USOS.find(x=>x.k===k)).filter(Boolean).map(x=>x.d);return[u&&u.pes?u.pes+' em casa':'',...s].filter(Boolean)}
// fala pronta: uso do cliente, indicação, ganho, custo, o que não muda e pergunta
function fala(modo,de,para,u,mod){const b=acha(para),a=acha(de);if(!b)return[];const m=motivos(u),ini=m.length?`Pelo que você me contou, aí tem ${junta(m)}.`:"Vou te explicar o que muda na prática.",ind=indica(u),s=u&&u.usos||[];
 if(modo==='novo')return[ini,`Para isso, ${ind===b?'eu iria no':'o que você escolheu é o'} de ${b.n}, por R$ ${rs(b.v)} por mês.`+(ind===b&&b.m>500?` O menor, de R$ ${rs(LISTA[LISTA.indexOf(b)-1].v)}, pode apertar quando todo mundo usar junto.`:ind===b?' Tem maior, mas você pagaria por uma coisa que não vai usar.':''),
  `São ${b.m>999?b.n:b.m+' Mega'} para baixar e ${up(b)} Mega para enviar. Ele não aumenta o alcance do Wi-Fi: isso depende do lugar da caixinha.`,'Quer que eu leia o combinado, para você decidir?'];
 const c=compara(de,para,mod);if(!c)return[];
 if(modo==='menos')return[ini,`O de ${b.n} ${ind&&b.m>=ind.m?'dá conta':'é mais em conta'}. Você paga R$ ${rs(b.v)}, são R$ ${c.dif} a menos por mês.`,
  `O que você perde: a velocidade cai de ${a.n} para ${b.n}${ind&&b.m<ind.m?', e pode apertar quando todo mundo usar junto':''}. O que não muda: o alcance do Wi-Fi e a sua fidelidade.`,'Se sentir falta, dá para voltar. Quer mudar?'];
 const g=s.includes('env')?`enviar 20 GB de vídeo passa de ${tempo(20,up(a))} para ${tempo(20,up(b))}`:s.includes('jogo')&&Math.min(a.m,940)!==Math.min(b.m,940)?`baixar um jogo de 50 GB no cabo passa de ${tempo(50,Math.min(a.m,940))} para ${tempo(50,Math.min(b.m,940))}`:'sobra mais espaço quando todo mundo usa junto';
 return[ini,ind&&ind.m<=a.m?`O de ${a.n}, que você já tem, dá conta disso. Se quiser mais folga mesmo assim, tem o de ${b.n}: ${g}.`:`Hoje você tem ${a.n}. ${ind===b?'Eu iria no':'O que você escolheu é o'} de ${b.n}: ${g}.`,`Custa R$ ${c.dif} a mais por mês, e a mensalidade fica em R$ ${rs(b.v)}.${troca(b,mod)?' A caixinha precisa ser trocada, com visita.':''}`,
  'Só para você decidir sabendo: isso não faz o Wi-Fi chegar mais longe, nem conserta queda. E a sua fidelidade não recomeça.','Quer que eu mude, ou prefere ficar como está?']}
function parecer(modo,de,u,mod){const i=indica(u),a=acha(de);if(modo==='mais'&&a&&troca(a,mod))return`Atenção: a caixinha atual (${mod}) não entrega ${a.n}. Peça a troca dela antes de falar em plano maior.`;if(!i)return'Marque quantas pessoas usam a internet para ver a indicação.';
 if(modo==='mais'&&a&&i.m<=a.m)return`O ${a.n} atual já atende essa casa. Diga isso ao cliente. Só mude se ele quiser mesmo assim, sabendo que pode não notar diferença.`;
 if(modo==='menos'&&a&&i.m>=a.m)return`Para essa casa, o indicado é ${i.n}. Se baixar, avise que pode ficar lento quando todos usarem juntos. A escolha é do cliente.`;
 return`Indicado para essa casa: ${i.n}. É o menor plano que atende.`}
function duvidas(modo,de,para,u){const a=acha(de),b=acha(para),l=[];if(!b)return l;const i=LISTA.indexOf(b),c=compara(de,para),ab=LISTA[i-1],ac=LISTA[i+1];
 if(modo!=='menos'){
  l.push(['Está caro',modo==='mais'&&a?`São R$ ${c.dif} por mês, R$ ${c.ano} no ano. Se hoje nada trava aí, pode ficar no de ${a.n} sem problema. Trava em alguma hora do dia?`:ab?`Tem o de ${ab.n}, por R$ ${rs(ab.v)}. O que muda é a folga quando todo mundo usa junto. Quer comparar os dois?`:`Esse já é o mais em conta: R$ ${rs(b.v)} por mês. Quanto você paga hoje, e por qual velocidade?`]);
  l.push(['O Wi-Fi do quarto vai melhorar?','Não vai, e eu prefiro te dizer agora. O quarto depende do lugar da caixinha. Posso te ajudar com isso sem mudar de plano.']);
  if(ac)l.push(['Por que não o maior?',`O de ${ac.n} custa R$ ${rs(ac.v-b.v)} a mais por mês. Pelo seu uso, ${ac.m>1000?'você só sentiria com vários computadores no cabo':'você não deve sentir a diferença'}.`])}
 else l.push(['Vai ficar lento?',`Para vídeo e redes sociais, não. Você só sente se muita gente baixar coisa pesada ao mesmo tempo. O de ${b.n} aguenta até ${tvs(b)} TVs em 4K, na conta de 25 Mega cada.`]);
 if(modo!=='novo')l.push(['E se eu não gostar?','Você me chama e a gente volta para o plano de antes. Vale o preço da tabela no dia.'],['Vou ficar preso de novo?','Não. Mudar de plano aqui não recomeça a fidelidade. Se ainda falta prazo, ele só continua contando.']);
 l.push(['Vou pensar','Claro, sem pressa. Te mando a comparação por escrito, com o preço de hoje. O que ficou em dúvida?']);return l}
// resumo para a ajuda com IA
function ia(modo,de,para,u,mod){const c=compara(de,para,mod);return`TABELA DE PLANOS (use só estes): ${LISTA.map(p=>`${p.n} R$ ${rs(p.v)}, envia ${up(p)} Mega, para ${p.q}`).join('; ')}. Regra: indicar o menor plano que atende. Plano atual: ${de||'nenhum'}. Uso marcado: ${junta(motivos(u))||'nada ainda'}. ${indica(u)?'Indicado: '+indica(u).n+'.':''} Escolhido: ${para||'nenhum ainda'}.${c?` Melhora: ${c.mais.join(' ')} Piora ou custa: ${c.menos.join(' ')} Não muda: ${c.igual.join(' ')}`:''}`}
return{ia,LISTA,PESSOAS,USOS,rs,acha,up,tempo,indica,opcoes,compara,troca,fala,parecer,duvidas,motivos}})();
export default PLN;
