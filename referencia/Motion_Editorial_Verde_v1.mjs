// Rony • Motion editorial verde • v1.0 • JavaScript ES Modules, sem dependências.
// Uso: import {perfil,cenas,quadro,animar} from './Motion_Editorial_Verde_v1.mjs'
// quadro(315) consulta o quadro global. animar(cenas[7], 0.3) usa segundos locais.
// Para adaptar: animar({...cenas[7], destaque:'Aposta', duracao:2}, 0.6).
// Aplique os estilos às camadas nomeadas do seu compositor. Forneça fotos, fontes e sons.
// Medições aproximadas do MP4 e sugestões de reconstrução. Sem mídia incorporada.
export const perfil = {
 versao:1, referencia:'Aprenda a fazer motions como esse 100_ com IA. Comenta MOTION(MP4).mp4',
 original:{largura:720,altura:1280,fps:30,quadros:1234,containerSeg:41.259},
 entrega:{largura:2160,altura:3840,fps:30}, baseCSS:[1080,1920],
 cores:{verde:'#08794F',luz:'#32D68A',tecido:'#073D30',papel:'#F1EDEC',preto:'#0B090D',cinza:'#868382',marca:'#DA704F'},
 fontesSugeridas:{apoio:['Jost','Inter','Manrope','Montserrat'],principal:['Instrument Serif','Bodoni Moda','Cormorant Garamond','Playfair Display']},
 legenda:{apoioPx:[44,56],principalPx:[145,220],framesPalavra:[4,8],intervaloLetras:[1,2],blurPx:[12,22],deslocamentoPx:[10,30],curva:'ease-out',ordem:['apoio','destaque','fecho']},
 arte:['Papel quente granulado e vinheta suave','Retratos P&B com pretos definidos e recortes limpos','Detalhes esmeralda em tecido, objetos e palavras','Círculo pontilhado e pequenas estrelas de quatro pontas','Sombras por plano e foco seletivo','Fundo escuro para revelações, texto de apoio branco','Escolher uma ação física para cada ideia da fala'],
 entrada30fps:{campos:['frame','escala','opacidade','blurPx'],pontos:[[0,.9,0,25],[3,.96,.65,12],[6,1.01,1,3],[10,1,1,0],[30,1.03,1,0]]},
 voz:[[0,'Curiosidade'],[6,'Explicação rápida'],[11,'Crescimento dramático'],[15.6,'Sussurro'],[18.2,'Suspense'],[22.9,'Grave processado'],[24,'Revelação enfática'],[30,'Motivação'],[35,'Apresentação e convite']],
 audio:'Voz em primeiro plano, ambiência discreta, pequenos impactos e pontuações agudas. Efeitos por cena são sugestões.',
 revisao:['Preservar tempo de leitura depois da entrada','Variar desfoque e transições','Animar planos independentes','Verificar margens e contraste no celular','Aprovar frames e prévia completa'],
 notasDeAnalise:{direcao:9.5,tipografia:9,movimento:9,profundidade:8.5,transicoes:9,som:8.5,narrativa:9.5,identidade:9.5,retencaoEstimada:9.5,geral:9.1},
 marcosSeg:{carta:[10.26,10.35,10.45,10.5,10.55,10.65,10.75,11],rasgo:[27,27.5,27.7,27.8,27.9,28,28.1],cta:[38,38.8,39,39.35,39.75,40,41.1333]}
};
// Início, ação, apoio, destaque, fecho, direção de arte e intenção, efeito sugerido.
// As falas representam o roteiro da referência, sem verificação histórica.
const roteiro = [
[0,'subida','A Marvel disse que não','contratava','ele...','Antecipar o mistério. Colunas clássicas fixas, tecido verde, figura sem rosto e correntes sobem no centro.','ar suave'],
[2.4,'dinheiro','por','preço nenhum.','','Retrato P&B com microfone e círculo. Notas cruzam os olhos e abrem para as laterais.','papel'],
[3.8,'close','Hoje, ele é','a cara','','Preto, estrelas e capuz em close. Esconder o rosto durante a palavra cara.','impacto grave'],
[4.9,'mosaico','do','maior','filme deles.','Três colunas de tempestades, silhuetas e exércitos em verde escuro. Escurecer o centro e ampliar a palavra.','deslizamento'],
[6.3,'nome','','Robert','Downey Jr.','Terno P&B, círculo e estrelas. Nome acima da cabeça e sobrenome verde sobre o corpo.','brilho'],
[7.4,'grades','tinha passado pela','cadeia.','','Foto policial central com sombra. Sobrepor grades metálicas e estabilizar para leitura.','metal'],
[8.6,'tv','Tinha sido demitido','de uma série.','','TV analógica com antenas. Mascarar retrato monocromático dentro da tela atrás da moldura.','acionamento'],
[10.2,'carta','Era','risco','demais.','Aposta e risco. Verso ornamental verde gira no eixo Y e revela coringa em papel antigo. Sombra, círculo e estrelas.','virada de carta'],
[11.3,'diretor','Mas um diretor','insistiu.','','Jon Favreau na frente da cadeira de diretor. Preservar separação entre planos.','ar curto'],
[12.7,'claquete','Fizeram um','teste','','Base fixa e haste articulada na dobradiça esquerda. Fechar durante o destaque.','estalo'],
[13.7,'luz','e nasceu o','Homem de Ferro.','','Capacete metálico em close sobre preto. Olhos brancos acendem com halo verde, realçar rebites e reflexos.','ativação elétrica'],
[15.6,'segredo','Só que tem uma coisa que','quase ninguém','sabe.','Sussurro. Estátua de mármore com dedo na boca, capuz de veludo verde, vinheta forte e aproximação lenta.','brilho agudo'],
[18.2,'polaroid','Segundo esse','diretor,','','Foto instantânea de Jon Favreau. Borda branca, nome manuscrito e estrela lateral dão contexto documental.','papel'],
[19.2,'retrato','a Marvel já tinha','visto','ele antes.','Aproximar rosto de óculos em P&B durante visto.','ar leve'],
[21.1,'mascaras','Pra outro','papel.','','Máscaras de comédia e tragédia com laço de cetim verde. Simbolizar troca de papel.','tecido'],
[22.2,'pergunta','','Qual?','','Capuz sem rosto, duas interrogações laterais menores. Pausa curta.','pausa'],
[22.9,'revelacao','DOUTOR','Destino','','Escurecer, recuperar foco na armadura da abertura. Espaçar letras brancas e iluminar verde. Voz grave.','impacto grave'],
[24,'calendario','Dia','16 de dezembro','','Cabeçalho verde, duas argolas pretas e base branca. Página 15 gira e cai na diagonal revelando 16.','virada de página'],
[25.4,'mosaico','ele voltou nos','Vingadores.','','Retomar as três colunas cinematográficas com título central.','deslizamento'],
[26.8,'rasgo','E não como','Homem de Ferro.','','Polaroid inclinada. Separar metades irregulares e riscar o nome durante a negação.','papel rasgando'],
[28.1,'clarao','Como','Doutor Destino.','','Plano inteiro em ângulo baixo, cajado, capa, rocha e céu carregado. Clarão breve.','trovão distante'],
[29.7,'ampulheta','','20','anos depois,','Ampulheta metálica inclinada com areia verde e círculo. Endireitar ao completar o texto.','areia'],
[30.9,'mascara','deram aquele','papel','pra ele.','Ator com microfone e base esfumada. Mão com máscara metálica sobe à esquerda em primeiro plano.','metal suave'],
[32.4,'comparacao','Um teste mudou','a vida','dele.','Retratos arredondados entram em sequência. Etiquetas pretas 2008 e 2019. Comparação temporal.','dois encaixes'],
[34.1,'apontar','Faz o','seu.','','Mão de mármore em perspectiva aponta para a câmera. Transferir a história para o espectador.','aproximação'],
[34.9,'galeria','Esse vídeo','não fui eu','que editei.','Retomar miniaturas em três colunas inclinadas. Capuz, ator, prisão, TV, carta e claquete sobem e ganham foco.','cartões'],
[36.7,'marca','Quem editou foi o','Claude.','','Símbolo laranja cresce sobre papel com estrelas. Atribuição feita pelo narrador.','impacto suave'],
[38,'leque','Comenta','MOTION','se quiser aprender.','Escadaria escura com luz superior. Voltar ao papel, destacar aprender, abrir cartões numerados com claquete central e ampulheta à direita. Pílula preta com ponto verde.','clique e brilho']
];
export const cenas=roteiro.map(([inicio,acao,apoio,destaque,fecho,direcao,somSugerido],i)=>{
 const de=Math.round(inicio*30),ate=roteiro[i+1]?Math.round(roteiro[i+1][0]*30):1234;
 return {id:i+1,inicio,de,ate,duracao:(ate-de)/30,acao,apoio,destaque,fecho,direcao,somSugerido};
});

const limitar=x=>Math.min(1,Math.max(0,x));
const suave=x=>1-(1-limitar(x))**3;
const mover=(x=0,y=0,r=0,s=1)=>({transform:'translate('+x+'%,'+y+'%) rotate('+r+'deg) scale('+s+')'});
// Estilos CSS relativos ao tamanho de cada camada. Use um contêiner por plano.
// 'grupo' envolve a arte. 'texto' fica fora desse grupo. Tempos locais em segundos.
export function animar(c,seg){
 const t=limitar(seg/c.duracao), p=(a,b)=>suave((t-a)/(b-a)),a=c.acao;
 const escuro=['close','mosaico','luz','revelacao','clarao'].includes(a)||(a==='leque'&&t<30/94);
 const f=Math.min(seg*30,30),k=perfil.entrada30fps.pontos;
 const j=k.findIndex((v,i)=>i>0&&v[0]>=f),u=k[j-1],v=k[j];
 const valor=i=>u[i]+(v[i]-u[i])*limitar((f-u[0])/(v[0]-u[0]));
 const grupo={...mover(0,0,0,valor(1)),opacity:valor(2),filter:'blur('+valor(3)+'px)'};
 const planos={},cores=perfil.cores;
 let {apoio,destaque,fecho}=c,entrada=[.53,.3,.48,.24,.06,.52,.58,.27,.47,.4,.36,.48,.45,.51,.48,.04,.34,.32,.5,.52,.22,.06,.42,.68,.36,.38,.61,.45][c.id-1]??.35;
 const q=p(.23,.62);
 switch(a){
 case 'subida': Object.assign(grupo,{transform:'none',opacity:1,filter:'none'});planos.figura=mover(0,28*(1-p(0,.36)));break;
 case 'dinheiro':planos.notas=Array.from({length:8},(_,i)=>{const d=i%2?1:-1,h=i>>1,b=p(.14+h*.04,.86);return {...mover(d*b*(112+10*h),b*(h-1.5)*84,d*(h-1)*16*b),opacity:p(.08,.33)}});break;
 case 'close':case 'segredo':case 'retrato':case 'apontar':planos.retrato=mover(0,0,0,1+t*({close:.09,segredo:.05,retrato:.14,apontar:.18}[a]));break;
 case 'mosaico':case 'galeria':planos.colunas=[0,1,2].map(i=>({...mover(0,34*(1-p(.07*i,.5+i*.07))-t*(i===1?12:7),a==='galeria'?-5:0),opacity:p(.07*i,.45+i*.07)}));break;
 case 'nome':planos.sobrenome={top:'64%',opacity:p(.44,.79),fontStyle:'italic',color:cores.verde};break;
 case 'grades':planos.barras={...mover(0,-90*(1-q)),opacity:q};break;
 case 'tv':planos.tela={overflow:'hidden',borderRadius:'14%',filter:'grayscale(1)',opacity:p(.02,.31)};break;
 case 'carta':{const ang=180*limitar((t-.1727272727)/.2);
 for(const [nome,r] of [['verso',ang],['frente',ang-180]])planos[nome]={transform:'perspective(1200px) rotateZ('+(-4+3*t)+'deg) rotateY('+r+'deg)',backfaceVisibility:'hidden'};break}
 case 'diretor':planos.cadeira=mover(5*t,0,0,.96);planos.ator=mover(-2*t,0,0,1+.04*t);break;
 case 'claquete':planos.haste={...mover(0,0,-24*(1-limitar((t-.31)/.24))),transformOrigin:'left bottom'};break;
 case 'luz':planos.olhos={opacity:p(.1,.68),filter:'drop-shadow(0 0 '+(8+42*p(.4,.68))+'px '+cores.luz+')'};break;
 case 'polaroid':planos.foto=mover(0,0,-6+3*t);break;
 case 'mascaras':planos.par=[-1,1].map(d=>mover(d*6*q,0,d*8*q));break;
 case 'pergunta':planos.sinais=[-1,1].map(d=>({...mover(d*10,0,14*d),opacity:p(.14,.44)}));break;
 case 'revelacao':planos.armadura={filter:'brightness('+(.25+.75*p(.03,.58))+')'};break;
 case 'calendario':{const b=p(.22,.65);planos.folha15={...mover(24*b,97*b,39*b),opacity:1-p(.44,.68),transformOrigin:'top left'};break}
 case 'rasgo':{const b=p(.69,.98),borda='50% 0%,46% 18%,54% 31%,47% 45%,52% 62%,45% 80%,50% 100%';
 planos.metades=[-1,1].map(d=>({...mover(d*b*10,2*b,3+d*b*7),clipPath:'polygon('+(d<0?'0%':'100%')+' 0%,'+borda+','+(d<0?'0%':'100%')+' 100%)'}));
 planos.risco={transformOrigin:'left',transform:'scaleX('+p(.72,.87)+')'};break}
 case 'clarao':planos.luz={background:'white',opacity:.34*Math.exp(-(((t-.56)/.05)**2))};break;
 case 'ampulheta':planos.vidro=mover(0,0,-20*(1-p(.14,.78)));break;
 case 'mascara':planos.metal=mover(-8,100*(1-p(.51,.86)),-12);break;
 case 'comparacao':planos.fotos=[0,.46].map(z=>({...mover(0,12*(1-p(z,z+.23))),opacity:p(z,z+.23)}));break;
 case 'marca':planos.simbolo={...mover(0,0,0,.38+.62*p(.5,.84)),color:cores.marca};break;
 case 'leque':if(!escuro){
 apoio=c.apoioFinal??'se quiser';destaque=c.destaqueFinal??'aprender.';fecho='';entrada=.4;
 planos.cartoes=[-2,-1,1,2,0].map(d=>({...mover(d*31*p(.35,.59),Math.abs(d)*5,d*11*p(.35,.59)),opacity:p(.31,.4),transformOrigin:'bottom center'}));
 planos.botao={opacity:p(.6,.7),background:cores.preto,color:'white',borderRadius:'999px'};
 planos.chamada=c.chamada??'comenta MOTION';
 }else fecho='';break;
 }
 const cor=escuro?cores.luz:cores.verde;
 const letras=Array.from(destaque,(letra,i)=>{const inicio=entrada+i*.23/Math.max(1,destaque.length),b=p(inicio,inicio+.115);return {letra,style:{display:'inline-block',whiteSpace:'pre',opacity:b,filter:'blur('+18*(1-b)+'px)',...mover(0,12*(1-b))}}});
 return {escuro,fundo:escuro?cores.preto:cores.papel,grupo,planos,texto:{apoio,destaque,fecho,letras,cor,corApoio:escuro?'white':cores.preto,alphaApoio:a==='leque'&&!escuro?p(.32,.39):p(0,.15),alphaFecho:p(entrada+.21,Math.min(.99,entrada+.38))}};
}
export function quadro(frame,fps=30){
 if(!Number.isFinite(frame)||frame<0||!Number.isFinite(fps)||fps<=0)return null;
 const n=frame*30/fps,cena=cenas.find(c=>n>=c.de&&n<c.ate);
 return cena?{cena,...animar(cena,(n-cena.de)/30)}:null;
}
